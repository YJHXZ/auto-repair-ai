"""
Milvus Lite 向量数据库服务
轻量嵌入式部署，无需 Docker/服务器
支持 pymilvus 安装与内存回退两种模式
"""
from __future__ import annotations

import os
import math
import json
import uuid
from typing import List, Dict, Optional, Any

try:
    from pymilvus import (
        connections,
        CollectionSchema,
        FieldSchema,
        DataType,
        Collection,
    )
    HAS_PYMILVUS = True
except ImportError:
    HAS_PYMILVUS = False
    print("[WARNING] pymilvus 未安装，将使用内存向量存储（适合开发/演示）")

from config.settings import (
    MILVUS_COLLECTION_NAME,
    MILVUS_EMBEDDING_DIM,
    MILVUS_DATA_DIR,
)


class MilvusVectorStore:
    """向量存储服务 — 支持 Milvus Lite + 内存回退"""

    def __init__(self):
        self._connected = False
        self._connect_attempted = False
        self._memory_vectors: Dict[str, List[float]] = {}
        self._memory_texts: Dict[str, dict] = {}

    def _try_connect(self):
        if self._connect_attempted or self._connected:
            return
        self._connect_attempted = True
        try:
            import time
            time.sleep(0)  # yield control
            self._connect()
        except Exception as e:
            print(f"[WARNING] Milvus Lite 连接失败: {e}，使用内存向量存储")
            self._connected = False

    def _connect(self):
        """连接 Milvus Lite 本地实例"""
        try:
            uri = f"sqlite:///{os.path.join(MILVUS_DATA_DIR, 'milvus_lite.db')}"
            os.makedirs(MILVUS_DATA_DIR, exist_ok=True)
            connections.connect(alias="default", uri=uri)
            self._connected = True

            schema = CollectionSchema(fields=[
                FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=64, is_primary=True),
                FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=10000),
                FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=512),
                FieldSchema(name="car_models", dtype=DataType.VARCHAR, max_length=512),
                FieldSchema(name="tags", dtype=DataType.VARCHAR, max_length=512),
                FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=MILVUS_EMBEDDING_DIM),
            ], description="汽修维修知识库向量索引")

            if Collection.exists(MILVUS_COLLECTION_NAME):
                self._collection = Collection(MILVUS_COLLECTION_NAME)
            else:
                self._collection = Collection(name=MILVUS_COLLECTION_NAME, schema=schema)
                self._collection.create_index(
                    field_name="embedding",
                    index_params={"index_type": "FLAT", "metric_type": "COSINE"},
                )
            self._collection.load()
            print("[OK] Milvus Lite 连接成功")
        except Exception as e:
            print(f"[WARNING] Milvus Lite 连接失败: {e}，使用内存向量存储")
            self._connected = False

    def insert(self, items: List[Dict[str, Any]]) -> bool:
        if not self._connected:
            return self._memory_insert(items)

        try:
            data = {
                "id": [item["id"] for item in items],
                "text": [item["text"] for item in items],
                "title": [item["title"] for item in items],
                "car_models": [item.get("car_models", "[]") for item in items],
                "tags": [item.get("tags", "[]") for item in items],
                "embedding": [item["embedding"] for item in items],
            }
            self._collection.insert(data)
            self._collection.flush()
            return True
        except Exception as e:
            print(f"[ERROR] 向量插入失败: {e}")
            return False

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict]:
        if not self._connected:
            return self._memory_search(query_embedding, top_k)

        try:
            results = self._collection.search(
                data=[query_embedding],
                params={"metric_type": "COSINE", "topk": top_k},
                output_fields=["id", "text", "title", "car_models", "tags"],
                limit=top_k,
            )
            output = []
            for hits in results:
                for hit in hits:
                    output.append({
                        "id": hit.fields["id"],
                        "text": hit.fields["text"],
                        "title": hit.fields["title"],
                        "score": float(hit.distance),
                        "car_models": hit.fields.get("car_models", "[]"),
                        "tags": hit.fields.get("tags", "[]"),
                    })
            return output
        except Exception as e:
            print(f"[ERROR] 向量检索失败: {e}")
            return []

    def delete(self, ids: List[str]) -> bool:
        if not self._connected:
            for id_ in ids:
                self._memory_vectors.pop(id_, None)
                self._memory_texts.pop(id_, None)
            return True
        try:
            self._collection.delete(f"id in {ids}")
            self._collection.flush()
            return True
        except Exception as e:
            print(f"[ERROR] 向量删除失败: {e}")
            return False

    def get_count(self) -> int:
        if not self._connected:
            return len(self._memory_vectors)
        try:
            return self._collection.num_entities
        except Exception:
            return 0

    def flush(self):
        if self._connected and hasattr(self, '_collection'):
            self._collection.flush()

    # ====== 内存回退模式 ======

    def _memory_insert(self, items: List[Dict]) -> bool:
        for item in items:
            self._memory_vectors[item["id"]] = item["embedding"]
            self._memory_texts[item["id"]] = {
                "text": item["text"],
                "title": item["title"],
                "car_models": item.get("car_models", "[]"),
                "tags": item.get("tags", "[]"),
            }
        return True

    def _memory_search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict]:
        def cosine_similarity(a: List[float], b: List[float]) -> float:
            dot = sum(x * y for x, y in zip(a, b))
            norm_a = math.sqrt(sum(x * x for x in a))
            norm_b = math.sqrt(sum(x * x for x in b))
            if norm_a == 0 or norm_b == 0:
                return 0.0
            return dot / (norm_a * norm_b)

        scores = []
        for vec_id, vec in self._memory_vectors.items():
            score = cosine_similarity(query_embedding, vec)
            scores.append((vec_id, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return [
            {
                "id": vec_id,
                "text": self._memory_texts[vec_id]["text"],
                "title": self._memory_texts[vec_id]["title"],
                "score": score,
                "car_models": self._memory_texts[vec_id]["car_models"],
                "tags": self._memory_texts[vec_id]["tags"],
            }
            for vec_id, score in scores[:top_k]
        ]


# 单例实例
vector_store = MilvusVectorStore()