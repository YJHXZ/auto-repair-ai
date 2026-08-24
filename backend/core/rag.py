"""
RAG 检索增强生成引擎 — 系统核心
使用关键词检索 + LLM（ERNIE 优先 / SenseNova 备用）
"""
import json
import re
import asyncio
import threading
from typing import List, Dict, Iterator, Optional

from config.prompts import RAG_CONTEXT_PROMPT, SYSTEM_PROMPT, WORKORDER_GENERATION_PROMPT
from models.database import get_db
from core.llm import llm_service
from utils.helpers import safe_json_loads, safe_json_dump

# 关键词权重
WORD_WEIGHTS = {
    "发动机": 1.0, "变速箱": 1.0, "刹车": 1.0, "空调": 1.0, "底盘": 1.0,
    "异响": 0.9, "抖动": 0.9, "不制冷": 0.9, "过热": 0.9, "亏电": 0.9,
    "打火": 0.8, "启动": 0.8, "漏油": 0.8, "偏软": 0.8, "跑偏": 0.8,
    "故障灯": 0.8, "不亮": 0.8, "异味": 0.7, "漏水": 0.7, "沉重": 0.7,
}


class RAGEngine:
    """RAG 检索增强生成引擎（关键词匹配版）"""

    def __init__(self, top_k: int = 5):
        self.top_k = top_k

    def update_config(self, threshold: Optional[float] = None, top_k: Optional[int] = None):
        if top_k is not None:
            self.top_k = top_k

    def retrieve(self, query: str, car_model: Optional[str] = None) -> List[Dict]:
        """
        关键词检索：从 SQLite 知识库中匹配最相关的条目
        """
        if not query.strip():
            return []

        keywords = self._extract_keywords(query)
        if not keywords:
            keywords = [query]

        try:
            with get_db() as conn:
                rows = conn.execute("SELECT * FROM knowledge").fetchall()
        except Exception as e:
            print(f"[RAG ERROR] 数据库查询失败: {e}")
            return []

        results = []
        for row in rows:
            score = 0.0

            # 安全读取字段（兼容 sqlite3.Row 和 dict）
            def _row_get(key, default=""):
                try:
                    return row[key]
                except Exception:
                    return default

            title = _row_get("title", "")
            symptom = _row_get("symptom", "")
            solution = _row_get("solution", "")
            text = f"{title} {symptom} {solution}"

            # 关键词匹配
            for kw in keywords:
                weight = WORD_WEIGHTS.get(kw, 0.5)
                if kw in text:
                    score += weight * 2.0
                else:
                    for word in re.findall(r'[\u4e00-\u9fff]{2,}', text):
                        if kw in word:
                            score += weight * 0.5
                            break

            # 车型匹配
            try:
                car_models_raw = _row_get("car_models", "[]")
                car_models = safe_json_loads(car_models_raw)
                if car_model and isinstance(car_models, list) and car_model in car_models:
                    score += 0.5
            except Exception:
                pass

            if score > 0:
                try:
                    car_models_str = safe_json_dump(safe_json_loads(_row_get("car_models", "[]")))
                except Exception:
                    car_models_str = _row_get("car_models", "[]")

                results.append({
                    "id": _row_get("id", ""),
                    "title": title,
                    "text": text,
                    "symptom": symptom,
                    "solution": solution,
                    "car_models": car_models_str,
                    "tags": _row_get("tags", "[]"),
                    "score": min(round(score, 3), 1.0),
                })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:self.top_k]

    def _extract_keywords(self, query: str) -> List[str]:
        """从查询中提取有意义的关键词"""
        words = re.findall(r'[\u4e00-\u9fff]{2,4}', query)

        selected = []
        for w in words:
            if w in WORD_WEIGHTS and w not in selected:
                selected.append(w)

        for w in words:
            if w not in selected and w not in ["怎么", "回事", "是否", "这个", "那个", "一个", "比较", "非常"]:
                selected.append(w)

        return selected[:10]

    def filter_results(self, results: List[Dict], threshold: float = 0.0) -> List[Dict]:
        return [r for r in results if r.get("score", 0) >= threshold]

    def build_context(self, results: List[Dict]) -> str:
        if not results:
            return ""

        parts = []
        for i, result in enumerate(results, 1):
            parts.append(
                f"【知识条目{i}】(匹配度: {result['score']})\n"
                f"标题: {result['title']}\n"
                f"故障症状: {result['symptom']}\n"
                f"解决方案: {result['solution']}\n"
                f"关联车型: {result.get('car_models', 'N/A')}\n"
                f"标签: {result.get('tags', 'N/A')}\n"
            )
        return "\n".join(parts)

    def build_prompt(self, query: str, car_model: Optional[str], context: str) -> str:
        if context:
            return RAG_CONTEXT_PROMPT.format(
                context=context,
                user_question=query,
                car_model=car_model or "未知车型",
            )
        return query

    def chat(self, query: str, car_model: Optional[str] = None) -> Dict:
        """完整 RAG 问答流程（同步）"""
        raw_results = self.retrieve(query, car_model)
        filtered_results = self.filter_results(raw_results)
        context = self.build_context(filtered_results)
        prompt = self.build_prompt(query, car_model, context)

        print(f"[RAG] 检索到 {len(raw_results)} 条，过滤后 {len(filtered_results)} 条")

        answer = llm_service.chat(SYSTEM_PROMPT + "\n\n" + prompt)
        need_workorder = len(filtered_results) == 0 and len(raw_results) == 0

        return {
            "answer": answer,
            "sources": [r["title"] for r in filtered_results],
            "knowledge_summary": "\n".join(
                f"📖 [{r['title']}] {r.get('solution', '')[:80]}"
                for r in filtered_results[:3]
            ),
            "need_workorder": need_workorder,
            "confidence": filtered_results[0]["score"] if filtered_results else 0.0,
            "matched_count": len(filtered_results),
        }

    async def chat_stream(self, query: str, car_model: Optional[str] = None) -> Iterator[Dict]:
        """完整 RAG 问答流程（异步流式）
        仅使用知识库检索结果，不调用 LLM
        """
        import asyncio

        raw_results = self.retrieve(query, car_model)
        filtered_results = self.filter_results(raw_results)

        sources = [r["title"] for r in filtered_results]
        confidence = filtered_results[0]["score"] if filtered_results else 0.0
        need_workorder = len(filtered_results) == 0 and len(raw_results) == 0

        yield {
            "type": "metadata",
            "sources": sources,
            "need_workorder": need_workorder,
            "confidence": confidence,
            "matched_count": len(filtered_results),
        }

        if not filtered_results:
            # 知识库无匹配结果
            yield {
                "type": "content",
                "content": "暂无相关知识库内容，建议详细描述故障症状后重试。\n",
            }
            yield {
                "type": "done",
                "llm_failed": False,
                "need_workorder": need_workorder,
            }
            return

        # 逐条输出知识库内容
        for item in filtered_results:
            parts = []
            parts.append(f"📖 【{item['title']}】（匹配度: {item['score']:.0%}）\n")
            if item.get("symptom"):
                parts.append(f"🔍 故障症状：{item['symptom']}\n")
            if item.get("solution"):
                parts.append(f"🔧 解决方案：{item['solution']}\n")
            if item.get("car_models"):
                parts.append(f"🚗 适用车型：{item['car_models']}\n")
            summary = "".join(parts)

            # 逐字流式输出
            for i in range(0, len(summary), 2):
                yield {
                    "type": "content",
                    "content": summary[i:i + 2],
                }
                await asyncio.sleep(0.02)

        yield {
            "type": "done",
            "llm_failed": False,
            "need_workorder": need_workorder,
        }

    def generate_workorder_summary(self, fault_desc: str, car_model: str) -> Optional[Dict]:
        prompt = WORKORDER_GENERATION_PROMPT.format(
            fault_desc=fault_desc,
            car_model=car_model,
        )
        try:
            response = llm_service.chat(prompt)
            start = response.find("{")
            end = response.rfind("}")
            if start != -1 and end != -1:
                return json.loads(response[start:end + 1])
        except Exception as e:
            print(f"[ERROR] 工单摘要生成失败: {e}")
        return None


rag_engine = RAGEngine()