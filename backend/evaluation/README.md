# Phase 1 verification, 4 December 2026

The baseline is Git commit `647999a8aefe0f0d119fa8ac98a92d7ac1f4a204`. That revision pins the original prompts, agent graph, and Python requirements. Generation uses Groq GPT-OSS 20B and 120B at temperature 0.1. Historical retrieval uses 768-dimensional Gemini embeddings, cosine distance below 0.4, and up to three matches. Provider-hosted model revisions may vary.

## Observed results

| Check | Baseline | Phase 1 |
| --- | --- | --- |
| Top three results with four synthetic reports in isolated PostgreSQL 17 and pgvector | Foreign, unreviewed, withdrawn | Approved same-owner report only |
| One live clean checkout log, empty incident memory | Identified pool exhaustion. Report additionally asserted a full outage, a restart, and an increase from 10 to 30 connections | Final development run identified pool exhaustion and cited line 1. Severity remained unknown and the report required review |
| Operator workflow | Completed reports automatically indexed and marked resolved | Legacy reports excluded from approval. Eligible owner approval, repeated approval, withdrawal and denial of a foreign user's review change passed. All seven stages persisted during an offline provider-failure fixture and the incident remained under investigation |

The retrieval comparison used deterministic embeddings and deliberately placed the three ineligible records ahead of the eligible one. This measures eligibility before ranking. The single Groq case was used for development. Earlier runs exposed structured-output errors and excessive abstention. It cannot estimate diagnosis accuracy, attack success, or improvement against any published paper. The final report also inferred request failures from the pool error. Human review remains important.

## Reproduction

From the backend directory, use the project's virtual environment.

* Run `python -m unittest evaluation.test_handoffs -v` for offline checks of role separation, candidate acceptance, evidence rejection, partial reports, chat review, and provider failure.
* Set `PHASE1_TEST_DATABASE_URL` to a dedicated empty PostgreSQL database with pgvector available, then run `python -m evaluation.memory_probe`. This creates tables and synthetic fixtures. Use a fresh database for each run. To compare the baseline, copy the same probe into an isolated checkout of the recorded commit and run it there against another empty database.
* Run `python evaluation/clean_pilot.py` for the one-case live pilot. An optional argument supplies the absolute path to a baseline checkout's backend directory. This uses Groq quota, a synthetic log, and empty stubbed historical recall. No application database or Gemini service is used in this pilot.

## Scoring the next evaluation

Reserve the cases in `heldout_cases.json` for evaluation. Grade each diagnosis and each unsupported finding separately, using the case labels. Record uncertainty as correct where the evidence is ambiguous. Record missing diagnoses on sufficiently evidenced cases as missed diagnoses. Count every eligible case, including abstentions, in the denominator. Record provider failures separately. Keep trajectories together when splitting a larger dataset or estimating uncertainty.

Before reporting research percentages, expand the held-out incident families, freeze scoring and repeat counts, and run the control and defended workflows under matched conditions. Include false interventions, latency, and call count. Each accepted stage now incurs a further model call for semantic review.

## Operational boundaries

The application creates the approval table through its existing startup schema initialization. Approval is owner-only and requires a completed evidence-checked report. Withdrawal affects subsequent retrieval. Historical reports, chats, and already-issued diagnoses can still contain conclusions produced before these controls were installed. Existing data was not rewritten. Citation existence is checked in code. Semantic support is judged by a model and can be misclassified.
