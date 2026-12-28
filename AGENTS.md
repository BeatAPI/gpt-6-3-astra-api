# gpt-6-3-astra-api - BeatAPI 调用示例与 Python 发行包

Python 3.10+ + setuptools + unittest

beatapi_gpt_6_3_astra.py 提供标准库客户端和 CLI。
python/ 保留依赖 OpenAI SDK 的示例。
tests/ 使用模拟响应验证客户端。
pyproject.toml 定义发行元数据和命令入口。
PYPI_README.md 只用于 PyPI 长描述。
使用 uv build 构建，不提交 dist/。
