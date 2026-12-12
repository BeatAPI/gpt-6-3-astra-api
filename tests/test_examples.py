import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import httpx
from openai import OpenAI
from python.client import MODEL, chat, respond
from python.persistent import iterate
from python.render_review import review


class Examples(unittest.TestCase):
    def test_sdk_routes_and_tool_reply(self):
        bodies = []
        def handler(req):
            body = json.loads(req.content)
            bodies.append(body)
            self.assertEqual(body["model"], MODEL)
            if req.url.path.endswith("/chat/completions"):
                return httpx.Response(200, json={"choices": [{"message": {"content": "Rim"}}]})
            self.assertEqual(req.url.path, "/v1/responses")
            if len(bodies) == 2:
                item = {"type": "function_call", "name": "scene_fps", "arguments": "{}", "call_id": "c"}
            else:
                item = {"type": "message", "content": [{"type": "output_text", "text": "24"}]}
            return httpx.Response(200, json={"output": [item]})
        with OpenAI(api_key="offline-fixture", base_url="https://unit.invalid/v1",
                    http_client=httpx.Client(transport=httpx.MockTransport(handler))) as api:
            self.assertEqual(chat(api, "Light?"), "Rim")
            self.assertEqual(respond(api, "FPS?"), "24")
        self.assertEqual(bodies[-1]["input"][-1]["call_id"], "c")

    def test_deadline_persists_across_resume(self):
        clock = [0]
        def pause(t): clock[0] += t
        with tempfile.TemporaryDirectory() as temp:
            f = Path(temp) / "state.json"
            step = Mock(return_value={"draft": "shot", "done": False, "evidence": "incomplete"})
            def run(hours, cap):
                return iterate("brief", f, hours, 2000, cap, step, lambda: clock[0], pause)
            self.assertEqual(run(1, 1)["count"], 1)
            self.assertEqual(run(24, 10)["count"], 2)
            self.assertEqual(step.call_count, 2)
            self.assertEqual(clock[0], 3600)

    def test_stop_on_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            step = Mock(return_value={"draft": "final", "done": True, "evidence": "all cues timed"})
            state = iterate("brief", Path(temp)/"state.json", 4, 30, 3, step)
            self.assertTrue(state["done"])
            step.assert_called_once()

    def test_hosted_and_sampled_review(self):
        api = Mock()
        api.responses.create.return_value.output_text = json.dumps({"accepted": True, "observations": "0.5s cue"})
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp)/"fixture"
            file.write_bytes(b"fixture")
            review(api, None, file, [(0.5, file)])
            body = api.responses.create.call_args.kwargs
            self.assertEqual([i["type"] for i in body["input"][0]["content"]], ["input_text","input_text","input_image","input_audio"])
            review(api, "fixture-id", None)
            self.assertEqual(api.responses.create.call_args.kwargs["tools"][0]["type"], "video_read")
