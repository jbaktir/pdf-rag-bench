#!/usr/bin/env python3
"""Compare chunkers and retrievers on the 300 pdf-rag-bench questions.

For every chunker under chunks/:
  - BM25 over that chunker's chunks
  - dense retrieval over embeddings/<chunker>/<model>.f32.npy
  - hybrid score fusion (min-max normalised per query) at weight 0.5/0.5 and at
    the best simple weight from a 0.1..0.9 grid (chosen on overall MRR, stated)

Prints recall@1, @3, @5 and MRR per use case and overall.

Dense models are embedded with sentence-transformers (Hugging Face) or an
OpenAI-compatible embedding service (EMBED_BASE_URL + LLM_API_KEY/EMBED_API_KEY).
Large-model .npy files can be fetched from the GitHub release with --fetch-large.
"""

import argparse
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import pdfbench_lib as lib
import embed_chunks

CHUNKERS = ["deterministic_paragraph", "fixed_token_512_overlap15", "llm-qwen4"]
USE_CASE_ORDER = [
    "tax_guidance", "insurance_claims", "clinical_guidelines", "legal_contracts",
    "workplace_safety", "construction_engineering", "government_benefits", "patents",
    "technical_manuals", "standards_rfcs", "academic_papers", "cross_domain",
]
WEIGHT_GRID = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
RELEASE_TAG = "v0.2.0"
REPO = "jbaktir/pdf-rag-bench"


def ensure_embedding_file(chunker, model, embeddings_dir, fetch_large=False):
    path = os.path.join(embeddings_dir, chunker, model + ".f32.npy")
    sidecar = os.path.join(embeddings_dir, chunker, model + ".json")
    if os.path.exists(path):
        return path
    if fetch_large:
        url = "https://github.com/%s/releases/download/%s/%s__%s.f32.npy" % (
            REPO, RELEASE_TAG, model, chunker
        )
        print("fetch: %s" % url, flush=True)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(url, path)
        return path
    raise FileNotFoundError(
        "missing embedding %s. Run scripts/embed_chunks.py or pass --fetch-large to download the release asset." % path
    )


def normalize_scores(scores):
    lo = min(scores)
    hi = max(scores)
    if hi <= lo:
        return [0.0 for _ in scores]
    return [(s - lo) / (hi - lo) for s in scores]


def summarize_by_use_case(rows, k):
    miss_rank = k + 1
    per_use_case = {}
    for use_case in USE_CASE_ORDER:
        subset = [row for row in rows if row["use_case"] == use_case]
        if subset:
            per_use_case[use_case] = lib.summarize_ranks([row["rank"] for row in subset], miss_rank)
    return {
        "per_use_case": per_use_case,
        "overall": lib.summarize_ranks([row["rank"] for row in rows], miss_rank),
    }


def rank_for_scores(chunks, scores, labels, k):
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    ranked = [chunks[i] for i in order[:k]]
    rank, _ = lib.find_first_hit_rank(ranked, labels)
    return rank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chunkers", default=",".join(CHUNKERS))
    parser.add_argument("--models", default=",".join(embed_chunks.MODELS.keys()))
    parser.add_argument("--embeddings-dir", default=os.path.join(ROOT, "embeddings"))
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--fetch-large", action="store_true")
    parser.add_argument("--out", default="")
    parser.add_argument("--print-report", default="", help="print tables from a saved JSON report, no embedding")
    args = parser.parse_args()

    if args.print_report:
        with open(args.print_report, "r", encoding="utf-8") as handle:
            print_report(json.load(handle))
        return 0

    import numpy as np

    gold = {chunk["chunk_id"]: chunk for chunk in lib.load_chunks()}
    questions = lib.load_questions()
    if args.limit:
        questions = questions[:args.limit]
    question_labels = [[gold[cid] for cid in q["labels"]] for q in questions]

    models = [m for m in args.models.split(",") if m]
    chunkers = [c for c in args.chunkers.split(",") if c]

    query_vectors = {}
    for model in models:
        print("embed queries: %s (%d)" % (model, len(questions)), flush=True)
        embedder = embed_chunks.Embedder(model, device=args.device)
        query_vectors[model] = embedder.embed_queries(questions)
        del embedder

    report = {"k": args.k, "n_questions": len(questions), "chunkers": {}}
    for chunker in chunkers:
        chunk_path = os.path.join(ROOT, "chunks", chunker + ".jsonl")
        chunks = lib.read_jsonl(chunk_path)
        bm25 = lib.BM25([chunk["text"] for chunk in chunks])
        results = {}
        # BM25 only
        bm25_rows = []
        bm25_all_scores = []
        for question, labels in zip(questions, question_labels):
            scores = bm25.scores(question["question"])
            bm25_all_scores.append(scores)
            bm25_rows.append({
                "question_id": question["question_id"],
                "use_case": question["use_case"],
                "rank": rank_for_scores(chunks, scores, labels, args.k),
            })
        results["bm25"] = summarize_by_use_case(bm25_rows, args.k)
        results["bm25"]["rows"] = bm25_rows

        for model in models:
            npy_path = ensure_embedding_file(chunker, model, args.embeddings_dir, args.fetch_large)
            with open(os.path.join(args.embeddings_dir, chunker, model + ".json"), "r", encoding="utf-8") as handle:
                sidecar = json.load(handle)
            if sidecar["chunk_ids"] != [c["chunk_id"] for c in chunks]:
                raise ValueError("chunk order mismatch in %s %s" % (chunker, model))
            vectors = np.load(npy_path).astype(np.float32)
            queries = query_vectors[model]
            dense_scores = queries @ vectors.T  # rows are L2-normalised (float16 stored)
            dense_rows = []
            hybrid_by_weight = {w: [] for w in WEIGHT_GRID}
            for index, (question, labels) in enumerate(zip(questions, question_labels)):
                b = normalize_scores(bm25_all_scores[index])
                d = normalize_scores([float(x) for x in dense_scores[index]])
                dense_rows.append({
                    "question_id": question["question_id"],
                    "use_case": question["use_case"],
                    "rank": rank_for_scores(chunks, dense_scores[index], labels, args.k),
                })
                for weight in WEIGHT_GRID:
                    fused = [weight * b[i] + (1.0 - weight) * d[i] for i in range(len(chunks))]
                    hybrid_by_weight[weight].append({
                        "question_id": question["question_id"],
                        "use_case": question["use_case"],
                        "rank": rank_for_scores(chunks, fused, labels, args.k),
                    })
            results["dense:" + model] = summarize_by_use_case(dense_rows, args.k)
            results["dense:" + model]["rows"] = dense_rows
            results["hybrid50:" + model] = summarize_by_use_case(hybrid_by_weight[0.5], args.k)
            results["hybrid50:" + model]["rows"] = hybrid_by_weight[0.5]
            # best simple weight on overall MRR
            best_weight = max(WEIGHT_GRID, key=lambda w: (
                lib.mrr([r["rank"] for r in hybrid_by_weight[w]]), -abs(w - 0.5)
            ))
            results["hybridbest:" + model] = summarize_by_use_case(hybrid_by_weight[best_weight], args.k)
            results["hybridbest:" + model]["rows"] = hybrid_by_weight[best_weight]
            results["hybridbest:" + model]["weight"] = best_weight
            results["hybridbest:" + model]["note"] = "weight on BM25 in min-max fused score (grid 0.1..0.9, chosen on overall MRR)"
            results["_meta:" + model] = {
                "embedding_file": os.path.relpath(npy_path, ROOT),
                "embedding_bytes": os.path.getsize(npy_path),
                "embedding_seconds": sidecar["embedding_seconds"],
                "dimension": sidecar["dimension"],
                "revision": sidecar["revision"],
            }
        report["chunkers"][chunker] = {
            "n_chunks": len(chunks),
            "chunk_file_bytes": os.path.getsize(chunk_path),
            "results": results,
        }

    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print("wrote %s" % args.out)

    print_report(report)
    return 0


def print_report(report):
    for chunker, data in report["chunkers"].items():
        print("\n=== %s (%d chunks) ===" % (chunker, data["n_chunks"]))
        header = "%-34s %9s %9s %9s %7s" % ("Retriever", "recall@1", "recall@3", "recall@5", "MRR")
        print(header)
        print("-" * len(header))
        for name, stats in data["results"].items():
            if name.startswith("_meta:"):
                continue
            overall = stats["overall"]
            extra = ""
            if "weight" in stats:
                extra = "  (bm25 weight %.1f)" % stats["weight"]
            print("%-34s %9.3f %9.3f %9.3f %7.3f%s" % (
                name, overall["recall@1"], overall["recall@3"],
                overall["recall@5"], overall["mrr"], extra
            ))
        for name, stats in data["results"].items():
            if name.startswith("_meta:"):
                continue
            print("\n  %s / %s  (per use case)" % (chunker, name))
            print("  %-26s %5s %9s %9s %9s %7s" % ("Use case", "n", "recall@1", "recall@3", "recall@5", "MRR"))
            for use_case, use_stats in stats["per_use_case"].items():
                print("  %-26s %5d %9.3f %9.3f %9.3f %7.3f" % (
                    use_case, use_stats["n"], use_stats["recall@1"], use_stats["recall@3"],
                    use_stats["recall@5"], use_stats["mrr"]
                ))
            overall = stats["overall"]
            print("  %-26s %5d %9.3f %9.3f %9.3f %7.3f" % (
                "OVERALL", overall["n"], overall["recall@1"], overall["recall@3"],
                overall["recall@5"], overall["mrr"]
            ))


if __name__ == "__main__":
    sys.exit(main())
