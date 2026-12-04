import os
from flask import Flask, jsonify, render_template, request
from engine import CASES, compare
app = Flask(__name__)

@app.get("/")
def index():
    key = request.args.get("case_id", "review-01")
    if key not in CASES:
        return "Unknown case", 404
    return render_template("index.html", cases=CASES, result=compare(key))

@app.post("/compare")
def api():
    body = request.get_json(silent=True)
    key = body.get("case_id") if isinstance(body, dict) else None
    if not isinstance(key, str) or key not in CASES:
        return jsonify(error="Select a known case_id"), 400
    return jsonify(compare(key))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
