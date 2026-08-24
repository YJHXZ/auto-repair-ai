"""
语义审核 API 路由
"""
from fastapi import APIRouter, Query
from models.schemas import ReviewApproveRequest, APIResponse
from services.review_service import (
    get_semantics_list,
    get_semantics_detail,
    approve_semantics,
    reject_semantics,
    add_new_semantics,
)

router = APIRouter(prefix="/api/review", tags=["语义审核"])


@router.get("")
async def list_semantics(
    status: str = Query("待审核", description="审核状态"),
    page: int = 1,
    page_size: int = 20,
):
    result = get_semantics_list(status, page, page_size)
    return APIResponse(data=result)


@router.get("/{sid}")
async def get_detail(sid: str):
    result = get_semantics_detail(sid)
    if not result:
        return APIResponse(code=404, message="语义记录不存在")
    return APIResponse(data=result)


@router.post("/{sid}/approve")
async def approve(sid: str, req: ReviewApproveRequest):
    result = approve_semantics(sid, req.solution, req.car_models, req.tags)
    if not result:
        return APIResponse(code=404, message="语义记录不存在")
    return APIResponse(data=result)


@router.post("/{sid}/reject")
async def reject(sid: str, note: str = ""):
    result = reject_semantics(sid, note)
    if not result:
        return APIResponse(code=404, message="语义记录不存在")
    return APIResponse(data=result)