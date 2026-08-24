"""
WebSocket 流式问答（供小程序使用，小程序不支持 SSE/ReadableStream）
"""
import json
from fastapi import APIRouter, WebSocket

from services.chat_service import chat_stream

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/chat")
async def ws_chat(websocket: WebSocket):
    await websocket.accept()

    # 等客户端发第一条消息
    try:
        raw = await websocket.receive_text()
        data = json.loads(raw)
        message = data.get("message", "")
        car_model = data.get("car_model")
        session_id = data.get("session_id", "anonymous")
    except Exception:
        await websocket.close()
        return

    if not message:
        await websocket.close()
        return

    async_gen = chat_stream(message, car_model, session_id)
    async for chunk in async_gen:
        text = f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
        await websocket.send_text(text)
        if chunk["type"] == "done":
            break

    try:
        await websocket.close()
    except Exception:
        pass