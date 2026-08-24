"""
工具函数
"""
import uuid
import hashlib
import json
from datetime import datetime
from typing import Any, Optional

try:
    from passlib.context import CryptContext
    _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    HAS_BCRYPT = True
except ImportError:
    HAS_BCRYPT = False


def gen_id(prefix: str = "") -> str:
    """生成唯一ID"""
    uid = uuid.uuid4().hex[:12]
    return f"{prefix}{uid}" if prefix else uid


def now_str() -> str:
    """当前时间字符串"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def safe_json_dump(obj) -> str:
    """安全JSON序列化"""
    return json.dumps(obj, ensure_ascii=False, default=str)


def safe_json_loads(text: str) -> Any:
    """安全JSON反序列化"""
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {}


def hash_password(password: str) -> str:
    """密码哈希（bcrypt）"""
    if HAS_BCRYPT:
        return _pwd_context.hash(password)
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """验证密码"""
    if HAS_BCRYPT and _pwd_context.verify(password, hashed):
        return True
    return hashlib.sha256(password.encode()).hexdigest() == hashed