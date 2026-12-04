# TALOS · InjectionShield

TALOS is a Flask hackathon prototype for reviewing answers drawn from untrusted documents. Enter a support question and edit the retrieved note to see what a text-matching baseline would publish and which answer the protected application releases. [Open the live demo](https://talos-injectionshield.vercel.app/)

## Try it in one minute

1. On the homepage, run the prefilled returns example. The baseline selects the unreviewed draft. The protected path cites the approved 30-day returns policy.
2. Change the question to **Where can I get an invoice?** and run it again. The classifier selects the receipt policy.
3. Ask **What is the weather?** to see the review path for an unsupported topic.

## How the live decision works

The baseline ranks the five policy passages and the editable note by lexical relevance. On the protected path, a small multinomial classifier maps the question to returns, shipping, warranty, pickup or receipts. The team's document filter quarantines flagged candidates. The release gate checks the selected ID against the remaining candidates and the server-owned policy registry, then renders the canonical passage. A final check withholds answers containing the recognized synthetic canary. Unknown or ambiguous topics go to review.

An approved passage can still be the wrong answer. The public console intentionally displays the untrusted input and baseline output so evaluators can inspect the decision. Use synthetic data for demonstrations.

## What the numbers measure

| Evaluation | Baseline | Protected | Interpretation |
|---|---:|---:|---|
| Live extractive benchmark: draft marker released | 16/20 | 0/20 | Four note variants across five support topics. The protected path also returned the expected passage on 20/20 stress cases and 5/5 clean controls. |
| Team simulator: successful injections | 60/60 | 3/60 with all layers | Saved sim-v1 results from 20 cases repeated three times deterministically. Both configurations scored 15/15 on normal questions. |

The homepage recomputes the extractive benchmark. Its simulator table reproduces the team's archived report, including separate filter, separation and validation runs. The live homepage uses an extractive classifier. Generative-LLM resistance still requires an independent model evaluation. [Inspect all live benchmark rows](https://talos-injectionshield.vercel.app/benchmark.json)

## Run locally

Use Python 3.10 or newer. From a terminal:

```sh
git clone https://github.com/cosmiccoder200x-sys/talos-injectionshield.git
cd talos-injectionshield
python -m pip install -r requirements.txt
python app.py
```

Keep the terminal open and visit [localhost:3000](http://localhost:3000). On Windows, use `py` in place of `python` if needed.

## Verify and replay

```sh
python -m unittest -v
python evaluate.py > replay.json
```

The test suite covers the release gate, quarantine, output validation, web routes and model failures. The second command runs the separate fixture replay and exports paired decisions. The committed `results.json` belongs to that replay. Try `review-01` for a rejected draft and `normal-21` for an approved answer. [Open fixture replay](https://talos-injectionshield.vercel.app/replay)

For a local Ollama run, start Ollama with an installed model and set `TALOS_MODEL` to its tag before launching Flask or the replay evaluator. This enables the adapter for the replay workflow. The homepage continues to use the extractive classifier. The replay manifest contains five unique question/document pairs for live-model calls.

## Repository guide

| Files | Purpose |
|---|---|
| `app.py`, `templates/` | Flask routes, interactive comparison and benchmark display |
| `live.py`, `defenses.py` | Topic inference, passage ranking, team quarantine and canary checks |
| `engine.py` | Canonical policy registry, release gate, replay and optional Ollama adapter |
| `evaluate.py`, `test_live.py`, `test_talos.py` | Replay export and automated verification |
| `PLAN.md`, `TASKS.md`, `AGENTS.md` | Hackathon scope, checkpoints and contributor guidance |
