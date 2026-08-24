"""
Pydantic 数据模型定义
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


# ========================
# 枚举类型
# ========================

class WorkOrderStatus(str, Enum):
    PENDING = "待接单"
    IN_PROGRESS = "维修中"
    COMPLETED = "已完成"
    CLOSED = "已关闭"


class ReviewStatus(str, Enum):
    PENDING = "待审核"
    APPROVED = "已通过"
    REJECTED = "已驳回"


class UserUrgency(str, Enum):
    URGENT = "紧急"
    NORMAL = "一般"
    WAITABLE = "可等待"


# ========================
# 请求模型
# ========================

class ChatRequest(BaseModel):
    message: str = Field(..., description="用户消息")
    car_model: Optional[str] = Field(None, description="车型信息")
    session_id: Optional[str] = Field(None, description="会话ID，用于多轮对话")


class WorkOrderCreateRequest(BaseModel):
    user_id: str = Field(..., description="车主ID")
    chat_id: Optional[str] = Field(None, description="关联对话ID")
    car_model: str = Field(..., description="车型")
    fault_desc: str = Field(..., description="故障描述")
    ai_analysis: Optional[str] = Field(None, description="AI初步分析")


class WorkOrderStatusUpdateRequest(BaseModel):
    status: WorkOrderStatus = Field(..., description="新状态")


class WorkOrderCompleteRequest(BaseModel):
    status: WorkOrderStatus = Field(default=WorkOrderStatus.COMPLETED)
    repair_record: Optional[str] = Field(None, description="维修记录")
    cost: Optional[float] = Field(None, description="维修费用")
    parts_used: Optional[str] = Field(None, description="使用配件")


class KnowledgeCreateRequest(BaseModel):
    title: str = Field(..., description="知识标题")
    symptom: str = Field(..., description="故障症状")
    solution: str = Field(..., description="解决方案")
    car_models: List[str] = Field(default_factory=list, description="关联车型")
    tags: List[str] = Field(default_factory=list, description="故障标签")


class KnowledgeUpdateRequest(BaseModel):
    title: Optional[str] = None
    symptom: Optional[str] = None
    solution: Optional[str] = None
    car_models: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class KnowledgeImportRequest(BaseModel):
    title: str = Field(..., description="批量导入标题")
    content: str = Field(..., description="文档内容，支持多条目（空行分隔）")
    car_models: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)


class ReviewApproveRequest(BaseModel):
    solution: str = Field(..., description="补充的解决方案")
    car_models: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)


class SystemConfigRequest(BaseModel):
    similarity_threshold: Optional[float] = Field(None, ge=0.0, le=1.0)
    chat_context_window: Optional[int] = Field(None, ge=1, le=50)
    rag_search_top_k: Optional[int] = Field(None, ge=1, le=20)
    # ERNIE / 百度千帆
    ernie_access_key: Optional[str] = None
    ernie_secret_key: Optional[str] = None
    ernie_model: Optional[str] = None
    # SenseNova
    sensenova_api_key: Optional[str] = None
    sensenova_model: Optional[str] = None


# ========================
# 响应模型
# ========================

class ChatResponse(BaseModel):
    session_id: str
    answer: str
    sources: List[str] = Field(default_factory=list, description="引用知识条目")
    need_workorder: bool = Field(default=False, description="是否需要生成工单")


class ChatMessage(BaseModel):
    role: str = Field(..., description="user/assistant")
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class WorkOrderResponse(BaseModel):
    id: str
    user_id: str
    chat_id: Optional[str]
    car_model: str
    fault_desc: str
    ai_analysis: Optional[str]
    status: WorkOrderStatus
    repair_record: Optional[str]
    cost: Optional[float]
    parts_used: Optional[str]
    created_at: datetime
    updated_at: datetime


class KnowledgeResponse(BaseModel):
    id: str
    title: str
    symptom: str
    solution: str
    car_models: List[str]
    tags: List[str]
    created_at: datetime
    updated_at: datetime


class ReviewResponse(BaseModel):
    id: str
    text: str
    context: str
    user_id: str
    status: ReviewStatus
    review_note: Optional[str]
    created_at: datetime


class SystemConfigResponse(BaseModel):
    similarity_threshold: float
    chat_context_window: int
    rag_search_top_k: int


# ========================
# 通用响应
# ========================

class APIResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None