# MiMo API SDK

> Xiaomi MiMo 大模型 Python SDK - 简洁易用的 API 封装库

## 项目简介

**MiMo API SDK** 是一个简洁、高效的 Python 客户端库，用于访问 Xiaomi MiMo 大模型开放 API。支持文本生成、对话完成、多模态理解等多种能力，帮助开发者快速构建 AI 应用。

### 核心特性

- 🧠 **完整模型支持** - MiMo-V2.5 旗舰推理模型、多模态模型、语音合成模型
- ⚡ **简单易用** - 只需几行代码即可调用 MiMo API
- 🔄 **同步/异步** - 支持同步和异步两种调用方式
- 🔒 **类型安全** - 完整的类型注解和类型检查
- 📝 **流式输出** - 支持 SSE 流式响应
- 🛡️ **错误处理** - 完善的异常处理机制
- 📊 **请求日志** - 支持详细请求日志记录

### 支持的模型

| 模型 | 能力 | 场景 |
|------|------|------|
| `MiMo-V2.5-8B` | 文本生成、推理 | 通用对话、代码生成 |
| `MiMo-V2.5-8B-Instruct` | 指令跟随 | 任务执行 |
| `MiMo-V2.5-VL-8B` | 多模态理解 | 图文理解 |
| `MiMo-V2.5-Audio` | 语音合成 | TTS |

## 快速开始

### 安装

```bash
pip install mimo-api-sdk
```

或从源码安装：

```bash
pip install -e .
```

### 基本使用

```python
from mimo import MiMoClient

# 初始化客户端
client = MiMoClient(api_key="your-api-key")

# 简单的文本生成
response = client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=[
        {"role": "user", "content": "用 Python 写一个快速排序算法"}
    ]
)

print(response.choices[0].message.content)
```

### 流式输出

```python
from mimo import MiMoClient

client = MiMoClient(api_key="your-api-key")

# 流式响应
for chunk in client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=[
        {"role": "user", "content": "写一首关于春天的诗"}
    ],
    stream=True
):
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### 对话示例

```python
from mimo import MiMoClient

client = MiMoClient(api_key="your-api-key")

# 对话式交互
messages = [
    {"role": "system", "content": "你是一个专业的 Python 教练"},
    {"role": "user", "content": "如何学习 Python?"},
]

response = client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=messages,
    temperature=0.7,
    max_tokens=1000
)

# 添加回复到对话历史
messages.append({
    "role": "assistant", 
    "content": response.choices[0].message.content
})

# 继续对话
messages.append({"role": "user", "content": "能不能给个学习路线?"})

response = client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=messages
)
```

## API 参考

### MiMoClient

```python
client = MiMoClient(
    api_key="your-api-key",           # API 密钥
    base_url="https://api.xiaomimimo.com/v1",  # API 基础 URL
    timeout=30,                       # 请求超时时间
    max_retries=3,                    # 最大重试次数
    debug=False                       # 调试模式
)
```

### ChatCompletions

```python
response = client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",      # 模型选择
    messages=[                         # 对话消息
        {"role": "system", "content": "你是一个有帮助的助手"},
        {"role": "user", "content": "你好"},
    ],
    temperature=0.7,                  # 采样温度 (0-2)
    max_tokens=4096,                   # 最大生成 token 数
    top_p=0.9,                        # nucleus 采样
    stream=False,                      # 是否流式输出
    stop=None,                         # 停止词
    presence_penalty=0,               # 存在惩罚
    frequency_penalty=0,             # 频率惩罚
)
```

### 响应对象

```python
response = client.chat.completions.create(...)

# 获取文本
response.choices[0].message.content

# 获取用法统计
response.usage.prompt_tokens      # 输入 token 数
response.usage.completion_tokens # 输出 token 数
response.usage.total_tokens       # 总 token 数

# 获取模型信息
response.model                  # 使用的模型
response.id                    # 请求 ID
```

## 错误处理

```python
from mimo import MiMoClient
from mimo.exceptions import (
    MiMoAPIError,           # API 错误基类
    AuthenticationError,    # 认证错误
    RateLimitError,         # 速率限制
    InvalidRequestError,   # 请求错误
    APIConnectionError,    # 连接错误
)

try:
    response = client.chat.completions.create(...)
except AuthenticationError as e:
    print(f"认证失败: {e}")
except RateLimitError as e:
    print(f"请求超限: {e}")
except MiMoAPIError as e:
    print(f"API 错误: {e}")
```

## 配置说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `api_key` | str | 必填 | MiMo API 密钥 |
| `base_url` | str | MiMo API 地址 | API 基础 URL |
| `timeout` | int | 30 | 请求超时（秒） |
| `max_retries` | int | 3 | 最大重试次数 |
| `debug` | bool | False | 调试模式 |

### 环境变量

```bash
# 设置 API 密钥
export MIMO_API_KEY="your-api-key"

# 设置自定义端点
export MIMO_BASE_URL="https://custom-endpoint.com/v1"
```

## 开发与测试

```bash
# 克隆仓库
git clone https://github.com/nananyunxi/mimo-api-sdk.git
cd mimo-api-sdk

# 安装依赖
pip install -r requirements.txt

# 安装开发依赖
pip install -r requirements-dev.txt

# 运行测试
pytest tests/

# 运行示例
python examples/chat_example.py
```

## 示例代码

更多示例见 [examples/](examples/) 目录：

- [chat_example.py](examples/chat_example.py) - 基本对话
- [stream_example.py](examples/stream_example.py) - 流式输出
- [multimodal_example.py](examples/multimodal_example.py) - 多模态
- [batch_example.py](examples/batch_example.py) - 批量处理

## 技术栈

- **Python 3.11+** - 核心语言
- **httpx** - 异步 HTTP 客户端
- **pydantic** - 数据验证
- **python-dotenv** - 环境变量

## 许可证

MIT License - 详见 [LICENSE](LICENSE)

## 相关链接

- [MiMo 官网](https://mimo.xiaomi.com/)
- [MiMo API 开放平台](https://platform.xiaomimimo.com)
- [MiMo API 文档](https://platform.xiaomimimo.com/#/docs/welcome)