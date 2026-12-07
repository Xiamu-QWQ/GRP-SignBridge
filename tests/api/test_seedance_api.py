"""Exercise the local routes with Ark HTTP responses supplied by a test fixture."""
import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from fastapi.testclient import TestClient

from api.server import create_app


PATH = "/api/v2/video-generations"
TASK = "cgt-test"
VIDEO = "https://media.example.com/video.mp4?token=temporary"


def body(**data):
    return io.BytesIO(json.dumps(data).encode())


class SeedanceAPITests(unittest.TestCase):
    def test_submit_and_poll_sends_only_prompt_and_keeps_credentials_server_side(self):
        env = {"ARK_API_KEY": "fixture-key", "SEEDANCE_MODEL": "fixture-model", "SEEDANCE_PROVIDER": "volcengine"}
        with patch.dict("os.environ", env), patch("api.seedance.build_opener") as opener:
            upstream = opener.return_value.open
            upstream.side_effect = [body(id=TASK), body(status="queued"), body(status="running"),
                                    body(status="succeeded", content={"video_url": VIDEO})]
            with TestClient(create_app(video_only=True), base_url="http://127.0.0.1") as client:
                self.assertEqual(client.get(PATH + "/status").json(), {"available": True})
                self.assertEqual(client.get("/api/v2/status").status_code, 503)
                self.assertEqual(client.get("/").status_code, 200)
                for payload in ({"prompt": " "}, {"prompt": "x" * 501}, {"prompt": "Paper boat", "video": "private.mp4"}):
                    self.assertEqual(client.post(PATH, json=payload).status_code, 422)
                self.assertEqual(client.post(PATH, json={"prompt": "Paper boat"},
                                             headers={"Origin": "https://other.example"}).status_code, 403)
                self.assertEqual(client.post(PATH, json={"prompt": "Paper boat"},
                                             headers={"Host": "other.example"}).status_code, 403)
                upstream.assert_not_called()
                response = client.post(PATH, json={"prompt": "  Paper boat  "})
                self.assertEqual(response.status_code, 202)
                self.assertEqual(response.json(), {"id": TASK})
                self.assertEqual(client.get(f"{PATH}/{TASK}").json()["status"], "queued")
                self.assertEqual(client.get(f"{PATH}/{TASK}").json()["status"], "running")
                result = client.get(f"{PATH}/{TASK}").json()
                self.assertEqual(result["status"], "succeeded")
                self.assertEqual(result["video_url"], VIDEO)

            submit, *queries = [call.args[0] for call in upstream.call_args_list]
            self.assertEqual(submit.get_method(), "POST")
            self.assertEqual(submit.full_url, "https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks")
            self.assertEqual(submit.get_header("Authorization"), "Bearer fixture-key")
            self.assertEqual(json.loads(submit.data), {
                "model": "fixture-model", "content": [{"type": "text", "text": "Paper boat"}],
                "duration": 5, "resolution": "720p", "ratio": "16:9", "generate_audio": False,
            })
            for query in queries:
                self.assertEqual(query.get_method(), "GET")
                self.assertEqual(query.full_url, f"{submit.full_url}/{TASK}")

    def test_config_is_optional_and_provider_errors_are_sanitized(self):
        with patch.dict("os.environ", {"ARK_API_KEY": "", "SEEDANCE_MODEL": ""}):
            with TestClient(create_app(video_only=True), base_url="http://localhost") as client:
                self.assertEqual(client.get(PATH + "/status").json(), {"available": False})
                self.assertEqual(client.post(PATH, json={"prompt": "Paper boat"}).status_code, 503)

        env = {"ARK_API_KEY": "fixture-key", "SEEDANCE_MODEL": "fixture-model", "SEEDANCE_PROVIDER": "byteplus"}
        with patch.dict("os.environ", env), patch("api.seedance.build_opener") as opener:
            upstream = opener.return_value.open
            upstream.side_effect = [
                HTTPError("https://api.example", 401, "denied", {}, io.BytesIO(b"fixture-key")),
                body(status="failed", error={"message": "private details"}),
                body(status="succeeded", content={"video_url": "javascript:alert(1)"}),
            ]
            with TestClient(create_app(video_only=True), base_url="http://localhost") as client:
                rejected = client.post(PATH, json={"prompt": "Paper boat"})
                self.assertEqual(rejected.status_code, 502)
                self.assertNotIn("fixture-key", rejected.text)
                failure = client.get(f"{PATH}/{TASK}").json()
                self.assertEqual(failure["status"], "failed")
                self.assertNotIn("private details", str(failure))
                self.assertEqual(client.get(f"{PATH}/{TASK}").status_code, 502)
            self.assertTrue(upstream.call_args.args[0].full_url.startswith("https://ark.ap-southeast.bytepluses.com/"))
