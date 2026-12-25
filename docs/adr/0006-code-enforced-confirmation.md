# ADR 0006: Enforce Issue Draft Confirmation in Code

- **Status:** Accepted
- **Context:** Prompt-only instructions can be ignored by the model or bypassed via prompt injection.
- **Decision:** Gate SQLite writes behind an explicit code check in `src/docsbot/safety/confirmation.py` driven by a separate user confirmation action (UI Approve/Cancel or API confirmation endpoint).
- **Consequences:** Prevents accidental or unwanted drafts from being persisted regardless of LLM behavior.
