"""Measure retrieval quality on a labelled trilingual question set.

Clinic documents are in Georgian only, so the English and Russian rows measure
cross-lingual retrieval. Usage: python evals/retrieval.py [--min-found 0.9]
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rag.vectorstore import search_conversation

CASES = Path(__file__).with_name("retrieval_cases.json")


def first_relevant_rank(questions: list[str], expected: list[str]) -> int | None:
    for rank, (doc, _) in enumerate(search_conversation(questions), 1):
        if f"{doc.metadata['source']}-{doc.metadata['id']}" in expected:
            return rank
    return None


def summarize(ranks: list[int | None]) -> dict[str, float]:
    total = len(ranks)
    return {
        "hit@1": sum(rank == 1 for rank in ranks) / total,
        "found": sum(rank is not None for rank in ranks) / total,
        "MRR": sum(1 / rank for rank in ranks if rank) / total,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-found", type=float, default=0.0)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    ranks = defaultdict(list)
    for case in json.loads(CASES.read_text(encoding="utf-8")):
        rank = first_relevant_rank(
            [*filter(None, [case.get("previous")]), case["question"]], case["expected"]
        )
        ranks[case["lang"]].append(rank)
        ranks["all"].append(rank)
        if rank != 1:
            print(f"rank {rank or 'miss'}: [{case['lang']}] {case['question']}")

    print(f"\n{'lang':<6}{'n':>4}{'hit@1':>8}{'found':>8}{'MRR':>8}")
    for lang in ("ka", "en", "ru", "all"):
        scores = summarize(ranks[lang])
        print(f"{lang:<6}{len(ranks[lang]):>4}" + "".join(f"{s:>8.2f}" for s in scores.values()))
    return int(summarize(ranks["all"])["found"] < args.min_found)


if __name__ == "__main__":
    raise SystemExit(main())
