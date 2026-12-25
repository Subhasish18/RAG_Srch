# Runbook: Handling HTTP 429 Rate Limits

1. Verify current provider quotas on your Gemini/Groq account page (limits change often).
2. Confirm `LLM_CACHE_ENABLED=true` so repeat tests do not burn daily quota.
3. Run retrieval-only evaluation (`eval/runners/run_retrieval_eval.py`) when tuning search — it uses zero LLM calls.
4. Check `scripts/check_free_tier_limits.py` before running full end-to-end evals.
5. Rely on exponential backoff (`retry.py`) and Gemini → Groq fallback (`router.py`).
