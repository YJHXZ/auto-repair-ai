"""
LLM 服务 — ERNIE（主）+ SenseNova（备用）
"""
import http.client
import json
import threading
from typing import Iterator, List, Dict, Optional

from config.settings import (
    ERNIE_ACCESS_KEY, ERNIE_SECRET_KEY, ERNIE_MODEL,
    SENSENOVA_API_KEY, SENSENOVA_MODEL,
)

ERNIE_TOKEN_URL = "https://aip.baidubce.com/oauth/2.0/token"
ERNIE_CHAT_URL = f"/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/{ERNIE_MODEL}"
SENSENOVA_HOST = "token.sensenova.cn"
SENSENOVA_PATH = "/v1/chat/completions"


class LLMService:
    def __init__(self):
        self.ernie_ak = ERNIE_ACCESS_KEY
        self.ernie_sk = ERNIE_SECRET_KEY
        self.ernie_model = ERNIE_MODEL
        self.sensenova_key = SENSENOVA_API_KEY
        self.sensenova_model = SENSENOVA_MODEL
        self._ernie_token = None
        self._token_lock = threading.Lock()

    def update_keys(self, access_key: Optional[str] = None, secret_key: Optional[str] = None,
                     model: Optional[str] = None):
        """动态更新 ERNIE API Key / 模型（后台配置接口调用）"""
        if access_key:
            self.ernie_ak = access_key
            with self._token_lock:
                self._ernie_token = None
        if secret_key:
            self.ernie_sk = secret_key
        if model:
            self.ernie_model = model
        print(f"[LLM] ERNIE 配置已更新: ak={'已设置' if self.ernie_ak else '未设置'}, model={self.ernie_model}")

    def update_sensenova(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """动态更新 SenseNova 配置"""
        if api_key is not None:
            self.sensenova_key = api_key
        if model:
            self.sensenova_model = model
        print(f"[LLM] SenseNova 配置已更新: key={'已设置' if self.sensenova_key else '未设置'}, model={self.sensenova_model}")

    def _get_ernie_token(self) -> str:
        if self._ernie_token:
            return self._ernie_token
        with self._token_lock:
            if self._ernie_token:
                return self._ernie_token
            try:
                conn = http.client.HTTPSConnection("aip.baidubce.com", timeout=10)
                url = f"/oauth/2.0/token?grant_type=client_credentials&client_id={self.ernie_ak}&client_secret={self.ernie_sk}"
                conn.request("POST", url, headers={"Content-Type": "application/json"})
                resp = conn.getresponse()
                data = json.loads(resp.read().decode())
                conn.close()
                self._ernie_token = data["access_token"]
                print(f"[LLM] ERNIE token 获取成功")
                return self._ernie_token
            except Exception as e:
                print(f"[LLM] ERNIE token 获取失败: {e}")
                return ""

    def _ernie_chat(self, prompt: str) -> Optional[str]:
        token = self._get_ernie_token()
        if not token:
            return None
        try:
            messages = [
                {"role": "system", "content": "你是一位资深汽车维修技师"},
                {"role": "user", "content": prompt},
            ]
            payload = json.dumps({"messages": messages}).encode("utf-8")
            conn = http.client.HTTPSConnection("aip.baidubce.com", timeout=10)
            conn.request("POST", f"{ERNIE_CHAT_URL}?access_token={token}",
                         body=payload, headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            data = json.loads(resp.read().decode())
            conn.close()
            if "error_code" in data:
                print(f"[LLM] ERNIE 错误: {data}")
                return None
            return data.get("result", "")
        except Exception as e:
            print(f"[LLM] ERNIE 调用失败: {e}")
            return None

    def _sensenova_chat(self, prompt: str) -> Optional[str]:
        if not self.sensenova_key:
            return None
        try:
            payload = json.dumps({
                "model": self.sensenova_model,
                "messages": [{"role": "user", "content": prompt}],
            }).encode("utf-8")
            conn = http.client.HTTPSConnection(SENSENOVA_HOST, timeout=60)
            conn.request("POST", SENSENOVA_PATH,
                         body=payload,
                         headers={"Content-Type": "application/json",
                                  "Authorization": f"Bearer {self.sensenova_key}"})
            resp = conn.getresponse()
            data = json.loads(resp.read().decode())
            conn.close()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                return content.strip()
        except Exception as e:
            print(f"[LLM] SenseNova 调用失败: {e}")
        return None

    def chat(self, prompt: str) -> str:
        # ERNIE 为主模型，SenseNova 为备用
        result = self._ernie_chat(prompt)
        if result:
            return result
        result = self._sensenova_chat(prompt)
        if result:
            return result
        return "系统暂时不可用，请稍后重试。"

    def chat_stream(self, prompt: str) -> Iterator[str]:
        result = self._ernie_chat(prompt)
        if not result:
            result = self._sensenova_chat(prompt)
        if result:
            for ch in result:
                yield ch
            return
        yield "__LLM_ERROR__"


llm_service = LLMService()