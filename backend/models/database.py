"""
本地数据存储 — 使用 SQLite 管理业务数据
"""
import json
import os
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

from config.settings import DATA_DIR


# 确保数据目录存在
os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "car_repair.db")


@contextmanager
def get_db():
    """获取数据库连接的上下文管理器"""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """初始化数据库表结构"""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                symptom TEXT NOT NULL,
                solution TEXT NOT NULL,
                car_models TEXT DEFAULT '[]',
                tags TEXT DEFAULT '[]',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS workorders (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                chat_id TEXT,
                car_model TEXT NOT NULL,
                fault_desc TEXT NOT NULL,
                ai_analysis TEXT,
                status TEXT DEFAULT '待接单',
                repair_record TEXT,
                cost REAL,
                parts_used TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_records (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                messages TEXT NOT NULL,
                car_model TEXT,
                workorder_id TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (workorder_id) REFERENCES workorders(id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS new_semantics (
                id TEXT PRIMARY KEY,
                text TEXT NOT NULL,
                context TEXT,
                user_id TEXT,
                status TEXT DEFAULT '待审核',
                review_note TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE,
                phone TEXT,
                password_hash TEXT,
                role TEXT DEFAULT 'user',
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS system_config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        # 初始化默认配置
        conn.execute("""
            INSERT OR IGNORE INTO system_config (key, value)
            VALUES ('similarity_threshold', '0.6'),
                   ('chat_context_window', '10'),
                   ('rag_search_top_k', '5')
        """)