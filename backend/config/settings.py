"""
系统配置 — 兼容新旧环境变量名，支持本地原型开发
敏感信息从环境变量读取，避免硬编码
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ========================
# 系统配置
# ========================

APP_NAME = "汽修AI智能问答与工单系统"
APP_VERSION = "1.0.0"
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
CORS_ORIGINS = ["*"]

# ========================
# 百度千帆 / ERNIE API 配置（兼容新旧变量名）
# ========================

ERNIE_ACCESS_KEY = (
    os.environ.get("ERNIE_ACCESS_KEY")
    or os.environ.get("QIANFAN_ACCESS_KEY", "")
)
ERNIE_SECRET_KEY = (
    os.environ.get("ERNIE_SECRET_KEY")
    or os.environ.get("QIANFAN_SECRET_KEY", "")
)
ERNIE_MODEL = os.environ.get("ERNIE_MODEL", "ernie-3.5-8k")

SENSENOVA_API_KEY = os.environ.get("SENSENOVA_API_KEY", "")
SENSENOVA_BASE_URL = os.environ.get("SENSENOVA_BASE_URL", "https://token.sensenova.cn/v1")
SENSENOVA_MODEL = os.environ.get("SENSENOVA_MODEL", "sensenova-6.7-flash-lite")

# ========================
# Milvus Lite 配置
# ========================

MILVUS_COLLECTION_NAME = "car_repair_knowledge"
MILVUS_EMBEDDING_DIM = 1024
MILVUS_SEARCH_TOP_K = 5

# ========================
# RAG 配置
# ========================

SIMILARITY_THRESHOLD = 0.6
CHAT_CONTEXT_WINDOW = 10

# ========================
# 本地存储（绝对路径）
# ========================

DATA_DIR = os.path.join(BASE_DIR, "data")
KNOWLEDGE_DIR = os.path.join(DATA_DIR, "knowledge")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
MILVUS_DATA_DIR = os.path.join(DATA_DIR, "vector")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(KNOWLEDGE_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(MILVUS_DATA_DIR, exist_ok=True)
