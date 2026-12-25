# ADR 0005: Gemini Flash-Lite Free Tier with Groq Backup Behind One Gateway

- **Status:** Accepted
- **Context:** Free-tier model names and rate limits change frequently (e.g., Groq free-tier daily caps can be exhausted by one full test run). Gemini's free tier may use submitted content to improve Google products.
- **Decision:** Route all LLM calls exclusively through `src/docsbot/llm/`, read model names from `.env`/settings, add exponential backoff for HTTP 429, cache responses locally, and send only public FastAPI docs.
- **Consequences:** Easy provider swaps and quota protection; requires discipline to keep `.env` out of Git.
