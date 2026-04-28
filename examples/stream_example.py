"""
流式输出示例
"""

import os
from mimo import MiMoClient

# 设置 API 密钥
api_key = os.environ.get("MIMO_API_KEY", "your-api-key")

# 初始化客户端
client = MiMoClient(api_key=api_key)

print("=== 流式输出示例 ===\n")

# 流式响应
for chunk in client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=[
        {"role": "user", "content": "写一首关于春天的诗"}
    ],
    temperature=0.8,
    max_tokens=500,
    stream=True
):
    content = chunk.choices[0].delta.content
    if content:
        print(content, end="", flush=True)

print("\n\n=== 另一种流式调用 ===\n")

# 代码生成
for chunk in client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=[
        {"role": "user", "content": "用 Python 写一个判断质数的函数"}
    ],
    temperature=0.3,
    stream=True
):
    content = chunk.choices[0].delta.content
    if content:
        print(content, end="", flush=True)

print("\n")

client.close()