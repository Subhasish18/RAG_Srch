# ADR 0003: Implement the Agent Loop Manually (Max 4 Steps, 2 Tools)

- **Status:** Accepted
- **Context:** Heavy agent frameworks hide control flow and make debugging, testing, and interview explanations harder.
- **Decision:** Write the loop directly in `src/docsbot/agent/loop.py` with a hard 4-step cap, Pydantic-validated JSON tool arguments (1 retry on malformed output), and strictly two v1 tools: `search_docs` and `draft_issue`.
- **Consequences:** Transparent traces, deterministic tests, and tight scope control.
