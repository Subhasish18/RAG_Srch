# Runbook: Re-indexing Qdrant

Run this whenever the FastAPI docs commit changes or when switching embedding models (prevents vector dimension mismatch errors):

1. Update `DOCS_SOURCE_REF` (optional) and run `python scripts/fetch_fastapi_docs.py`.
2. Verify `data/metadata/source_manifest.json` updated with the new commit SHA.
3. Run `python scripts/reset_qdrant_collection.py` (deletes and recreates the collection).
4. Run `python scripts/run_ingest.py`.
5. Run `python eval/runners/run_retrieval_eval.py` to confirm Recall@5 and MRR did not regress.
