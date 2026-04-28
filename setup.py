from setuptools import setup, find_packages

setup(
    name="mimo-api-sdk",
    version="0.1.0",
    description="Xiaomi MiMo 大模型 Python SDK",
    author="MiMo Developer",
    author_email="developer@example.com",
    url="https://github.com/nananyunxi/mimo-api-sdk",
    packages=find_packages(),
    install_requires=[
        "httpx>=0.25.0",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
        "loguru>=0.7.0",
    ],
    python_requires=">=3.11",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.11",
    ],
    entry_points={
        "console_scripts": [
            "mimo-chat=mimo.cli:chat",
        ],
    },
)