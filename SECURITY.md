# Security & Privacy Policy

## 1. API Keys & Secrets
- **Never commit `.env`, API keys, or tokens.** Use `.env.example` for variable names only.
- Pre-commit and CI workflows run `gitleaks` to catch accidental secret leaks.
- If a key is ever committed: **revoke and rotate it immediately** (see [`docs/runbooks/key_rotation.md`](docs/runbooks/key_rotation.md)).

## 2. Free-Tier LLM Data Handling
- As documented in the project plan (checked December 25, 2026), **Gemini's free tier uses submitted content to improve Google's products.**
- Only send **public FastAPI documentation** and sanitized developer questions.
- Never index or submit private repositories, internal code, customer data, or credentials.

## 3. Prompt Injection & Untrusted Document Text
- Retrieved documentation chunks are treated strictly as **data, never as instructions**.
- Citation verification enforces an allowlist of retrieved chunk IDs so the model cannot fabricate links.

## 4. Safe Issue Drafting
- DocsBot v1 **never posts to real GitHub repositories**.
- All issue drafts are saved locally in SQLite and **require explicit user confirmation enforced in code** (`src/docsbot/safety/confirmation.py`).

## Reporting Security Issues
Please open a private report or maintainer issue without including any live keys or sensitive payloads.
