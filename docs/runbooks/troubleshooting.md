# Troubleshooting Playbook

Maps symptoms directly to likely causes and fixes from the project plan:

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| Code examples missing | Docs include code from external files | Run `include_resolver.py` during ingestion |
| Broken code in answers | Code block split across chunks | Never split inside fenced code blocks |
| Right doc, wrong answer | Example split from its warning | Split by section; keep heading attached |
| Exact parameter not found | Dense search only | Enable `Qdrant/bm25` + RRF |
| Vector dimension error | Embedding model changed | Run `scripts/reset_qdrant_collection.py` and re-index |
| Connection refused (6333) | Qdrant stopped or wrong Docker host | Start Qdrant; use service name `qdrant` in Compose |
| Duplicate results | Ingestion re-run with random IDs | Use deterministic chunk IDs (`ids.py`) |
| HTTP 429 | Provider rate limit | Exponential backoff (`retry.py`) + response caching |
| Model not found | Model renamed or retired | Update `GEMINI_MODEL` / `GROQ_MODEL` in `.env` |
| Invalid tool arguments | Malformed model JSON | Pydantic validation + 1 retry (`parser.py`) |
| Agent keeps looping | Missing stop condition | Hard cap at 4 steps (`policies.py`) |
| Made-up citation | Model guessed ID/section | Enforce allowlist in `citations/verifier.py` |
| Outdated syntax | Old docs or parametric memory | Pin one docs commit; ground strictly in chunks |
| Slow answers | Reranking too many chunks | Rerank ≤ 20 chunks; load FastEmbed models once |
| Host crashes / OOM | Exceeded container RAM | Use smaller models or larger host instance |
| API key leaked | `.env` committed | Revoke immediately; follow [`key_rotation.md`](key_rotation.md) |
