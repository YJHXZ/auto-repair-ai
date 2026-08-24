"""
问答业务服务
"""
import json
import uuid
from typing import Optional, Iterator, Dict

from models.database import get_db
from utils.helpers import gen_id, now_str, safe_json_dump, safe_json_loads
from core.rag import rag_engine
from core.llm import llm_service
from services.review_service import add_new_semantics


# 存储会话上下文（简单内存缓存，生产环境应使用 Redis）
_chat_sessions: Dict[str, list] = {}


def chat(query: str, car_model: Optional[str], user_id: str) -> Dict:
    """同步问答"""
    # 生成或获取 session_id
    session_id = gen_id("chat_")

    # 记录对话
    with get_db() as conn:
        conn.execute(
            "INSERT INTO chat_records (id, user_id, messages, car_model, created_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, user_id, safe_json_dump([{"role": "user", "content": query}]), car_model, now_str()),
        )

    # RAG 问答
    result = rag_engine.chat(query, car_model)

    # 保存 AI 回答
    with get_db() as conn:
        conn.execute(
            "UPDATE chat_records SET messages=? WHERE id=?",
            (safe_json_dump([
                {"role": "user", "content": query},
                {"role": "assistant", "content": result["answer"]},
            ]), session_id),
        )

    # 如果需要生成工单
    workorder_id = None
    if result.get("need_workorder"):
        from services.workorder_service import create_workorder
        from models.schemas import WorkOrderCreateRequest

        summary = rag_engine.generate_workorder_summary(query, car_model or "未知车型")
        ai_analysis = json.dumps(summary, ensure_ascii=False) if summary else query

        wo = create_workorder(WorkOrderCreateRequest(
            user_id=user_id,
            chat_id=session_id,
            car_model=car_model or "未知车型",
            fault_desc=query,
            ai_analysis=ai_analysis,
        ))
        if wo:
            workorder_id = wo["id"]

        # 新增语义待审核
        add_new_semantics(query, car_model or "", user_id)

    return {
        "session_id": session_id,
        "answer": result["answer"],
        "knowledge_summary": result.get("knowledge_summary", ""),
        "sources": result["sources"],
        "need_workorder": result["need_workorder"],
        "workorder_id": workorder_id,
    }


async def chat_stream(query: str, car_model: Optional[str], user_id: str):
    """
    流式问答 — 异步生成器，用于 SSE 响应
    """
    session_id = gen_id("chat_")

    # 记录对话
    with get_db() as conn:
        conn.execute(
            "INSERT INTO chat_records (id, user_id, messages, car_model, created_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, user_id, safe_json_dump([{"role": "user", "content": query}]), car_model, now_str()),
        )

    # 流式 RAG 问答
    workorder_id = None
    need_workorder = False
    full_answer = ""

    async for chunk in rag_engine.chat_stream(query, car_model):
        if chunk["type"] == "metadata":
            need_workorder = chunk.get("need_workorder", False)
            # 输出 metadata
            yield {
                "type": "metadata",
                "session_id": session_id,
                "sources": chunk.get("sources", []),
                "need_workorder": need_workorder,
                "confidence": chunk.get("confidence", 0),
            }
        elif chunk["type"] == "content":
            full_answer += chunk["content"]
            yield {
                "type": "content",
                "content": chunk["content"],
            }
        elif chunk["type"] == "error":
            yield {
                "type": "error",
                "message": chunk.get("message", "系统错误"),
            }
        elif chunk["type"] in ("thinking", "thinking_end"):
            yield chunk
        elif chunk["type"] == "done":
            # 保存完整回答
            if full_answer:
                with get_db() as conn:
                    conn.execute(
                        "UPDATE chat_records SET messages=? WHERE id=?",
                        (safe_json_dump([
                            {"role": "user", "content": query},
                            {"role": "assistant", "content": full_answer},
                        ]), session_id),
                    )

            # 如果需要生成工单（done 事件的 need_workorder 覆盖了 metadata 的）
            need_wo = chunk.get("need_workorder", need_workorder)
            if need_wo:
                from services.workorder_service import create_workorder
                from models.schemas import WorkOrderCreateRequest

                summary = rag_engine.generate_workorder_summary(query, car_model or "未知车型")
                ai_analysis = json.dumps(summary, ensure_ascii=False) if summary else query

                wo = create_workorder(WorkOrderCreateRequest(
                    user_id=user_id,
                    chat_id=session_id,
                    car_model=car_model or "未知车型",
                    fault_desc=query,
                    ai_analysis=ai_analysis,
                ))
                if wo:
                    workorder_id = wo["id"]

                add_new_semantics(query, car_model or "", user_id)

            yield {
                "type": "done",
                "workorder_id": workorder_id,
            }