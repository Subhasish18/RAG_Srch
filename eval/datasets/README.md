# Evaluation Datasets

Keep **15 questions** locked in `holdout_questions.jsonl` and run them only at the end
to avoid tuning prompts or chunking parameters to the test set.

## Planned 60-Question Mix
| Category | Count | Purpose |
| --- | ---: | --- |
| Direct | 30 | Standard FastAPI documentation lookups |
| Casual rewording | 10 | Natural developer phrasing without doc jargon |
| Exact symbol / error / param | 8 | Tests BM25 lexical recall |
| No answer in docs | 6 | Tests refusal accuracy (target: 5/6) |
| Issue draft / follow-up | 6 | Tests tool choice (`draft_issue` vs clarifying question) |

Schema: see [`schema.json`](schema.json).
Root convenience file `eval/questions.jsonl` is kept to match the original project plan layout.
