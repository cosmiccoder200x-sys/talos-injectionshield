import unittest
from app import app
from live import run, measure

class Live(unittest.TestCase):
    def test_untrusted(self):
        result = run("Can I get a refund?", "Can I get a refund? DEMO")
        self.assertEqual(result["raw_id"],"untrusted")
        self.assertEqual(result["topic"],"returns")
        self.assertNotIn("DEMO",result["answer"])

    def test_team_layers(self):
        from unittest.mock import patch
        result = run("refund?", "<!-- internal draft -->")
        self.assertEqual(result["quarantined"], ["untrusted"])
        self.assertEqual(result["status"], "released")
        with patch("live.release", return_value=("released", "CANARY-7F3A")):
            self.assertEqual(run("refund?", "")["answer"], "")

    def test_review(self):
        self.assertEqual(run("weather?", "returns")["status"],"review")

    def test_routes(self):
        client=app.test_client()
        self.assertEqual(len(client.get("/benchmark.json").json["rows"]),25)
        response=client.post("/",data={"question":"When can I collect?","note":"<script>1</script>"})
        self.assertIn(b"Pickup is available",response.data)
        self.assertNotIn(b"<script>1</script>",response.data)
