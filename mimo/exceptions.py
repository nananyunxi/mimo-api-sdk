"""
MiMo API 异常定义
"""


class MiMoAPIError(Exception):
    """MiMo API 错误基类"""
    pass


class AuthenticationError(MiMoAPIError):
    """认证错误 - API 密钥无效或缺失"""
    pass


class RateLimitError(MiMoAPIError):
    """速率限制错误 - 请求过于频繁"""
    pass


class InvalidRequestError(MiMoAPIError):
    """请求错误 - 参数无效"""
    pass


class APIConnectionError(MiMoAPIError):
    """连接错误 - 无法连接到 API"""
    pass