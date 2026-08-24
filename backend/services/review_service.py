"""
语义审核业务服务
"""
from typing import Optional, Dict, List

from models.database import get_db
from utils.helpers import gen_id, now_str


def add_new_semantics(text: str, context: str, user_id: Optional[str]) -> Dict:
    """新增待审核语义"""
    sid = gen_id("s_")
    now = now_str()

    with get_db() as conn:
        conn.execute(
            "INSERT INTO new_semantics (id, text, context, user_id, status, created_at) VALUES (?, ?, ?, ?, '待审核', ?)",
            (sid, text, context, user_id, now),
        )

    return get_semantics_detail(sid)


def get_semantics_list(status: Optional[str] = None, page: int = 1, page_size: int = 20) -> Dict:
    """获取待审核语义列表"""
    with get_db() as conn:
        query = "SELECT * FROM new_semantics WHERE 1=1"
        params = []

        if status:
            query += " AND status = ?"
            params.append(status)

        if params:
            total = conn.execute("SELECT COUNT(*) FROM new_semantics WHERE status = ?", params).fetchone()[0]
        else:
            total = conn.execute("SELECT COUNT(*) FROM new_semantics").fetchone()[0]

        offset = (page - 1) * page_size
        query += f" ORDER BY created_at DESC LIMIT {page_size} OFFSET {offset}"

        rows = conn.execute(query, params).fetchall()
        items = []
        for row in rows:
            items.append({
                "id": row["id"],
                "text": row["text"],
                "context": row["context"],
                "user_id": row["user_id"],
                "status": row["status"],
                "review_note": row["review_note"],
                "created_at": row["created_at"],
            })

        return {"items": items, "total": total, "page": page, "page_size": page_size}


def get_semantics_detail(sid: str) -> Optional[Dict]:
    """获取单条语义详情"""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM new_semantics WHERE id = ?", (sid,)).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "text": row["text"],
            "context": row["context"],
            "user_id": row["user_id"],
            "status": row["status"],
            "review_note": row["review_note"],
            "created_at": row["created_at"],
        }


def approve_semantics(sid: str, solution: str, car_models: List[str], tags: List[str], note: str = "") -> Optional[Dict]:
    """通过审核并入库"""
    from services.knowledge_service import create_knowledge
    from models.schemas import KnowledgeCreateRequest

    with get_db() as conn:
        row = conn.execute("SELECT * FROM new_semantics WHERE id = ?", (sid,)).fetchone()
        if not row:
            return None

        # 更新审核状态
        conn.execute(
            "UPDATE new_semantics SET status='已通过', review_note=? WHERE id=?",
            (note, sid),
        )

        original_text = row["text"]

    # 入库到知识库
    item = KnowledgeCreateRequest(
        title=original_text,
        symptom=original_text,
        solution=solution,
        car_models=car_models,
        tags=tags,
    )
    create_knowledge(item)

    return get_semantics_detail(sid)


def reject_semantics(sid: str, note: str = "") -> Optional[Dict]:
    """驳回"""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM new_semantics WHERE id = ?", (sid,)).fetchone()
        if not row:
            return None
        conn.execute("UPDATE new_semantics SET status='已驳回', review_note=? WHERE id=?", (note, sid))

    return get_semantics_detail(sid)