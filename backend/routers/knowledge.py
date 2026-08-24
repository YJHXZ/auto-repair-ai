"""
知识库管理 API 路由
"""
from fastapi import APIRouter, Query
from models.schemas import (
    KnowledgeCreateRequest,
    KnowledgeUpdateRequest,
    KnowledgeImportRequest,
    APIResponse,
)
from services.knowledge_service import (
    get_knowledge_list,
    get_knowledge_detail,
    create_knowledge,
    update_knowledge,
    delete_knowledge,
    import_knowledge,
)

router = APIRouter(prefix="/api/knowledge", tags=["知识库管理"])


@router.get("")
async def list_knowledge(
    car_model: str = Query(None, description="车型筛选"),
    tag: str = Query(None, description="标签筛选"),
    page: int = 1,
    page_size: int = 20,
):
    result = get_knowledge_list(car_model, tag, page, page_size)
    return APIResponse(data=result)


@router.get("/count")
async def count_knowledge():
    from models.database import get_db
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM knowledge").fetchone()[0]
    return APIResponse(data={"total": total})


@router.get("/{knowledge_id}")
async def get_detail(knowledge_id: str):
    result = get_knowledge_detail(knowledge_id)
    if not result:
        return APIResponse(code=404, message="知识条目不存在")
    return APIResponse(data=result)


@router.post("")
async def create(req: KnowledgeCreateRequest):
    result = create_knowledge(req)
    if not result:
        return APIResponse(code=500, message="创建失败")
    return APIResponse(data=result)


@router.post("/import")
async def import_ep(req: KnowledgeImportRequest):
    result = import_knowledge(req)
    return APIResponse(data=result)


@router.put("/{knowledge_id}")
async def update(knowledge_id: str, req: KnowledgeUpdateRequest):
    result = update_knowledge(knowledge_id, req)
    if not result:
        return APIResponse(code=404, message="知识条目不存在")
    return APIResponse(data=result)


@router.delete("/{knowledge_id}")
async def delete(knowledge_id: str):
    delete_knowledge(knowledge_id)
    return APIResponse(message="删除成功")