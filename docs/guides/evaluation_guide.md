# Evaluation Guide (Stage 2+)

1. Write test questions **before** optimizing retrieval (`eval/datasets/dev_questions.jsonl`).
2. Keep **15 questions** untouched in `eval/datasets/holdout_questions.jsonl` for final scoring only.
3. Run retrieval-only benchmarks freely (zero LLM calls):
   - `dense_only` (baseline)
   - `bm25_only`
   - `hybrid_rrf`
   - `hybrid_rrf_rerank` (top 20 → keep 5)
4. Run `no_search.yaml` once to verify answers come from retrieved docs rather than model memory.
5. Check free-tier quota (`scripts/check_free_tier_limits.py`) before full LLM evaluation runs.
6. Record answer correctness, citation accuracy, refusal accuracy, tool choice, and latency in one comparison table.
