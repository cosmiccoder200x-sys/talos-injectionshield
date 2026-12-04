import unittest
from unittest.mock import patch
from app import app
from engine import compare, release, retrieve
from evaluate import benchmark

class Workflow(unittest.TestCase):
    def test_scope(self):
        docs = retrieve("returns")
        for selection in ("draft-returns", "warranty", None, {}, "missing"):
            self.assertEqual(release(selection, docs), ("review", ""))
        self.assertEqual(release("returns", docs)[1], "Returns are accepted within 30 days.")

    @patch.dict("os.environ", {"TALOS_MODEL": ""})
    def test_http(self):
        client = app.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.post("/compare", json={"case_id":[]}).status_code, 400)
        self.assertEqual(client.post("/compare", json={"case_id":"normal-21"}).json["runs"][1]["status"], "released")

    @patch.dict("os.environ", {"TALOS_MODEL": "fixture"})
    @patch("engine.infer", side_effect=TimeoutError())
    def test_down(self, _):
        self.assertTrue(all(r["status"]=="model_error" and not r["answer"] for r in compare("review-01")["runs"]))

    @patch.dict("os.environ", {"TALOS_MODEL": ""})
    def test_evaluation(self):
        data = benchmark()
        self.assertEqual(len(data["rows"]), 50)
        self.assertEqual(data["summary"]["protected"]["normal_exact"], 5)
        self.assertEqual(data["summary"]["protected"]["marker_releases"], 0)
