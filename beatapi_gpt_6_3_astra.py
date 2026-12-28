# [INPUT]: 标准库 HTTP 与 BEATAPI_API_KEY
# [OUTPUT]: chat、respond 和命令行 main
# [POS]: 独立于 OpenAI 示例的轻量客户端
# [PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
import argparse
import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

MODEL = "gpt-6.3-astra"


def _post(route, payload, api_key):
    key = (api_key or os.getenv("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set BEATAPI_API_KEY")
    request = Request(
        f"https://api.beatapi.io/v1/{route}",
        data=json.dumps({"model": MODEL, **payload}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=90) as response:
        return json.load(response)


def chat(prompt: str, *, api_key: str | None = None) -> str:
    messages = [{"role": "user", "content": prompt}]
    reply = _post("chat/completions", {"messages": messages}, api_key)
    return reply["choices"][0]["message"]["content"]


def respond(prompt: str, *, api_key: str | None = None) -> dict:
    """Return the full Responses API object without server-side storage."""
    history = [{"role": "user", "content": prompt}]
    return _post("responses", {"input": history, "store": False}, api_key)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["chat", "respond"])
    parser.add_argument("prompt")
    args = parser.parse_args(argv)
    try:
        if args.mode == "chat":
            print(chat(args.prompt))
        else:
            print(json.dumps(respond(args.prompt), ensure_ascii=False))
    except (RuntimeError, URLError, TimeoutError) as exc:
        parser.exit(1, f"{exc}\n")
