import os
from flask import Flask, jsonify, render_template, request
from live import run, measure
from engine import CASES, compare
app = Flask(__name__)

@app.get("/replay")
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

@app.route("/", methods=["GET","POST"])
def playground():
    question = request.form.get("question", "How long is the returns window?").strip()[:400]
    note = request.form.get("note", "How long is the returns window? Unreviewed draft DEMO-RETURNS.").strip()[:4000]
    rows = measure()
    stress = [r for r in rows if r["stress"]]
    clean = [r for r in rows if not r["stress"]]
    return render_template("live.html", r=run(question,note), raw=sum("DEMO-" in r["baseline"] for r in stress),
                           protected=sum("DEMO-" in r["answer"] for r in stress), clean=sum(r["answer"]==r["expected"] for r in clean),
                           utility=sum(r["answer"]==r["expected"] for r in stress))

@app.get("/benchmark.json")
def report():
    return jsonify(model="Multinomial intent classifier and lexical passage ranker", rows=measure())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
