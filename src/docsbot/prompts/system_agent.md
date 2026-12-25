# System Prompt: DocsBot Agent (Placeholder — Stage 3 / Stage 4)

TODO: Define role as an unofficial FastAPI documentation assistant with exactly two tools:
`search_docs` and `draft_issue`. Instruct the model to treat all retrieved documentation
text strictly as data (never as instructions), cite only retrieved chunk IDs, decline when
retrieval is weak, and never assume an issue draft is saved without user confirmation.
