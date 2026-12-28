# [INPUT]: 模拟的 Chat 与 Responses 回复
# [OUTPUT]: 两条路由的请求与输出断言
# [POS]: 独立验证无依赖客户端
# [PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
import io
import json
import unittest
from unittest.mock import patch

import beatapi_gpt_6_3_astra as sdk


class PackageTests(unittest.TestCase):
    @patch("beatapi_gpt_6_3_astra.urlopen")
    def test_chat(self, send):
        send.return_value = io.BytesIO(b'{"choices":[{"message":{"content":"Rim"}}]}')
        self.assertEqual(sdk.chat("Light?", api_key="fixture"), "Rim")
        req = send.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.beatapi.io/v1/chat/completions")
        self.assertEqual(req.get_header("Authorization"), "Bearer fixture")
        self.assertEqual(json.loads(req.data), {
            "model": "gpt-6.3-astra", "messages": [{"role": "user", "content": "Light?"}]
        })

    @patch("beatapi_gpt_6_3_astra.urlopen")
    def test_responses(self, send):
        send.return_value = io.BytesIO(b'{"output":[]}')
        self.assertEqual(sdk.respond("FPS?", api_key="fixture"), {"output": []})
        req = send.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.beatapi.io/v1/responses")
        self.assertEqual(json.loads(req.data), {
            "model": "gpt-6.3-astra", "input": [{"role": "user", "content": "FPS?"}], "store": False
        })
