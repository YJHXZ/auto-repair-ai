"""
本地静态 Embedding（用于向量检索）
SenseNova 不提供 embedding API，使用简单的 hash-based 向量
"""
import hashlib
import math
from typing import List

from config.settings import MILVUS_EMBEDDING_DIM


class EmbeddingService:
    def __init__(self):
        self.dim = MILVUS_EMBEDDING_DIM

    def get_embedding(self, text: str) -> List[float]:
        """基于文本生成固定维度向量（hash-based，用于演示）"""
        vector = [0.0] * self.dim
        for i, ch in enumerate(text):
            idx = (hashlib.md5(text.encode()).hexdigest(), i)
            pos = int(hashlib.md5(str(idx).encode()).hexdigest(), 16) % self.dim
            val = math.sin((ord(ch) + i * 7) * 0.1) * 0.5
            vector[pos] = max(-1.0, min(1.0, vector[pos] + val))

        # L2 归一化
        norm = math.sqrt(sum(v * v for v in vector))
        if norm > 0:
            vector = [v / norm for v in vector]
        return vector

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        return [self.get_embedding(t) for t in texts]


embedding_service = EmbeddingService()