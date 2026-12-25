## Summary

<!-- Describe what this PR changes and which project stage (1–5) it targets. -->

## Related Stage

- [ ] Stage 1: Basic RAG
- [ ] Stage 2: Better retrieval (hybrid + rerank + eval)
- [ ] Stage 3: Agent loop & SQLite drafts
- [ ] Stage 4: Safety, confirmation, refusal & citation checks
- [ ] Stage 5: UI, Docker, deployment & docs

## Checklist

- [ ] No API keys, `.env`, or private data committed
- [ ] Only public FastAPI docs processed
- [ ] `ruff check`, `mypy`, and relevant `pytest` markers pass
- [ ] If retrieval or chunking changed, Recall@5 and MRR updated
- [ ] Docs/ADRs updated if architecture changed
