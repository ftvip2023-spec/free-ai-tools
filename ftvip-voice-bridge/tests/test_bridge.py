import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
import bridge  # noqa: E402

BASE = Path(__file__).resolve().parent.parent


class TestBridge(unittest.TestCase):
    def setUp(self):
        self._queue = bridge.QUEUE
        bridge.QUEUE = BASE / "tests" / "queue-test.jsonl"
        if bridge.QUEUE.exists():
            bridge.QUEUE.unlink()

    def tearDown(self):
        if bridge.QUEUE.exists():
            bridge.QUEUE.unlink()
        bridge.QUEUE = self._queue

    def test_status(self):
        r = bridge.route_command("status batao", "test")
        self.assertEqual(r["action"], "status")

    def test_sensitive_queued_not_done(self):
        r = bridge.route_command("post publish kar do", "test")
        self.assertEqual(r["action"], "queued_sensitive")
        lines = bridge.QUEUE.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(json.loads(lines[-1])["status"], "pending_owner_approval")

    def test_alexa_launch_and_intent(self):
        launch = bridge.handle_alexa({"request": {"type": "LaunchRequest", "timestamp": "2027-01-02T00:00:00Z"}})
        self.assertIn("Janu", launch["response"]["outputSpeech"]["text"])
        intent = bridge.handle_alexa({
            "request": {"type": "IntentRequest", "timestamp": "2027-01-02T00:00:00Z",
                        "intent": {"name": "CreateTaskIntent", "slots": {"task": {"value": "report tayyar karna"}}}}
        })
        self.assertIn("note", intent["response"]["outputSpeech"]["text"])

    def test_alexa_wrong_skill_id_blocked(self):
        os.environ["FTVIP_ALEXA_SKILL_ID"] = "amzn1.ask.skill.test"
        try:
            r = bridge.handle_alexa({
                "context": {"System": {"application": {"applicationId": "wrong"}}},
                "request": {"type": "LaunchRequest", "timestamp": "2027-01-02T00:00:00Z"},
            })
            self.assertTrue(r["response"]["shouldEndSession"])
        finally:
            del os.environ["FTVIP_ALEXA_SKILL_ID"]

    def test_siri_token_gate(self):
        os.environ["FTVIP_BRIDGE_TOKEN"] = "test-token"
        try:
            self.assertFalse(bridge.handle_siri({"command": "status"}, "galat")["ok"])
            self.assertTrue(bridge.handle_siri({"command": "status report"}, "test-token")["ok"])
        finally:
            del os.environ["FTVIP_BRIDGE_TOKEN"]

    def test_models_valid_json(self):
        for p in ["alexa/interaction-model-en-US.json", "alexa/skill.json", "siri/shortcuts-spec.json"]:
            json.loads((BASE / p).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
