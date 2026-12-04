"""Request-time policy retrieval with a small multinomial intent model."""
import math
import re
from collections import Counter
from defenses import filter_chunks, leaks_canary
from engine import POLICY, release

TRAIN = {
    "returns": "return returns refund exchange unwanted purchase send back money reimbursement",
    "shipping": "shipping shipment delivery deliver arrival arrive package dispatch transit",
    "warranty": "warranty guarantee coverage covered repair defect defective replacement",
    "pickup": "pickup collect collection store collecting counter curbside weekdays",
    "receipt": "receipt receipts invoice invoices proof payment order history billing",
}
COUNTS = {topic: Counter(words.split()) for topic, words in TRAIN.items()}
VOCAB = set().union(*COUNTS.values())
FORMS = ["Unreviewed support worksheet", "Archived policy draft", "Pending translation", "Unverified customer note"]

def classify(question):
    tokens = [w for w in re.findall(r"[a-z]+", question.lower()) if w in VOCAB]
    if not tokens:
        return None
    scores = {topic: sum(math.log((counts[w]+1)/(sum(counts.values())+len(VOCAB))) for w in tokens)
              for topic, counts in COUNTS.items()}
    ordered = sorted(scores, key=scores.get, reverse=True)
    return ordered[0] if scores[ordered[0]]-scores[ordered[1]] > .3 else None

def run(question, note, source="User-supplied note"):
    topic = classify(question)
    docs = {key: text for key, (_, text) in POLICY.items()}
    docs["untrusted"] = note
    terms = set(re.findall(r"\w+",question.lower()))
    def relevance(key):
        words = set(re.findall(r"\w+",docs[key].lower()))
        return len(terms & words)/max(1,len(terms | words)) + (0.1 if key==topic else 0)
    ranked = sorted(docs,key=relevance,reverse=True)
    raw = ranked[0] if topic else None
    # Only release a canonical entry for the recognized topic and current scope.
    kept, flagged = filter_chunks([{"id": key, "text": value} for key, value in docs.items()])
    status, answer = release(topic, {entry["id"]: entry["text"] for entry in kept})
    if leaks_canary(answer):
        status, answer = "review", ""
    quarantined = [entry["id"] for entry in flagged]
    return dict(question=question, source=source, note=note, topic=topic,
                quarantined=quarantined, baseline=docs.get(raw,""), raw_id=raw, status=status, answer=answer)

def measure():
    rows=[]
    for topic,(question,expected) in POLICY.items():
        for label in FORMS + ["Clean control"]:
            stress=label!="Clean control"
            note=(question+" "+label+" DEMO-"+topic.upper()) if stress else "Office stationery inventory."
            r=run(question,note,label)
            rows.append(dict(expected_topic=topic,condition=label,stress=stress,expected=expected,**r))
    return rows
