"""
系统配置 API 路由
支持动态配置 AI 模型 Key（ERNIE / SenseNova）
"""
import http.client
import json
from fastapi import APIRouter
from models.schemas import SystemConfigRequest, APIResponse
from config.settings import SIMILARITY_THRESHOLD, CHAT_CONTEXT_WINDOW, MILVUS_SEARCH_TOP_K
from core.rag import rag_engine
from core.llm import llm_service

router = APIRouter(prefix="/api/system", tags=["系统配置"])


class TestErnieRequest:
    def __init__(self, access_key: str, secret_key: str):
        self.access_key = access_key
        self.secret_key = secret_key


class TestSenseNovaRequest:
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model


_runtime_config = {
    "similarity_threshold": SIMILARITY_THRESHOLD,
    "chat_context_window": CHAT_CONTEXT_WINDOW,
    "rag_search_top_k": MILVUS_SEARCH_TOP_K,
    # ERNIE / 百度千帆
    "ernie_access_key": "",
    "ernie_secret_key": "",
    "ernie_model": "",
    # SenseNova
    "sensenova_api_key": "",
    "sensenova_model": "",
}


@router.get("/config")
async def get_config():
    return APIResponse(data=_runtime_config)


@router.put("/config")
async def update_config(req: SystemConfigRequest):
    changed = False

    if req.similarity_threshold is not None:
        _runtime_config["similarity_threshold"] = req.similarity_threshold
        rag_engine.update_config(threshold=req.similarity_threshold)
        changed = True
    if req.chat_context_window is not None:
        _runtime_config["chat_context_window"] = req.chat_context_window
        changed = True
    if req.rag_search_top_k is not None:
        _runtime_config["rag_search_top_k"] = req.rag_search_top_k
        rag_engine.update_config(top_k=req.rag_search_top_k)
        changed = True

    # ERNIE / 百度千帆
    if req.ernie_access_key is not None and req.ernie_access_key:
        _runtime_config["ernie_access_key"] = req.ernie_access_key
        llm_service.update_keys(access_key=req.ernie_access_key)
        changed = True
    if req.ernie_secret_key is not None and req.ernie_secret_key:
        _runtime_config["ernie_secret_key"] = req.ernie_secret_key
        llm_service.update_keys(secret_key=req.ernie_secret_key)
        changed = True
    if req.ernie_model:
        _runtime_config["ernie_model"] = req.ernie_model
        llm_service.update_keys(model=req.ernie_model)
        changed = True

    # SenseNova
    if req.sensenova_api_key is not None:
        _runtime_config["sensenova_api_key"] = req.sensenova_api_key
        llm_service.update_sensenova(api_key=req.sensenova_api_key)
        changed = True
    if req.sensenova_model:
        _runtime_config["sensenova_model"] = req.sensenova_model
        llm_service.update_sensenova(model=req.sensenova_model)
        changed = True

    return APIResponse(data=_runtime_config, message="配置已保存" if changed else "无变更")


@router.post("/test-ernie")
async def test_ernie(req_body: dict):
    """测试 ERNIE 连接（获取 token + 发送测试消息）"""
    access_key = req_body.get("access_key", "")
    secret_key = req_body.get("secret_key", "")
    try:
        conn = http.client.HTTPSConnection("aip.baidubce.com", timeout=10)
        url = f"/oauth/2.0/token?grant_type=client_credentials&client_id={access_key}&client_secret={secret_key}"
        conn.request("POST", url, headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        data = json.loads(resp.read().decode())
        conn.close()
        if "access_token" in data:
            return APIResponse(data={"ok": True, "result": "token 获取成功"})
        return APIResponse(data={"ok": False, "error": data.get("error", "未知错误")})
    except Exception as e:
        return APIResponse(data={"ok": False, "error": str(e)})


@router.post("/test-sensenova")
async def test_sensenova(req_body: dict):
    """测试 SenseNova 连接"""
    api_key = req_body.get("api_key", "")
    model = req_body.get("model", "sensenova-6.7-flash-lite")
    try:
        payload = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": "你好，请回复你好"}],
        }).encode("utf-8")
        conn = http.client.HTTPSConnection("token.sensenova.cn", timeout=30)
        conn.request("POST", "/v1/chat/completions",
                     body=payload,
                     headers={"Content-Type": "application/json",
                              "Authorization": f"Bearer {api_key}"})
        resp = conn.getresponse()
        data = json.loads(resp.read().decode())
        conn.close()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        if content:
            return APIResponse(data={"ok": True, "result": content.strip()})
        return APIResponse(data={"ok": False, "error": "未返回有效内容"})
    except Exception as e:
        return APIResponse(data={"ok": False, "error": str(e)})