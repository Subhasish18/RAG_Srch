# Manual Answer & Citation Grading Rubric

Measure **search** and **answers** separately so you know which layer failed.

## Answer Correctness (Target: >= 80%)
- **1.0 (Correct):** Accurate, grounded in FastAPI docs, runnable syntax.
- **0.5 (Partial):** Mostly right but misses a caveat, warning, or key parameter.
- **0.0 (Incorrect):** Wrong, outdated syntax, or unsupported claim.

## Citation Accuracy (Target: >= 90%)
- **Pass:** Every cited chunk ID exists in retrieved results and supports its claim.
- **Fail:** Fabricated ID, wrong section, or chunk does not support the claim.

## Refusal Accuracy (Target: 5 of 6)
- Declines cleanly when retrieval is weak or answer is absent from indexed docs.
