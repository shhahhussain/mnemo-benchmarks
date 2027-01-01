#!/usr/bin/env python3
"""Score session-level recall@k on LongMemEval-S for any system.

Needs only the Python standard library. A question is a hit at k when at least
one of its answer_session_ids is in the first k different sessions
(recall_any@k). A question with no result counts as a miss.

Usage:
  python3 retrieval_recall.py score --dataset longmemeval_s_cleaned.json --ranked my-results.jsonl

Each line of the ranked file:
  {"question_id": "...", "ranked_session_ids": ["best", "second", "..."]}
"""

import argparse
import json
from collections import defaultdict

KS = (1, 3, 5, 10)


def score(dataset, ranked):
    total = len(dataset)
    hits = {k: 0 for k in KS}
    by_type = defaultdict(lambda: [0, 0])
    missed, no_result = [], []
    for row in dataset:
        qid = row["question_id"]
        gold = set(row["answer_session_ids"])
        if qid not in ranked:
            no_result.append(qid)
        sessions = list(dict.fromkeys(ranked.get(qid, [])))
        for k in KS:
            hits[k] += any(s in gold for s in sessions[:k])
        found = any(s in gold for s in sessions[:5])
        by_type[row["question_type"]][0] += found
        by_type[row["question_type"]][1] += 1
        if not found:
            missed.append(qid)

    def cell(found, count):
        return {"found": found, "total": count, "percent": round(100 * found / count, 1)}

    return {
        "recall_any": {f"r_at_{k}": cell(hits[k], total) for k in KS},
        "r_at_5_by_category": {name: cell(*v) for name, v in sorted(by_type.items())},
        "missed_at_5": missed,
        "no_result": no_result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("score", help="score a file of ranked sessions")
    p.add_argument("--dataset", required=True, help="path to longmemeval_s_cleaned.json")
    p.add_argument("--ranked", required=True, help="JSONL: question_id, ranked_session_ids")
    args = parser.parse_args()

    with open(args.dataset, encoding="utf-8") as f:
        dataset = json.load(f)
    with open(args.ranked, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    ranked = {r["question_id"]: r["ranked_session_ids"] for r in rows}
    print(json.dumps(score(dataset, ranked), indent=2))


if __name__ == "__main__":
    main()
