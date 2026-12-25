# RAG support agent project plan

Dec 25, 2026 · @SubD

## Overview

Build a developer docs assistant for FastAPI that answers with citations and can draft a GitHub issue when the docs don’t resolve a problem.

- **Problem:** developers lose time searching long documentation for the right setting, error or example.
- **Core:** hybrid search (meaning plus keywords), reranking and checked citations.
- **Agent:** two tools, `search_docs` and `draft_issue` (saved locally, never posted).
- **Done means:** a live demo, a test set of 50–100 questions, a results table and a README.

**Not in version 1:** logins, voice, multiple languages, posting to real repositories, a second project’s docs, model fine-tuning.

## Requirements

You can build all of this at no cost on a normal laptop (8 GB RAM is a comfortable target), using free API tiers.

**Know before starting:** Python functions and classes, JSON, using a terminal, basic Git. Learn FastAPI, Docker and embeddings as you go.

| Part                  | Choice                                      | Why                                                                                   |
| --------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------- |
| Language and API      | Python 3.11+, FastAPI                       | Common in AI backend work                                                             |
| Markdown parsing      | markdown-it-py                              | Finds headings and code blocks                                                        |
| Embeddings            | `BAAI/bge-small-en-v1.5` via FastEmbed      | Runs locally, free                                                                    |
| Keyword search        | `Qdrant/bm25`                               | Built to work with Qdrant                                                             |
| Vector store          | Qdrant in Docker                            | Supports [hybrid queries](https://qdrant.tech/documentation/search/hybrid-queries.md) |
| Reranker              | Small cross-encoder via FastEmbed           | Runs locally                                                                          |
| LLM                   | Gemini Flash-Lite free tier; Groq as backup | Free to start                                                                         |
| UI                    | Streamlit                                   | Quick chat screen                                                                     |
| Issue drafts          | SQLite                                      | No server needed                                                                      |
| Testing and packaging | pytest, Docker Compose                      | One command to run                                                                    |

**Free-tier cautions (checked 25 December 2026):**

- Gemini’s free tier [uses your content to improve Google’s products](https://ai.google.dev/gemini-api/docs/pricing). Send only public documents, never private code or keys.
- A December [reading of Groq’s limits](https://truto.one/tools/api-rate-limits/groq/) shows 10 requests a minute and 100 a day for `gpt-oss-120b` on the free plan. One full test run can use the whole day.
- Limits and model names change often. Check your account page, and keep the model name in a settings file.

## Architecture and folders

Documents are indexed once; each question then goes through an agent that searches, answers, asks for more detail or drafts an issue.

_Diagram: One agent answers from the docs or drafts a confirmed issue (system architecture)_

- FastAPI docs · public Markdown files
- Ingest · read, chunk, embed
- Qdrant · dense and BM25 vectors
- Developer question · chat screen and API
- Agent (LLM) (highlighted) · chooses the next step
- Reply · cited answer, question or no
- search_docs · hybrid search, then rerank
- draft_issue · only after user confirms
- SQLite · issue drafts
- FastAPI docs → Ingest
- Ingest → Qdrant
- Developer question → Agent (LLM)
- Agent (LLM) → search_docs
- Agent (LLM) → draft_issue
- draft_issue → SQLite
- Agent (LLM) → Reply

```
docsbot/
  data/raw/          Markdown docs from the FastAPI repo
  app/
    ingest.py        read, chunk, embed, store
    retrieve.py      dense, BM25, fusion, rerank
    llm.py           the only file that calls a model
    agent.py         loop and tool choice
    tools.py         search_docs, draft_issue
    citations.py     check each cited section
    api.py           FastAPI endpoints
  ui/chat.py         Streamlit screen
  eval/
    questions.jsonl  test questions and correct sections
    run_eval.py
  tests/
  .env.example       variable names only, no keys
  docker-compose.yml
  requirements.txt
  README.md
```

## Build steps

Each stage ends with something that works, so you can stop after stage 2 and still have a resume project.

### Stage 1: basic RAG

- [ ] Create the repo, virtual environment, `.gitignore` and `.env`
- [ ] Download FastAPI’s English docs from GitHub, check the license and note the commit used
- [ ] Read the Markdown and resolve any included code examples
- [ ] Split by headings into chunks of about 300–500 tokens, keeping code blocks whole
- [ ] Save file path, heading and section link with every chunk
- [ ] Embed, store in Qdrant and fetch the top 5
- [ ] Ask the model to answer only from those chunks and cite them
- [ ] Add a `/ask` endpoint

**Done when:** one question gets a correct answer with a link to the right section.

### Stage 2: better retrieval

- [ ] Write the test questions first
- [ ] Record dense-only scores as your baseline
- [ ] Add BM25 and combine both lists with reciprocal rank fusion (RRF)
- [ ] Retrieve about 20 chunks, rerank, keep 5
- [ ] Compare all four setups in one table

**Done when:** you can say which setup wins, with numbers.

### Stage 3: agent

- [ ] Define both tools with clear descriptions and typed inputs
- [ ] Write the loop yourself: model picks a tool, code runs it, result goes back
- [ ] Stop after 4 steps
- [ ] Store issue drafts in SQLite

**Done when:** it searches for how-to questions and drafts an issue for problems it can’t solve.

### Stage 4: safety and checks

- [ ] Ask the user to confirm before saving any issue draft, enforced in code
- [ ] Reply “I couldn’t find this” when retrieval is weak
- [ ] Verify each citation points to a retrieved chunk that supports the claim
- [ ] Treat document text as data, never as instructions

### Stage 5: ship

- [ ] Add the chat screen and Docker Compose
- [ ] Deploy to a free or low-cost host (check its memory limit first)
- [ ] Write the README with diagram, results and limitations
- [ ] Record a 2-minute demo video
- [ ] Ask 5 developers or classmates to try it and note where it fails

## Testing and evaluation

Measure search and answers separately, so you know which one failed.

**Test set mix (for 60 questions):** 30 direct, 10 reworded in casual language, 8 with exact function, parameter or error names, 6 with no answer in the documents, 6 that should draft an issue or need a follow-up.

| Measure            | Question it answers                  | Starting target      |
| ------------------ | ------------------------------------ | -------------------- |
| Recall@5           | Is the right passage in the top 5?   | 85% or more          |
| MRR                | How high does it rank?               | Higher than baseline |
| Answer correctness | Is the answer right? (check by hand) | 80% or more          |
| Citation accuracy  | Does the cited section support it?   | 90% or more          |
| Refusal accuracy   | Does it decline when it should?      | 5 of 6               |
| Tool choice        | Did it pick the right action?        | 90% or more          |
| Latency            | Seconds per answer                   | Under 8              |

These targets are goals to adjust, not industry standards. Recall and MRR need no LLM calls, so run them as often as you like. Keep 15 questions aside and use them only at the end, to avoid tuning to the test.

## Errors to expect

Most bad answers start in text extraction or chunking, so inspect the retrieved chunks before changing the prompt. This list covers the likely problems, not every possible one.

| What you see                   | Likely cause                                | Fix                                                  |
| ------------------------------ | ------------------------------------------- | ---------------------------------------------------- |
| Code examples missing          | Docs include code from separate files       | Insert the referenced files during ingestion         |
| Broken code in answers         | Code block split across chunks              | Never split inside a code block                      |
| Right document, wrong answer   | Chunk splits an example from its warning    | Split by section; include the heading                |
| Exact parameter name not found | Dense search only                           | Add BM25                                             |
| Vector dimension error         | Embedding model changed                     | Delete the collection and re-index                   |
| Connection refused (port 6333) | Qdrant not running, or wrong host in Docker | Start it; in Compose use the service name            |
| Duplicate results              | Ingestion run twice                         | Use stable IDs made from file, page and chunk        |
| HTTP 429                       | Rate limit                                  | Wait and retry with increasing delays; cache answers |
| Model not found                | Model renamed or retired                    | Update the name in settings                          |
| Invalid tool arguments         | Model returned bad JSON                     | Validate with Pydantic, retry once                   |
| Agent keeps looping            | No stop condition                           | Cap steps at 4                                       |
| Made-up citation               | Model guessed                               | Allow only IDs from retrieved chunks                 |
| Outdated syntax in answer      | Old docs, or model used its memory          | Index one version; answer only from chunks           |
| Slow answers                   | Reranking too many chunks                   | Rerank 20 or fewer; load models once                 |
| Crashes on the host            | Out of memory                               | Use smaller models or a bigger instance              |
| API key leaked                 | `.env` committed                            | Revoke the key at once; add `.env` to `.gitignore`   |

## Advantages, disadvantages and risks

The project is worth doing for its depth; its main danger is growing too large to finish.

| Advantages                                          | Disadvantages                                            |
| --------------------------------------------------- | -------------------------------------------------------- |
| Covers backend, search, LLMs, agents and deployment | RAG projects are common, so results must set yours apart |
| You can check answers by running the code           | Writing the test set is slow, manual work                |
| Free to build                                       | Free tiers limit speed and may change                    |
| Each stage is usable on its own                     | Many moving parts to debug                               |
| Gives measurable resume claims                      | Index needs refreshing when the docs change              |

| Risk                                           | What to do                                         |
| ---------------------------------------------- | -------------------------------------------------- |
| Exams or other work eat the schedule           | Finish stages 1–2 first; the dates can slide       |
| Scope creep                                    | No third tool until all five stages are done       |
| Model already knows FastAPI and skips the docs | Require citations and compare with a no-search run |
| People mistake it for an official FastAPI tool | Label it unofficial and credit the docs            |
| Copying code you can’t explain                 | Write the core parts yourself and keep notes       |

## Resume, interviews and first week

Put only numbers you measured on your resume.

> Built a developer docs agent over \[N\] documentation pages using FastAPI and Qdrant; hybrid search with reranking raised Recall@5 from \[A\]% to \[B\]% on \[Q\] questions.

**Skills you can list once you’ve used them:** Python, FastAPI, RAG, embeddings, hybrid search, reranking, vector databases, tool calling, LLM evaluation, Docker, SQLite.

**Be ready to answer:**

- Why hybrid search, and when did it not help?
- How did you choose chunk size?
- How do you detect a made-up answer?
- What stops the agent from saving an unwanted issue draft?
- What would change with 10,000 documents or 1,000 users?
