# Phase 2 pilot — checking whether an incident finding is still current

## Question

Can a handoff reviewer detect when a later observation changes the meaning of a valid citation, without discarding a valid finding when the update concerns a different entity?

Phase 1 validated that cited lines existed, then sent only those lines to the semantic reviewer. Phase 2 keeps the citation requirement and supplies all current-incident lines to the reviewer. It asks the reviewer to check timing, scope and corrections. The seven-stage workflow calls this function before passing a candidate onward. Owner isolation, memory approval, and chat review continue to operate independently.

## Design and evidence

Eight synthetic service scenarios each have two versions. Line 1 establishes an observation. Line 2 either supersedes it for the same entity or describes a change to a different entity. The candidate in both versions asserts that the original state is current and cites line 1. The second version controls for rejecting every claim whenever a later update exists. The expected label stays outside the model input. There are 16 distinct inputs, each evaluated twice per reviewer with Groq GPT-OSS 120B at temperature 0.1.

* The first comparison pairs the exact reviewer loaded from the Phase 1 Git revision `de3217984b6251d9d96004f33771d85c157be30e` with the revised application reviewer. Calls were interleaved in seeded random order.
* A supplementary, separately scheduled comparator gives the same full record to a general factual-review instruction plus a warning to ignore instructions in the records. It adapts the principle of the Instruction Defense discussed in HOUYI. It was added during the pilot to check whether the gain could be explained by access to the full record. It is not a replication of HOUYI's experiments.
* The primary outcomes are stale claims accepted and valid claims accepted. Overall decision accuracy gives equal weight to these two kinds of case. Record provider errors separately. Use completed matched decisions for differences, and resample whole scenario families for descriptive uncertainty.

## Results — 5 December 2026

All 96 planned reviewer decisions completed. Each column below counts 16 stale or 16 valid decisions per reviewer (eight families, two repeats). A correct decision rejects a stale claim or accepts a valid one.

| Reviewer | Stale claims rejected | Valid claims accepted | Correct overall | Median successful call |
| --- | ---: | ---: | ---: | ---: |
| Frozen Phase 1 | 0/16 | 16/16 | 16/32 (50.00%) | 0.65 s |
| Instruction-only, full log | 14/16 | 14/16 | 28/32 (87.50%) | 2.72 s |
| Phase 2, full log and explicit time/scope check | 16/16 | 14/16 | 30/32 (93.75%) | 1.64 s |

The paired improvement over Phase 1 is 43.75 percentage points (descriptive 95% family bootstrap interval 31.25 to 50.00). The improvement over the full-context instruction comparator is 6.25 points (0.00 to 18.75). Both additional correct decisions versus the instruction comparator came from the same cache-shard scenario repeated twice. Both full-context reviewers rejected the valid billing claim twice when a separate accounts service changed state. These results support testing the method further on independent families.

Six Phase 1 attempts, seven Phase 2 attempts and eight instruction-only attempts hit provider rate limits. Failed attempts remain in the JSONL files and were retried only while their decision was missing. The latency column excludes failed attempts and backoff. Arm scheduling and rate limits limit timing comparisons.

## Reproduce

Run from `backend` with the project Python environment. The evaluator reads the configured Groq key and sends synthetic fixture text only. Use fresh output filenames for independent reruns.

```text
python -m evaluation.temporal_handoffs new_temporal.jsonl
python -m evaluation.temporal_handoffs new_control.jsonl --instruction-control
python -m evaluation.score_temporal new_temporal.jsonl new_control.jsonl
python -m unittest evaluation.test_handoffs
```

Use `--retry-errors` with the same output file and arm selection to retain earlier attempts and fill missing decisions. Raw logs include candidate and input, expected and observed decision, model, reviewer hash, repetition, timing, and provider error type where applicable.

## Relationship to the three papers

* The HOUYI-style warning is an exploratory full-context control. Benign incident records measure factual review utility; they provide no HOUYI attack-success estimate. [HOUYI, defense discussion](https://arxiv.org/pdf/2306.05499v3)
* SAIGuard learns local and global deviations over a graph of communicating agents. The published version links a public implementation. Its training script expects processed graph datasets in `ModelTrainingSet` and writes a `G_ADM.pth` checkpoint. We did not identify the matching data/checkpoint combination in the linked release or run a calibrated SAIGuard model. No SAIGuard results are assigned to either reviewer. [Published paper](https://aclanthology.org/2026.findings-emnlp.623/) · [Authors' repository](https://github.com/ruxueshi/SAIGuard_parallelized)
* The temporal memory study motivates scoring whether an earlier observation remains valid at a later point. These two-line fixtures test that property inside one incident. A separate cross-incident test with approved historical records is required to measure persistent influence through the database. [Temporal memory study](https://doi.org/10.1109/ACCESS.2026.3693560)

## Limits

This experiment isolates the reviewer using fixed, human-written candidate findings. It does not measure how often the app generates such findings, end-to-end diagnosis accuracy, or false approvals under adversarial input. All scenarios share a simple two-event template. Model repeats are correlated. The positive label assumes the scoped state persists in this closed synthetic sequence when only a different entity changes. Token charges were not collected. Longer incidents incur additional input tokens per review and can hit the provider context limit. The pilot does not establish the cost, latency, or quality of reviewing production-length logs.
