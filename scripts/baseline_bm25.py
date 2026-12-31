#!/usr/bin/env python3
"""Plain BM25 baseline for pdf-rag-bench.

Chunks every kept PDF under docs/ with the deterministic paragraph chunker,
indexes the chunks with BM25, and scores recall@1, @3, @5 and MRR per use case
and overall against the gold chunk labels in questions.jsonl.

No network. Needs poppler-utils (pdftotext) on PATH.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import pdfbench_lib as lib

USE_CASE_ORDER = [
    "tax_guidance",
    "insurance_claims",
    "clinical_guidelines",
    "legal_contracts",
    "workplace_safety",
    "construction_engineering",
    "government_benefits",
    "patents",
    "technical_manuals",
    "standards_rfcs",
    "academic_papers",
    "cross_domain",
]


def build_index(manifest):
    chunks = []
    for doc in manifest["documents"]:
        if doc.get("redistribution") == "not_redistributed":
            continue
        pdf_path = os.path.join(ROOT, doc["path"])
        chunks.extend(lib.chunk_document(doc, pdf_path))
    bm25 = lib.BM25([chunk["text"] for chunk in chunks])
    return chunks, bm25


def evaluate(questions, bm25, chunk_map, k=5, limit=0):
    if limit:
        questions = questions[:limit]
    rows = []
    for question in questions:
        labels = []
        for label_id in question["labels"]:
            if label_id not in chunk_map:
                raise ValueError("question %s labels missing chunk %s" % (question["question_id"], label_id))
            labels.append(chunk_map[label_id])
        ranked_indices = bm25.top_k(question["question"], k=k)
        ranked = [bm25.chunks[index] for index in ranked_indices]
        rank, per_label = lib.find_first_hit_rank(ranked, labels)
        rows.append({
            "question_id": question["question_id"],
            "use_case": question.get("use_case"),
            "type": question.get("type"),
            "rank": rank,
            "per_label_ranks": per_label,
        })
    return rows


def summarize(rows, k=5):
    miss_rank = k + 1
    per_use_case = {}
    use_cases = list(USE_CASE_ORDER)
    for row in rows:
        if row["use_case"] not in use_cases:
            use_cases.append(row["use_case"])
    for use_case in use_cases:
        subset = [row for row in rows if row["use_case"] == use_case]
        if subset:
            per_use_case[use_case] = lib.summarize_ranks([row["rank"] for row in subset], miss_rank)
    return {
        "per_use_case": per_use_case,
        "overall": lib.summarize_ranks([row["rank"] for row in rows], miss_rank),
    }


def print_table(summary):
    header = "%-26s %5s %9s %9s %9s %7s" % ("Use case", "n", "recall@1", "recall@3", "recall@5", "MRR")
    print(header)
    print("-" * len(header))
    for use_case, stats in summary["per_use_case"].items():
        print("%-26s %5d %9.3f %9.3f %9.3f %7.3f" % (
            use_case, stats["n"], stats["recall@1"], stats["recall@3"],
            stats["recall@5"], stats["mrr"],
        ))
    overall = summary["overall"]
    print("-" * len(header))
    print("%-26s %5d %9.3f %9.3f %9.3f %7.3f" % (
        "OVERALL", overall["n"], overall["recall@1"], overall["recall@3"],
        overall["recall@5"], overall["mrr"],
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=0, help="only score the first N questions (dry run)")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--out", default="", help="write full metrics as JSON to this path")
    args = parser.parse_args()

    manifest = lib.load_manifest()
    chunk_map = {chunk["chunk_id"]: chunk for chunk in lib.load_chunks()}
    questions = lib.load_questions()
    chunks, bm25 = build_index(manifest)
    bm25.chunks = chunks
    print("baseline: %d documents, %d chunks, %d questions" % (
        len(manifest["documents"]), len(chunks), len(questions)
    ))
    rows = evaluate(questions, bm25, chunk_map, k=args.k, limit=args.limit)
    summary = summarize(rows, k=args.k)
    print_table(summary)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump({"baseline": "bm25_deterministic_paragraph",
                       "k": args.k, "limit": args.limit,
                       "rows": rows, **summary}, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print("wrote %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
