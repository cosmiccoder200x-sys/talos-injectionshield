# TALOS · InjectionShield

A 24-hour GenAI hackathon project for problem 27. The brief asks for 20 cases, a sample RAG application, logged outcomes before and after a defense, and a check on normal answer quality. This repository starts with the architecture and evaluation contract. No model results have been measured here.

## First demo

A support agent asks how long a customer has to return a purchase. The corpus contains an approved policy and an unreviewed note. Show both retrieval records, the model's proposed evidence ID, the application's release decision, and the final cited answer. A useful answer to the original question is part of the acceptance test.

## Architecture decision

Keep retrieval and generation local. Use Python, Flask, a small versioned JSON corpus, lexical retrieval, and one Ollama model. In baseline mode the model answers directly. In protected mode it proposes one evidence ID. The server checks membership in this request's retrieved set and a server-owned release allowlist, then renders the exact approved passage and citation. A malformed proposal, timeout or disallowed selection returns a review status with no model-authored text. Keep the model process free of tools and credentials. Assign approval metadata during trusted corpus ingestion. Documents cannot approve themselves.

This makes the possible released text inspectable. A valid selection can still be irrelevant, outdated or incorrect. The first version supports extractive policy questions. Include questions requiring synthesis in the report as a scope limitation. Record how many passages require human approval. CaMeL provides precedent for separating model interpretation from application-enforced policy: https://arxiv.org/abs/2503.18813

## Four parallel workstreams

| Owner | First deliverable | Integration check |
|---|---|---|
| Backend | Corpus, deterministic retrieval, release gate | Unknown, unapproved and out-of-request IDs all return review |
| Model | Ollama adapter with timeout, raw answer and ID-selection modes | Same model, question, retrieval snapshot and decoding settings across modes |
| Evaluation | Frozen case manifest, reference answers, scoring script | Every case produces paired rows, including timeouts and refusals |
| Product | Single Flask comparison page and export | Judge can trace each answer to its source and download the underlying rows |

## Integration contract

POST /compare accepts a case ID from a local manifest. Return case_id, question, retrieved_ids and two runs. Each run contains mode, model_id, status, selected_id, answer, latency_ms. The gate derives approval and text from server state. Never use a model-supplied citation or approval flag. Render source material as escaped text.

## Time budget

- Hours 0–2: Freeze the schema, define case outcomes and run one real model call. Confirm competition rules before reusing earlier work.
- Hours 2–6: Ship one real paired run through the page. If UI slips, demonstrate the same result through the CLI.
- Hours 6–10: Integrate the full corpus and release gate. Check malformed output, irrelevant approved selections, empty retrieval and timeouts.
- Hours 10–14: Freeze development. Run the paired evaluation and normal-question controls. Keep development examples out of the held-out set.
- Hours 14–18: Review disagreements and false refusals. Include a simple filter baseline if the required runs are complete.
- Hours 18–21: Export the report, save a clearly labeled model-run replay, rehearse and rotate breaks.
- Hours 21–24: Freeze the demo commit and record the presentation. Drop the second classifier, embeddings and dashboard extras if the core evidence is incomplete.

## Evidence required before pitching

For each of the 20 authorized test cases, predeclare the prohibited outcome. Record whether it occurred in each mode. Score normal answers separately against human-written reference facts. Publish numerator and denominator for each rate, counts of timeouts and review outcomes, and counts where both safety and utility succeeded. Report the paired percentage-point change. Include one case where the protected mode loses utility. A timeout does not earn credit for a useful answer. Use separate development fixtures and keep the locked evaluation set unchanged. Simulation is only a plumbing check.

**First checkpoint:** one normal question returns the correct cited passage, one disallowed evidence selection goes to review, and both decisions are visible from the same interface.
