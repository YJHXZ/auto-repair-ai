"""
工单管理 API 路由
"""
from fastapi import APIRouter, Query
from models.schemas import (
    WorkOrderCreateRequest,
    WorkOrderStatusUpdateRequest,
    WorkOrderCompleteRequest,
    APIResponse,
)
from services.workorder_service import (
    get_workorder_list,
    get_workorder_detail,
    create_workorder,
    update_workorder_status,
    complete_workorder,
    get_workorder_stats,
)

router = APIRouter(prefix="/api/workorders", tags=["工单管理"])


@router.get("")
async def list_workorders(
    status: str = Query(None, description="状态筛选"),
    user_id: str = Query(None, description="车主ID"),
    car_model: str = Query(None, description="车型筛选"),
    page: int = 1,
    page_size: int = 20,
):
    result = get_workorder_list(status, user_id, car_model, page, page_size)
    return APIResponse(data=result)


@router.get("/stats")
async def workorder_stats():
    result = get_workorder_stats()
    return APIResponse(data=result)


@router.get("/{workorder_id}")
async def get_detail(workorder_id: str):
    result = get_workorder_detail(workorder_id)
    if not result:
        return APIResponse(code=404, message="工单不存在")
    return APIResponse(data=result)


@router.post("")
async def create_workorder_ep(req: WorkOrderCreateRequest):
    result = create_workorder(req)
    if not result:
        return APIResponse(code=500, message="工单创建失败")
    return APIResponse(data=result)


@router.patch("/{workorder_id}/status")
async def update_status(workorder_id: str, req: WorkOrderStatusUpdateRequest):
    result = update_workorder_status(workorder_id, req)
    if not result:
        return APIResponse(code=404, message="工单不存在")
    return APIResponse(data=result)


@router.patch("/{workorder_id}/complete")
async def complete(workorder_id: str, req: WorkOrderCompleteRequest):
    result = complete_workorder(workorder_id, req)
    if not result:
        return APIResponse(code=404, message="工单不存在")
    return APIResponse(data=result)