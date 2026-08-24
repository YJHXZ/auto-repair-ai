"""
汽修AI智能问答与工单系统 — 主入口
"""
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import APP_NAME, APP_VERSION, HOST, PORT, DEBUG
from models.database import init_db
from routers.chat import router as chat_router
from routers.workorder import router as workorder_router
from routers.knowledge import router as knowledge_router
from routers.review import router as review_router
from routers.system import router as system_router
from routers.websocket_chat import router as ws_router

app = FastAPI(title=APP_NAME, version=APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(workorder_router)
app.include_router(knowledge_router)
app.include_router(review_router)
app.include_router(system_router)
app.include_router(ws_router)

# 同步初始化数据库（放在 app 创建之后、uvicorn.run 之前，确保端口监听前完成）
init_db()

if __name__ == "__main__":
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    import uvicorn
    print(f"[{APP_NAME}] 启动中... http://{HOST}:{PORT}", flush=True)
    print("[提示] 按 Ctrl+C 停止服务", flush=True)
    print("[诊断] 即将调用 uvicorn.run()...", flush=True)
    try:
        uvicorn.run(app, host=HOST, port=PORT, log_level="info", lifespan="off")
    except OSError as e:
        print(f"[ERROR] 端口 {PORT} 被占用: {e}", flush=True)
        print("[解决] 请运行: taskkill /F /IM python.exe", flush=True)
        sys.exit(1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)
    print("[诊断] uvicorn.run() 已结束", flush=True)