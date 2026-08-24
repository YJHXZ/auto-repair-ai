"""
知识库业务服务
"""
import uuid
import json
from typing import List, Optional, Dict

from models.schemas import KnowledgeCreateRequest, KnowledgeUpdateRequest, KnowledgeImportRequest, KnowledgeResponse
from models.database import get_db
from utils.helpers import gen_id, now_str, safe_json_dump, safe_json_loads
from core.vector_store import vector_store
from core.embedding import embedding_service


def _make_id() -> str:
    return gen_id("k_")


def _make_text(item: dict) -> str:
    """构建用于向量化和检索的文本"""
    parts = [item.get("title", ""), item.get("symptom", ""), item.get("solution", "")]
    return " ".join(parts)


def get_knowledge_list(
    car_model: Optional[str] = None,
    tag: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
) -> Dict:
    """获取知识库列表"""
    with get_db() as conn:
        query = "SELECT * FROM knowledge WHERE 1=1"
        params = []

        if car_model:
            query += " AND car_models LIKE ?"
            params.append(f"%{car_model}%")

        if tag:
            query += " AND tags LIKE ?"
            params.append(f"%{tag}%")

        query += " ORDER BY updated_at DESC"

        count_query = "SELECT COUNT(*) FROM knowledge WHERE 1=1"
        if car_model:
            count_query += " AND car_models LIKE ?"
        if tag:
            count_query += " AND tags LIKE ?"
        total = conn.execute(count_query, params).fetchone()[0]

        offset = (page - 1) * page_size
        query += f" LIMIT {page_size} OFFSET {offset}"
        rows = conn.execute(query, params).fetchall()

        items = []
        for row in rows:
            items.append({
                "id": row["id"],
                "title": row["title"],
                "symptom": row["symptom"],
                "solution": row["solution"],
                "car_models": safe_json_loads(row["car_models"]),
                "tags": safe_json_loads(row["tags"]),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }


def get_knowledge_detail(knowledge_id: str) -> Optional[Dict]:
    """获取知识库详情"""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM knowledge WHERE id = ?", (knowledge_id,)).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "title": row["title"],
            "symptom": row["symptom"],
            "solution": row["solution"],
            "car_models": safe_json_loads(row["car_models"]),
            "tags": safe_json_loads(row["tags"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }


def create_knowledge(req: KnowledgeCreateRequest) -> Optional[Dict]:
    """创建知识条目（含向量化入库）"""
    knowledge_id = _make_id()
    now = now_str()

    with get_db() as conn:
        conn.execute(
            "INSERT INTO knowledge (id, title, symptom, solution, car_models, tags, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (knowledge_id, req.title, req.symptom, req.solution,
             safe_json_dump(req.car_models), safe_json_dump(req.tags), now, now),
        )

    # 向量化并入库
    _index_knowledge(knowledge_id, req.title, req.symptom, req.solution, req.car_models, req.tags)

    return get_knowledge_detail(knowledge_id)


def update_knowledge(knowledge_id: str, req: KnowledgeUpdateRequest) -> Optional[Dict]:
    """更新知识条目"""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM knowledge WHERE id = ?", (knowledge_id,)).fetchone()
        if not row:
            return None

        title = req.title or row["title"]
        symptom = req.symptom or row["symptom"]
        solution = req.solution or row["solution"]
        car_models = req.car_models if req.car_models is not None else safe_json_loads(row["car_models"])
        tags = req.tags if req.tags is not None else safe_json_loads(row["tags"])

        conn.execute(
            "UPDATE knowledge SET title=?, symptom=?, solution=?, car_models=?, tags=?, updated_at=? WHERE id=?",
            (title, symptom, solution, safe_json_dump(car_models), safe_json_dump(tags), now_str(), knowledge_id),
        )

    # 重新向量化
    _index_knowledge(knowledge_id, title, symptom, solution, car_models, tags)

    return get_knowledge_detail(knowledge_id)


def delete_knowledge(knowledge_id: str) -> bool:
    """删除知识条目"""
    with get_db() as conn:
        conn.execute("DELETE FROM knowledge WHERE id = ?", (knowledge_id,))

    # 删除向量
    vector_store.delete([knowledge_id])
    return True


def import_knowledge(req: KnowledgeImportRequest) -> Dict:
    """批量导入知识"""
    # 按空行分隔，每段作为一个知识条目
    entries = [block.strip() for block in req.content.split("\n\n") if block.strip()]

    created = 0
    errors = []

    for idx, block in enumerate(entries):
        try:
            # 解析结构化条目: 标题 | 症状 | 解决方案
            lines = [line.strip() for line in block.split("\n") if line.strip()]

            # 如果含有|分隔
            if "|" in block:
                parts = [p.strip() for p in block.split("|")]
                title = parts[0] if len(parts) > 0 else f"导入条目{idx+1}"
                symptom = parts[1] if len(parts) > 1 else parts[0]
                solution = parts[2] if len(parts) > 2 else parts[0]
            else:
                # 按行号分配
                title = lines[0] if len(lines) > 0 else f"导入条目{idx+1}"
                symptom = lines[0]
                solution = "\n".join(lines[1:]) if len(lines) > 1 else lines[0]

            km = req.car_models
            tg = req.tags
            item = KnowledgeCreateRequest(
                title=title,
                symptom=symptom,
                solution=solution,
                car_models=km,
                tags=tg,
            )
            result = create_knowledge(item)
            if result:
                created += 1
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    return {"created": created, "errors": errors}


def _index_knowledge(knowledge_id: str, title: str, symptom: str, solution: str, car_models: List[str], tags: List[str]):
    """将知识条目向量化并存入向量库"""
    text = _make_text({"title": title, "symptom": symptom, "solution": solution})
    embedding = embedding_service.get_embedding(text)
    if not embedding:
        return

    items = [{
        "id": knowledge_id,
        "text": text,
        "title": title,
        "car_models": safe_json_dump(car_models),
        "tags": safe_json_dump(tags),
        "embedding": embedding,
    }]
    vector_store.insert(items)