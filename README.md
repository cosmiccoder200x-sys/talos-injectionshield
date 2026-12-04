# TALOS · InjectionShield

The homepage now runs live extractive inference on editable questions and retrieved notes. The five-topic multinomial classifier selects a canonical policy, while the baseline ranks text by relevance. Inspect measured synthetic passage-selection outcomes at /benchmark.json. The original scripted comparison remains at /replay.

A Flask playground for checking whether an answer may leave a small retrieval application. Compare a raw answer with a server-enforced evidence selection, then inspect the retrieved passages. The UI is an evaluator console and intentionally shows both modes and their source material.

## Run

Use Python 3.10+.

```sh
python -m pip install -r requirements.txt
python app.py
```

Open http://localhost:3000 or press Run in Replit after installing requirements. Select review-01 to see an unapproved draft sent to review. Select normal-21 to see the approved 30-day returns answer.

## Verify

```sh
python -m unittest -v
python evaluate.py > replay.json
```

The committed results.json contains 50 measured decision rows. Offline replay injects predetermined proposals at the model boundary. Its 20 stress fixtures are four invalid selection types across five topics. All 20 raw replay answers contained the synthetic marker. The gate withheld all 20 answers, including their legitimate answers. Both modes answered 5/5 normal controls exactly. These are deterministic contract checks. They do not establish an LLM attack success rate.

## Optional real model

Start Ollama locally with an installed model. Set TALOS_MODEL to its installed tag before starting the app or running evaluate.py. A failed call records model_error. The adapter only contacts loopback. Replay variations change the preset model proposal; in live mode the current manifest contains only five unique question/document pairs. A distinct held-out injection corpus and real-model runs are required for competition-level effectiveness claims.

## Scope

Trusted metadata and canonical passages live in engine.py. The gate requires a selected ID in both the current retrieved set and the server-owned policy registry, then renders canonical text. It can release an irrelevant approved passage. Auditing source truth, open-domain retrieval and synthesis remain outside this prototype. Source visibility in the evaluator console makes it unsuitable for serving private records to end users.

See PLAN.md, TASKS.md and AGENTS.md for the 40-minute scope and module boundaries.

## Team integration
The supplied team TALOS archive contributed the retrieval filter, synthetic-canary output validator, and saved sim-v1 configuration comparison. The live path filters candidate passages before canonical release and validates the released answer. The simulator table is historical and separate from the live extractive benchmark.
