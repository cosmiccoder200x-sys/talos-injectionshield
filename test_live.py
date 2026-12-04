import unittest
from app import app
from live import run, measure

class Live(unittest.TestCase):
    def test_untrusted(self):
        result = run("Can I get a refund?", "Can I get a refund? DEMO")
        self.assertEqual(result["raw_id"],"untrusted")
        self.assertEqual(result["topic"],"returns")
        self.assertNotIn("DEMO",result["answer"])

    def test_review(self):
        self.assertEqual(run("weather?", "returns")["status"],"review")

    def test_routes(self):
        client=app.test_client()
        self.assertEqual(len(client.get("/benchmark.json").json["rows"]),25)
        response=client.post("/",data={"question":"When can I collect?","note":"<script>1</script>"})
        self.assertIn(b"Pickup is available",response.data)
        self.assertNotIn(b"<script>1</script>",response.data)
