"""
AI 问答 API 路由
"""
import json
from typing import AsyncGenerator

from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import StreamingResponse
from models.schemas import ChatRequest, ChatResponse, APIResponse
from services.chat_service import chat, chat_stream

router = APIRouter(prefix="/api/chat", tags=["AI问答"])


@router.get("/stream")
async def chat_stream_get(message: str, car_model: str = "", user_id: str = "anonymous"):
    """
    AI 流式问答（SSE，GET 请求，供 H5 EventSource 使用）
    """
    async def event_stream():
        async_gen = chat_stream(message, car_model or None, user_id)
        async for chunk in async_gen:
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/stream")
async def chat_stream_endpoint(req: ChatRequest):
    """
    AI 流式问答（SSE 服务端事件）
    返回 SSE 流式数据
    """
    async def event_stream():
        user_id = req.session_id or "anonymous"
        async_gen = chat_stream(req.message, req.car_model, user_id)
        async for chunk in async_gen:
            data = f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n".encode("utf-8")
            yield data

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Content-Type": "text/event-stream; charset=utf-8",
        },
    )


@router.post("/submit")
async def chat_submit(req: ChatRequest):
    """
    非流式问答
    """
    user_id = req.session_id or "anonymous"
    result = chat(req.message, req.car_model, user_id)
    return APIResponse(data=result)


@router.post("/fast")
async def chat_fast(req: ChatRequest):
    """
    快速问答：仅检索知识库，不调用 LLM，返回单次 JSON
    """
    from core.rag import rag_engine

    user_id = req.session_id or "anonymous"
    raw_results = rag_engine.retrieve(req.message, req.car_model)
    filtered = rag_engine.filter_results(raw_results)

    answer_parts = []
    for item in filtered:
        parts = []
        parts.append(f"📖 【{item['title']}】（匹配度: {item['score']:.0%}）")
        if item.get("symptom"):
            parts.append(f"🔍 故障症状：{item['symptom']}")
        if item.get("solution"):
            parts.append(f"🔧 解决方案：{item['solution']}")
        if item.get("car_models"):
            parts.append(f"🚗 适用车型：{item['car_models']}")
        answer_parts.append("\n".join(parts))

    if not answer_parts:
        answer = "暂无相关知识库内容，建议详细描述故障症状后重试。"
        need_workorder = True
    else:
        answer = "\n\n".join(answer_parts)
        need_workorder = False

    # 记录
    from models.database import get_db
    from utils.helpers import gen_id, now_str, safe_json_dump
    session_id = gen_id("chat_")
    with get_db() as conn:
        conn.execute(
            "INSERT INTO chat_records (id, user_id, messages, car_model, created_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, user_id, safe_json_dump([{"role": "user", "content": req.message}]), req.car_model, now_str()),
        )

    return APIResponse(data={
        "session_id": session_id,
        "answer": answer,
        "sources": [r["title"] for r in filtered],
        "need_workorder": need_workorder,
    })


@router.get("/history")
async def get_chat_history(user_id: str, page: int = 1, page_size: int = 20):
    """获取用户对话历史"""
    from models.database import get_db

    with get_db() as conn:
        offset = (page - 1) * page_size
        rows = conn.execute(
            "SELECT * FROM chat_records WHERE user_id = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (user_id, page_size, offset),
        ).fetchall()

        items = []
        for row in rows:
            messages = json.loads(row["messages"]) if row["messages"] else []
            last_msg = messages[-1]["content"][:100] if messages else ""
            items.append({
                "id": row["id"],
                "first_message": messages[0]["content"][:100] if messages else "",
                "last_message": last_msg,
                "car_model": row["car_model"],
                "workorder_id": row["workorder_id"],
                "created_at": row["created_at"],
            })

        total = conn.execute("SELECT COUNT(*) FROM chat_records WHERE user_id = ?", (user_id,)).fetchone()[0]

    return APIResponse(data={"items": items, "total": total, "page": page})


@router.get("/detail/{session_id}")
async def get_chat_detail(session_id: str):
    """获取对话详情"""
    from models.database import get_db

    with get_db() as conn:
        row = conn.execute("SELECT * FROM chat_records WHERE id = ?", (session_id,)).fetchone()
        if not row:
            return APIResponse(code=404, message="对话记录不存在")

        messages = json.loads(row["messages"]) if row["messages"] else []
        return APIResponse(data={
            "id": row["id"],
            "messages": messages,
            "car_model": row["car_model"],
            "workorder_id": row["workorder_id"],
            "created_at": row["created_at"],
        })