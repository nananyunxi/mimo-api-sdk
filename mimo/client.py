"""
MiMo API 客户端
"""

import os
from typing import Optional, AsyncIterator, Union, List, Dict, Any
import httpx
from loguru import logger

from mimo.models import (
    ChatCompletion,
    ChatCompletionChunk,
    ChatMessage,
    ChatCompletionsCreateParams,
)
from mimo.exceptions import (
    MiMoAPIError,
    AuthenticationError,
    RateLimitError,
    InvalidRequestError,
    APIConnectionError,
)


class MiMoClient:
    """MiMo API 客户端
    
    使用示例:
        client = MiMoClient(api_key="your-api-key")
        response = client.chat.completions.create(
            model="MiMo-V2.5-8B-Instruct",
            messages=[{"role": "user", "content": "Hello"}]
        )
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.xiaomimimo.com/v1",
        timeout: float = 30.0,
        max_retries: int = 3,
        debug: bool = False,
        http_client: Optional[httpx.Client] = None,
    ):
        """
        初始化 MiMo 客户端
        
        Args:
            api_key: MiMo API 密钥，从环境变量 MIMO_API_KEY 获取或直接传入
            base_url: API 基础 URL
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
            debug: 调试模式
            http_client: 自定义 httpx 客户端
        """
        self.api_key = api_key or os.environ.get("MIMO_API_KEY")
        if not self.api_key:
            raise AuthenticationError(
                "API key is required. Set MIMO_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.debug = debug
        
        # 配置日志
        if debug:
            logger.enable("mimo")
        
        # 使用自定义客户端或创建新客户端
        self._http_client = http_client
        self._owned_http_client = None
        
        # Chat API
        self.chat = ChatCompletions(self)
    
    @property
    def http_client(self) -> httpx.Client:
        """获取 HTTP 客户端"""
        if self._http_client:
            return self._http_client
        if not self._owned_http_client:
            self._owned_http_client = httpx.Client(
                base_url=self.base_url,
                timeout=self.timeout,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
        return self._owned_http_client
    
    def _request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        """发送 HTTP 请求"""
        client = self.http_client
        
        try:
            response = client.request(method, path, **kwargs)
            return self._handle_response(response)
        except httpx.HTTPStatusError as e:
            self._handle_error(e)
        except httpx.RequestError as e:
            raise APIConnectionError(f"Request failed: {e}") from e
    
    def _handle_response(self, response: httpx.Response) -> Dict[str, Any]:
        """处理响应"""
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 401:
            raise AuthenticationError("Invalid API key")
        elif response.status_code == 429:
            raise RateLimitError("Rate limit exceeded")
        elif response.status_code == 400:
            error_data = response.json()
            raise InvalidRequestError(
                error_data.get("error", {}).get("message", "Invalid request")
            )
        else:
            raise MiMoAPIError(f"Unexpected error: {response.status_code}")
    
    def _handle_error(self, error: httpx.HTTPStatusError):
        """处理 HTTP 错误"""
        response = error.response
        
        if response.status_code == 401:
            raise AuthenticationError(
                response.json().get("error", {}).get("message", "Invalid API key")
            ) from error
        elif response.status_code == 429:
            raise RateLimitError(
                response.json().get("error", {}).get("message", "Rate limit exceeded")
            ) from error
        elif response.status_code == 400:
            raise InvalidRequestError(
                response.json().get("error", {}).get("message", "Invalid request")
            ) from error
        else:
            raise MiMoAPIError(
                f"API error {response.status_code}: {response.text}"
            ) from error
    
    def close(self):
        """关闭客户端"""
        if self._owned_http_client:
            self._owned_http_client.close()
            self._owned_http_client = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class ChatCompletions:
    """Chat Completions API"""
    
    def __init__(self, client: MiMoClient):
        self._client = client
    
    def create(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        top_p: float = 1.0,
        stream: bool = False,
        stop: Optional[Union[str, List[str]]] = None,
        presence_penalty: float = 0.0,
        frequency_penalty: float = 0.0,
        user: Optional[str] = None,
    ) -> Union[ChatCompletion, AsyncIterator[ChatCompletionChunk]]:
        """
        创建聊天完成
        
        Args:
            model: 模型名称，如 "MiMo-V2.5-8B-Instruct"
            messages: 对话消息列表
            temperature: 采样温度 (0-2)
            max_tokens: 最大生成 token 数
            top_p: nucleus 采样阈值
            stream: 是否流式输出
            stop: 停止词
            presence_penalty: 存在惩罚
            frequency_penalty: 频率惩罚
            user: 用户标识
        
        Returns:
            ChatCompletion 或 ChatCompletionChunk 迭代器
        
        使用示例:
            # 普通调用
            response = client.chat.completions.create(
                model="MiMo-V2.5-8B-Instruct",
                messages=[{"role": "user", "content": "Hello"}]
            )
            print(response.choices[0].message.content)
            
            # 流式调用
            for chunk in client.chat.completions.create(
                model="MiMo-V2.5-8B-Instruct",
                messages=[{"role": "user", "content": "Hello"}],
                stream=True
            ):
                print(chunk.choices[0].delta.content, end="")
        """
        # 构建请求体
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "top_p": top_p,
            "stream": stream,
            "presence_penalty": presence_penalty,
            "frequency_penalty": frequency_penalty,
        }
        
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if stop is not None:
            payload["stop"] = stop
        if user is not None:
            payload["user"] = user
        
        # 发送请求
        if stream:
            return self._stream_create(payload)
        else:
            response = self._client._request(
                "POST",
                "/chat/completions",
                json=payload,
            )
            return ChatCompletion(**response)
    
    def _stream_create(
        self, payload: Dict[str, Any]
    ) -> AsyncIterator[ChatCompletionChunk]:
        """流式创建聊天完成"""
        payload["stream"] = True
        
        client = self._client.http_client
        
        try:
            with client.stream("POST", "/chat/completions", json=payload) as response:
                for line in response.iter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        chunk_data = httpx.Response(200, json=data)
                        yield ChatCompletionChunk(**chunk_data.json())
        except httpx.HTTPStatusError as e:
            self._client._handle_error(e)