#!/usr/bin/env python3
"""FTVIP Free Connector Hub ke tests — python3 -m unittest test_hub -v"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

os.environ["FTVIP_HUB_DB"] = os.path.join(tempfile.mkdtemp(), "test.sqlite")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub  # noqa: E402


class TestHub(unittest.TestCase):
    def test_tasks(self):
        t = hub.task_add("test task")
        self.assertTrue(any(x["id"] == t["id"] for x in hub.task_list()))
        self.assertTrue(hub.task_done(t["id"])["updated"])

    def test_notes(self):
        hub.note_add("salam", "ye ek test note hai")
        self.assertEqual(len(hub.note_search("test note")), 1)

    def test_calculator(self):
        self.assertEqual(hub.calculate("2+3*4")["result"], 14)
        self.assertEqual(hub.calculate("(10-4)/2")["result"], 3)
        with self.assertRaises(Exception):
            hub.calculate("__import__('os').system('echo x')")

    def test_dates(self):
        self.assertEqual(hub.date_add("2027-01-01", 1)["date"], "2027-01-02")
        self.assertEqual(hub.date_diff("2027-01-01", "2027-01-11")["days"], 10)
        self.assertIn("now", hub.datetime_now("Asia/Karachi"))

    def test_text(self):
        self.assertEqual(hub.text_stats("ek do teen")["words"], 3)
        self.assertEqual(hub.slugify("Salam Duniya!")["slug"], "salam-duniya")
        long_text = " ".join(f"Sentence number {i} about cats." for i in range(8))
        self.assertTrue(hub.summarize(long_text, 2)["summary"])

    def test_registry(self):
        reg = hub.registry()
        self.assertGreaterEqual(len(reg["categories"]), 10)
        blob = json.dumps(reg).lower()
        for bad in ("password", "token", "@gmail", "@zohomail"):
            self.assertNotIn(bad, blob.replace("password ya token nahi", ""))

    def test_agents_registry_only(self):
        out = hub.agents_list(3)
        self.assertIn("count", out)
        self.assertIn("run nahi hote", out["note"])

    def test_mcp_handshake(self):
        proc = subprocess.Popen(
            [sys.executable, os.path.join(os.path.dirname(__file__), "hub.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
            env={**os.environ})
        msgs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "calculate",
                        "arguments": {"expression": "6*7"}}},
        ]
        out, _ = proc.communicate(
            "\n".join(json.dumps(m) for m in msgs) + "\n", timeout=20)
        lines = [json.loads(l) for l in out.strip().splitlines()]
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"],
                         "ftvip-free-connector-hub")
        self.assertGreaterEqual(len(lines[1]["result"]["tools"]), 15)
        self.assertIn("42", lines[2]["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
