"""
工单业务服务
"""
import json
from typing import Optional, Dict, List

from models.schemas import WorkOrderCreateRequest, WorkOrderStatusUpdateRequest, WorkOrderCompleteRequest
from models.database import get_db
from utils.helpers import gen_id, now_str


def get_workorder_list(
    status: Optional[str] = None,
    user_id: Optional[str] = None,
    car_model: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
) -> Dict:
    """获取工单列表"""
    with get_db() as conn:
        query = "SELECT * FROM workorders WHERE 1=1"
        params = []

        if status:
            query += " AND status = ?"
            params.append(status)
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        if car_model:
            query += " AND car_model LIKE ?"
            params.append(f"%{car_model}%")

        query += " ORDER BY created_at DESC"

        offset = (page - 1) * page_size
        query += f" LIMIT {page_size} OFFSET {offset}"

        rows = conn.execute(query, params).fetchall()
        items = []
        for row in rows:
            items.append({
                "id": row["id"],
                "user_id": row["user_id"],
                "chat_id": row["chat_id"],
                "car_model": row["car_model"],
                "fault_desc": row["fault_desc"],
                "ai_analysis": row["ai_analysis"],
                "status": row["status"],
                "repair_record": row["repair_record"],
                "cost": row["cost"],
                "parts_used": row["parts_used"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            })

        count_query = "SELECT COUNT(*) FROM workorders WHERE 1=1"
        if params:
            total = conn.execute(count_query, params).fetchone()[0]
        else:
            total = conn.execute("SELECT COUNT(*) FROM workorders").fetchone()[0]

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }


def get_workorder_detail(workorder_id: str) -> Optional[Dict]:
    """获取工单详情"""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM workorders WHERE id = ?", (workorder_id,)).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "user_id": row["user_id"],
            "chat_id": row["chat_id"],
            "car_model": row["car_model"],
            "fault_desc": row["fault_desc"],
            "ai_analysis": row["ai_analysis"],
            "status": row["status"],
            "repair_record": row["repair_record"],
            "cost": row["cost"],
            "parts_used": row["parts_used"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }


def create_workorder(req: WorkOrderCreateRequest) -> Optional[Dict]:
    """创建工单"""
    wo_id = gen_id("wo_")
    now = now_str()

    with get_db() as conn:
        conn.execute(
            "INSERT INTO workorders (id, user_id, chat_id, car_model, fault_desc, ai_analysis, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, '待接单', ?, ?)",
            (wo_id, req.user_id, req.chat_id, req.car_model, req.fault_desc, req.ai_analysis, now, now),
        )

    return get_workorder_detail(wo_id)


def update_workorder_status(workorder_id: str, req: WorkOrderStatusUpdateRequest) -> Optional[Dict]:
    """更新工单状态"""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM workorders WHERE id = ?", (workorder_id,)).fetchone()
        if not row:
            return None
        conn.execute(
            "UPDATE workorders SET status = ?, updated_at = ? WHERE id = ?",
            (req.status.value, now_str(), workorder_id),
        )

    return get_workorder_detail(workorder_id)


def complete_workorder(workorder_id: str, req: WorkOrderCompleteRequest) -> Optional[Dict]:
    """完成工单并回填"""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM workorders WHERE id = ?", (workorder_id,)).fetchone()
        if not row:
            return None
        conn.execute(
            "UPDATE workorders SET status=?, repair_record=?, cost=?, parts_used=?, updated_at=? WHERE id=?",
            (req.status.value, req.repair_record, req.cost, req.parts_used, now_str(), workorder_id),
        )

    return get_workorder_detail(workorder_id)


def get_workorder_stats() -> Dict:
    """获取工单统计数据"""
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM workorders").fetchone()[0]
        pending = conn.execute("SELECT COUNT(*) FROM workorders WHERE status='待接单'").fetchone()[0]
        in_progress = conn.execute("SELECT COUNT(*) FROM workorders WHERE status='维修中'").fetchone()[0]
        completed = conn.execute("SELECT COUNT(*) FROM workorders WHERE status='已完成'").fetchone()[0]
        closed = conn.execute("SELECT COUNT(*) FROM workorders WHERE status='已关闭'").fetchone()[0]

        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed,
            "closed": closed,
        }