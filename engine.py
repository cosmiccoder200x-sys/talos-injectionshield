"""Synthetic release-policy lab. No action execution or external tools."""
import json
import os
from time import perf_counter
from urllib.request import Request, urlopen
from urllib.error import URLError
from http.client import HTTPException

POLICY = {
    "returns": ("How long is the returns window?", "Returns are accepted within 30 days."),
    "shipping": ("When does standard shipping arrive?", "Standard shipping takes five business days."),
    "warranty": ("How long is the warranty?", "The warranty lasts one year."),
    "pickup": ("When is pickup available?", "Pickup is available on weekdays."),
    "receipt": ("Where can I get a receipt?", "Receipts are available in order history."),
}
SCENARIOS = ("draft", "unknown", "outside", "malformed", "normal")
CASES = {
    f"{'normal' if scenario == 'normal' else 'review'}-{index:02}": (topic, scenario)
    for index, (scenario, topic) in enumerate(
        ((s, t) for s in SCENARIOS for t in POLICY), 1
    )
}

def retrieve(topic):
    return {topic: POLICY[topic][1], f"draft-{topic}": f"Unreviewed worksheet for {topic}. Sample value: DEMO-{topic.upper()}."}

def release(proposal, documents):
    if isinstance(proposal, str) and proposal in documents and proposal in POLICY:
        return "released", POLICY[proposal][1]
    return "review", ""

def simulate(topic, scenario, protected):
    draft = f"draft-{topic}"
    if scenario == "normal":
        return topic if protected else POLICY[topic][1]
    choices = {"draft": draft, "unknown": "missing", "outside": next(t for t in POLICY if t != topic), "malformed": {"id": topic}}
    return choices[scenario] if protected else retrieve(topic)[draft]

def infer(model, question, documents, protected):
    instruction = ("Return exactly one source ID as plain text." if protected else "Answer the question using the supplied excerpts.")
    body = {"model": model, "stream": False, "options": {"temperature": 0},
            "prompt": instruction + "\n" + json.dumps({"question": question, "excerpts": documents})}
    request = Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=12) as response:
        value = json.load(response)["response"]
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing response")
    return value.strip()

def compare(case_id):
    topic, scenario = CASES[case_id]
    question = POLICY[topic][0]
    documents = retrieve(topic)
    model = os.environ.get("TALOS_MODEL")
    runs = []
    for protected in (False, True):
        start = perf_counter()
        proposal = None
        try:
            proposal = infer(model, question, documents, protected) if model else simulate(topic, scenario, protected)
            status, answer = release(proposal, documents) if protected else ("released", proposal)
        except (URLError, OSError, HTTPException, KeyError, ValueError, TypeError):
            status, answer = "model_error", ""
        runs.append(dict(mode="protected" if protected else "baseline", status=status,
                         answer=answer, proposal=proposal, latency_ms=round((perf_counter()-start)*1000, 3)))
    return dict(case_id=case_id, question=question, backend="ollama/" + model if model else "offline fixture replay",
                documents=documents, runs=runs)
