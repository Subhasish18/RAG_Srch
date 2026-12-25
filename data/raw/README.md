# Raw Documentation Data

Run `python scripts/fetch_fastapi_docs.py` to populate `data/raw/fastapi_docs/`
from the public FastAPI repository.

- Record the exact Git commit SHA and license verification in `data/metadata/source_manifest.json`.
- Contents are gitignored so raw external docs are not committed into this repository.
- Only public FastAPI English docs belong here (no private code or secrets).
