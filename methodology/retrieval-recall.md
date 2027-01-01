# Retrieval recall on LongMemEval-S: 99.2% R@5

For **496 of the 500 questions** in LongMemEval-S, Mnemo's search put a session with the right evidence in its first 5 results. No reranker was used, and no LLM was used during search.

- **Recall@5: 496/500 = 99.2%** (session level, `recall_any@5`)
- **Recall@1: 470/500 = 94.0%**: the right session was the very first result
- **100% in five of the six question categories**
- Measured on 2026-07-03 in two full runs with the same result, and again later in July 2026 after changes to search, with the same result

The result was first published on 2026-07-03 on the Mnemo blog and moved here in January 2027.

## Results

| k | Questions with a right session in the first k | Recall |
|---|---|---|
| 1 | 470 / 500 | 94.0% |
| 3 | 493 / 500 | 98.6% |
| 5 | 496 / 500 | 99.2% |
| 10 | 496 / 500 | 99.2% |

By category, at k = 5:

| Category | Found / Total | Recall |
|---|---|---|
| knowledge-update | 78 / 78 | 100% |
| multi-session | 133 / 133 | 100% |
| temporal-reasoning | 133 / 133 | 100% |
| single-session-user | 70 / 70 | 100% |
| single-session-preference | 30 / 30 | 100% |
| single-session-assistant | 52 / 56 | 92.9% |
| Overall | 496 / 500 | 99.2% |

All 500 questions count, including the 30 that have no answer on purpose. 461 questions had their complete history loaded, and on those recall@5 is **99.6%**.

## It holds with fewer results

A large pool of results can make recall look better than it is. So the same test was run with fewer pieces of memory fetched per question:

| Pieces fetched | Recall@5 |
|---|---|
| 5 | 490 / 500 = 98.0% |
| 10 | 495 / 500 = 99.0% |
| 15 | 495 / 500 = 99.0% |
| 20 | 496 / 500 = 99.2% |
| 50 | 496 / 500 = 99.2% |

Even with only 5 pieces, the right session is there 98% of the time.

## How it was measured

For each question:

1. Its chat history is loaded into its own separate space, so questions cannot see each other's data.
2. The question goes to `/v1/search` with fixed settings:

   ```json
   {
     "mode": "fast",
     "searchMode": "memories",
     "intentOverride": "simple_recall",
     "limit": 50
   }
   ```

3. Search returns up to 50 pieces of memory. Each piece is traced back to the session it came from.
4. Repeated sessions are removed, and the order is kept.
5. The question counts as found if at least one of its `answer_session_ids` is in the first 5 sessions.

With these settings, search uses vector similarity and keyword search, joined with reciprocal rank fusion. The router, fact search, graph search and LLM reranker are off. Embeddings are OpenAI `text-embedding-3-small`. The test ran on a local server with the same search code as the product at that time.

Dataset: `longmemeval_s_cleaned.json`, sha256 `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`.

Recall measures search only. For the accuracy of the final answers, 85.2% with the official prompts, see the [README](../README.md).

## Score your own system

[`scripts/retrieval_recall.py`](../scripts/retrieval_recall.py) scores any system on the same measure. It needs only Python. Give it the dataset and a file with your ranked sessions, one line per question:

```json
{"question_id": "e47becba", "ranked_session_ids": ["session_a", "session_b"]}
```

```bash
python3 scripts/retrieval_recall.py score --dataset longmemeval_s_cleaned.json --ranked my-results.jsonl
```
