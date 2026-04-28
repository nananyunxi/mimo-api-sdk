"""
基本对话示例
"""

import os
from mimo import MiMoClient

# 设置 API 密钥
api_key = os.environ.get("MIMO_API_KEY", "your-api-key")

# 初始化客户端
client = MiMoClient(api_key=api_key, debug=True)

# 简单对话
print("=== 简单对话 ===")
response = client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=[
        {"role": "user", "content": "用 Python 写一个快速排序算法"}
    ],
    temperature=0.7,
    max_tokens=2000
)

print(response.choices[0].message.content)
print(f"\n使用统计: {response.usage}")


# 多轮对话
print("\n=== 多轮对话 ===")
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

print(f"助手: {response.choices[0].message.content}")

# 添加助手回复到对话
messages.append({"role": "assistant", "content": response.choices[0].message.content})

# 继续提问
messages.append({"role": "user", "content": "能不能给个学习路线?"})

response = client.chat.completions.create(
    model="MiMo-V2.5-8B-Instruct",
    messages=messages,
    temperature=0.7,
    max_tokens=1000
)

print(f"助手: {response.choices[0].message.content}")

client.close()