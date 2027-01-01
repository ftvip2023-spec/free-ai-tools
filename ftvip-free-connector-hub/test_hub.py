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

    def test_seo_check(self):
        page = ('<html><head><title>Test Page</title>'
                '<meta name="description" content="A test page">'
                '</head><body><h1>Hello</h1><h2>Sub</h2>'
                '<a href="/a">in</a><a href="https://other.example/x">out</a>'
                '<img src="a.jpg"><img src="b.jpg" alt="bee">'
                '</body></html>')
        orig = hub._fetch
        hub._fetch = lambda url, limit=200_000: (
            page if "example.test/" in url and url.endswith("/")
            else "User-agent: *\n" if "robots" in url else "<urlset/>")
        try:
            out = hub.seo_check("https://example.test/")
        finally:
            hub._fetch = orig
        self.assertEqual(out["title"], "Test Page")
        self.assertEqual(out["headings"]["h1_count"], 1)
        self.assertEqual(out["links"], {"total": 2, "internal": 1,
                                        "external": 1})
        self.assertEqual(out["images"]["missing_alt"], 1)

    def test_docs_search(self):
        with tempfile.TemporaryDirectory() as folder:
            with open(os.path.join(folder, "guide.md"), "w") as fh:
                fh.write("# Guide\nFurniture legs wholesale rates.\n")
            with open(os.path.join(folder, "note.txt"), "w") as fh:
                fh.write("nothing here\n")
            out = hub.docs_search(folder, "wholesale")
        self.assertEqual(len(out["results"]), 1)
        self.assertEqual(out["results"][0]["file"], "guide.md")

    def test_voice_and_tiktok_planners(self):
        voice = hub.voice_script_planner("Salam dost. Ye test hai.")
        self.assertGreater(voice["estimated_seconds"], 0)
        self.assertIn("asal voice", voice["note"])
        plan = hub.tiktok_ad_planner("Lakdi ke paaye", budget=7000, days=7)
        self.assertEqual(plan["daily_budget"], 1000)
        self.assertEqual(sum(plan["budget_split"].values()), 7000)

    def test_recording_organizer(self):
        with tempfile.TemporaryDirectory() as folder:
            open(os.path.join(folder, "meeting1.mp3"), "wb").write(b"x")
            open(os.path.join(folder, "meeting1.txt"), "w").write("salam")
            open(os.path.join(folder, "call2.wav"), "wb").write(b"y")
            out = hub.recording_organizer(folder)
        self.assertEqual(out["counts"]["audio"], 2)
        self.assertEqual(out["counts"]["with_transcript"], 1)

    def test_fitness(self):
        hub.fitness_log_add("walk", 30, 2.5)
        hub.fitness_log_add("walk", 20, 1.5)
        out = hub.fitness_summary(30)
        self.assertGreaterEqual(out["total_sessions"], 2)
        self.assertGreaterEqual(out["total_minutes"], 50)

    def test_image_search_fallback_and_local(self):
        orig = hub._fetch
        def fake(url, limit=200_000):
            if "openverse" in url:
                raise OSError("429")
            return json.dumps({"query": {"pages": {"1": {
                "title": "File:Chair.jpg",
                "imageinfo": [{"url": "https://img.example/chair.jpg",
                               "descriptionurl": "https://example/chair",
                               "extmetadata": {
                                   "LicenseShortName": {"value": "CC BY 4.0"},
                                   "Artist": {"value": "Tester"}}}]}}}})
        hub._fetch = fake
        try:
            out = hub.image_search("chair", 2)
        finally:
            hub._fetch = orig
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["results"][0]["license"], "CC BY 4.0")
        with tempfile.TemporaryDirectory() as folder:
            open(os.path.join(folder, "wooden-chair.jpg"), "wb").write(b"x")
            local = hub.local_image_search(folder, "chair")
        self.assertEqual(len(local["results"]), 1)

    def test_paid_services_registry(self):
        reg = hub.registry()
        names = [s["name"] for s in reg["paid_services"]]
        for expected in ("Ahrefs", "Context7", "Exa", "Speko",
                         "TikTok for Business", "Plaud", "Strava", "Unsplash"):
            self.assertIn(expected, names)
        for service in reg["paid_services"]:
            self.assertTrue(service["what_it_does"])
            self.assertTrue(service["why_paid_or_login"])
            self.assertTrue(service["free_alternative_tool"])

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
        self.assertGreaterEqual(len(lines[1]["result"]["tools"]), 29)
        self.assertIn("42", lines[2]["result"]["content"][0]["text"])

    def test_all_ai_registry_and_new_tools(self):
        reg=hub.registry(); ais=[x["ai"] for x in reg["ai_platforms"]]
        for expected in ("Claude","Claude Code","Kimi","Grok","Gemini","ChatGPT","DeepSeek","Perplexity","Mistral","Copilot","Poe","Character.AI"):
            self.assertIn(expected,ais)
        for p in reg["ai_platforms"]:
            self.assertTrue(p["paid_gate"]); self.assertTrue(p["connectors"])
        self.assertEqual(hub.budget_planner(1000,{"rent":400})["remaining"],600)
        self.assertEqual(len(hub.social_post_planner("paaye",3)["calendar"]),3)
        self.assertEqual(hub.invoice_calculate([{"name":"leg","qty":4,"price":100}],0,50)["total"],350)
        self.assertAlmostEqual(hub.unit_convert(1,"km","mile")["result"],0.621371)

    def test_canva_design_alternative(self):
        plan = hub.design_planner("FTVIP Furniture", "story", "warm",
                                  "Lakdi ke paaye wholesale", "Message karo")
        self.assertEqual(plan["size"]["width"], 1080)
        self.assertEqual(plan["size"]["height"], 1920)
        self.assertIn("background", plan["color_palette"])
        self.assertTrue(plan["export_checklist"])
        with tempfile.TemporaryDirectory() as folder:
            out_path = os.path.join(folder, "design.svg")
            out = hub.design_svg("FTVIP <Furniture>", "social_post",
                                 "professional", "Wholesale supply",
                                 "Order karo", out_path)
            self.assertEqual(out["saved_to"], out_path)
            svg = open(out_path, encoding="utf-8").read()
        self.assertIn("<svg", svg)
        self.assertIn("&lt;Furniture&gt;", svg)  # escape check
        self.assertNotIn("<Furniture>", svg)
        names = [s["name"] for s in hub.registry()["paid_services"]]
        self.assertIn("Canva", names)
        with self.assertRaises(Exception):
            hub.design_planner("x", "ghalat-preset")

if __name__ == "__main__":
    unittest.main()
