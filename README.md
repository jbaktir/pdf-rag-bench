# pdf-rag-bench

**A small, honest, ready-to-run test set of 32 real open PDFs from 11 use cases, with 300 questions and gold chunks, so anyone can measure recall and MRR of their own RAG tool.**

## Start (3 lines)

```bash
git clone https://github.com/jbaktir/pdf-rag-bench && cd pdf-rag-bench
python3 scripts/baseline_bm25.py          # plain BM25 baseline, no network, needs poppler-utils (pdftotext)
python3 scripts/fetch_full.py             # optional: re-download the full official PDFs (needs network)
```

## Gate (no network)

```bash
python3 scripts/gate.py
```

Runs the Python tests (manifest, PDF sha256 + text layer, question-to-gold linkage, metrics on tiny fixtures) and a 5-question dry run of the BM25 baseline. GitHub Actions runs the same command.

## Files

- `docs/<use_case>/<name>.pdf` — trimmed test excerpts. Only the pages the questions use (at most the first 10) are kept. These are excerpts, not the full official PDFs. `manifest.json` lists the official URL, publisher, licence, pages kept, kept sha256, and the swap note when a source was replaced. Use `scripts/fetch_full.py` to pull the full official PDFs again.
- `manifest.json` — per document: id, use_case, title, publisher, url, licence + redistribution basis, pages_kept, page_count (kept), original_pages, sha256 (kept PDF), original_sha256 (full PDF), fetch date, swap fields. All 32 documents are redistributed; 0 were dropped for licence reasons (licences checked per document, see also `docs/LIMITS.md`).
- `questions.jsonl` — 300 questions with `question_id`, `use_case`, `type`, `split`, `labels` (gold chunk ids), `ground_truth` sentence.
- `chunks.jsonl` — 162 gold chunks (the mixed qwen4 set) with text, page span, char span, heading and ground-truth sentence. Same ids as the tinyrag eval.
- `chunks/<chunker>.jsonl` — publishable chunk data for three chunkers: `deterministic_paragraph.jsonl` (184 chunks), `fixed_token_512_overlap15.jsonl` (512-token windows, 15% overlap, 41 chunks), `llm-qwen4.jsonl` (136 LLM chunks copied as data from the tinyrag eval; model not rerun). Each line has chunk id, doc id, use case, page span, char span, text and chunker name.
- `embeddings/<chunker>/<model>.f32.npy` + `.json` — float16 L2-normalised chunk vectors and sidecar (model, dimension, revision, chunk id order, size, embedding time) for `bge-small-en-v1.5`, `nomic-embed-text-v2-moe` and `bge-large-en-v1.5`. Small and mid models are committed; the three `bge-large-en-v1.5` files are attached to the `v0.2.0` release to keep git light (fetch with `python3 scripts/eval_chunkers.py --fetch-large`).
- `scripts/` — `fetch_full.py`, `baseline_bm25.py`, `build_chunkers.py`, `embed_chunks.py`, `eval_chunkers.py`, `gate.py`.
- `RESULTS.md` — tinyrag numbers, weak spots, and the full chunker x retriever tables per use case and overall.
- `docs/LIMITS.md` — limits a reader must know.
- `tools/` — `chunker_results.json` (full metrics JSON) and how to add your tool's row.

## Baseline: plain BM25 + deterministic paragraph chunker

Run on 2026-12-31: 32 documents, 184 chunks, 300 questions, top k=5. No tuning. A label is hit when a retrieved chunk overlaps the gold chunk's char span or contains the ground-truth sentence (both labels needed for cross-domain questions).

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.842 | 0.947 | 0.947 | 0.886 |
| clinical_guidelines | 22 | 0.591 | 0.909 | 0.955 | 0.746 |
| legal_contracts | 25 | 0.760 | 0.920 | 0.960 | 0.843 |
| workplace_safety | 23 | 0.696 | 0.913 | 0.913 | 0.804 |
| construction_engineering | 34 | 0.824 | 0.882 | 0.912 | 0.851 |
| government_benefits | 25 | 0.840 | 0.960 | 1.000 | 0.903 |
| patents | 22 | 0.591 | 0.864 | 0.909 | 0.739 |
| technical_manuals | 38 | 0.579 | 0.895 | 0.974 | 0.728 |
| standards_rfcs | 39 | 0.641 | 0.795 | 0.897 | 0.734 |
| academic_papers | 19 | 0.632 | 0.842 | 0.842 | 0.719 |
| cross_domain | 12 | 0.000 | 0.000 | 0.083 | 0.021 |
| **OVERALL** | **300** | **0.683** | **0.860** | **0.903** | **0.773** |

## tinyrag (2026-12-31, model qwen4)

Overall: recall@1 0.603, recall@3 0.823, recall@5 0.870, MRR 0.713 (300 questions). Weak spots stay visible: **academic_papers 0.789** recall@5, **cross_domain 0.083** recall@5. These may change after the graph-on rerun. Full tables, limits and swap notes are in `RESULTS.md`.

| Tool | Date | recall@1 | recall@3 | recall@5 | MRR | Notes |
|---|---|---|---|---|---|---|
| tinyrag (qwen4 chunks, no-graph) | 2026-12-31 | 0.603 | 0.823 | 0.870 | 0.713 | vector/lexical over benchmark chunks |
| baseline BM25 + deterministic chunker | 2026-12-31 | 0.683 | 0.860 | 0.903 | 0.773 | `scripts/baseline_bm25.py` |

Add your row here or in `tools/` with a small JSON result (`tools/README.md`).

## Chunker x embedding comparison (v0.2.0, 2026-12-31)

300 questions, top k=5. Hybrid = min-max fused BM25 + dense score (`hybrid50` = 0.5/0.5; `hybridbest` = best BM25 weight from 0.1..0.9 on overall MRR). Models: bge-small-en-v1.5 (384d), nomic-embed-text-v2-moe via the box Infinity service (768d), bge-large-en-v1.5 (1024d). Vectors are float16. Embedding times are chunk embedding only (`deterministic`: 65.6s / 94.7s / 366.3s; `fixed512`: 14.0s / 22.7s / 59.4s; `llm-qwen4`: 18.9s / 57.9s / 137.3s for small / nomic / large).

| Chunker | Chunks | Retriever | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|---|
| deterministic_paragraph | 184 | bm25 | 0.683 | 0.860 | 0.903 | 0.773 |
| deterministic_paragraph | 184 | dense:bge-small-en-v1.5 | 0.617 | 0.790 | 0.847 | 0.709 |
| deterministic_paragraph | 184 | dense:nomic-embed-text-v2-moe | 0.653 | 0.817 | 0.867 | 0.736 |
| deterministic_paragraph | 184 | dense:bge-large-en-v1.5 | 0.663 | 0.843 | 0.907 | 0.761 |
| deterministic_paragraph | 184 | hybrid50:bge-small-en-v1.5 | 0.703 | 0.877 | 0.913 | 0.791 |
| deterministic_paragraph | 184 | hybrid50:nomic-embed-text-v2-moe | 0.720 | 0.870 | 0.920 | 0.799 |
| deterministic_paragraph | 184 | hybrid50:bge-large-en-v1.5 | 0.733 | 0.880 | 0.930 | 0.813 |
| deterministic_paragraph | 184 | hybridbest:bge-small-en-v1.5 | 0.707 | 0.867 | 0.910 | 0.792 |
| deterministic_paragraph | 184 | hybridbest:nomic-embed-text-v2-moe | 0.727 | 0.867 | 0.920 | 0.800 |
| deterministic_paragraph | 184 | hybridbest:bge-large-en-v1.5 (w 0.4) | 0.740 | 0.897 | 0.933 | 0.819 |
| fixed_token_512_overlap15 | 41 | bm25 | 0.447 | 0.563 | 0.647 | 0.516 |
| fixed_token_512_overlap15 | 41 | dense:bge-small-en-v1.5 | 0.700 | 0.870 | 0.890 | 0.784 |
| fixed_token_512_overlap15 | 41 | dense:nomic-embed-text-v2-moe | 0.753 | 0.873 | 0.917 | 0.819 |
| fixed_token_512_overlap15 | 41 | dense:bge-large-en-v1.5 | 0.717 | 0.897 | 0.927 | 0.810 |
| fixed_token_512_overlap15 | 41 | hybrid50:bge-small-en-v1.5 | 0.763 | 0.887 | 0.917 | 0.824 |
| fixed_token_512_overlap15 | 41 | hybrid50:nomic-embed-text-v2-moe | 0.767 | 0.867 | 0.903 | 0.820 |
| fixed_token_512_overlap15 | 41 | hybrid50:bge-large-en-v1.5 | 0.777 | 0.883 | 0.920 | 0.833 |
| fixed_token_512_overlap15 | 41 | hybridbest:bge-small-en-v1.5 | 0.800 | 0.917 | 0.940 | 0.860 |
| fixed_token_512_overlap15 | 41 | hybridbest:nomic-embed-text-v2-moe | 0.793 | 0.897 | 0.927 | 0.849 |
| fixed_token_512_overlap15 | 41 | hybridbest:bge-large-en-v1.5 (w 0.3) | 0.787 | 0.913 | 0.940 | 0.851 |
| llm-qwen4 | 136 | bm25 | 0.550 | 0.677 | 0.713 | 0.617 |
| llm-qwen4 | 136 | dense:bge-small-en-v1.5 | 0.463 | 0.627 | 0.660 | 0.545 |
| llm-qwen4 | 136 | dense:nomic-embed-text-v2-moe | 0.477 | 0.647 | 0.697 | 0.565 |
| llm-qwen4 | 136 | dense:bge-large-en-v1.5 | 0.497 | 0.677 | 0.730 | 0.588 |
| llm-qwen4 | 136 | hybrid50:bge-small-en-v1.5 | 0.567 | 0.703 | 0.730 | 0.637 |
| llm-qwen4 | 136 | hybrid50:nomic-embed-text-v2-moe | 0.550 | 0.703 | 0.733 | 0.629 |
| llm-qwen4 | 136 | hybrid50:bge-large-en-v1.5 | 0.567 | 0.700 | 0.743 | 0.639 |
| llm-qwen4 | 136 | hybridbest:bge-small-en-v1.5 | 0.577 | 0.707 | 0.733 | 0.642 |
| llm-qwen4 | 136 | hybridbest:nomic-embed-text-v2-moe | 0.553 | 0.703 | 0.733 | 0.630 |
| llm-qwen4 | 136 | hybridbest:bge-large-en-v1.5 (w 0.3) | 0.567 | 0.703 | 0.750 | 0.641 |

Full per-use-case tables for every chunker and retriever are in `RESULTS.md`. Do not hide the weak spots: plain BM25 beats dense on `deterministic_paragraph`, fixed windows are best here even though they have only 41 chunks, and `llm-qwen4` is weaker partly because 6 documents have no LLM chunk and 26 source chunks were fallback chunks not copied into that file. Dense models were run on CPU (busy box) except nomic on the local service; large-model vectors are a release asset on `v0.2.0`.

## Related repos

- [chunk-graph](https://github.com/jbaktir/chunk-graph) builds `graph.jsonl` from the benchmark chunks.
- [tinyrag](https://github.com/jbaktir/tinyrag) is the small graph RAG measured here. Its `tinyrag eval --docs DIR --gold GOLD.jsonl` scores recall@k and MRR.

The chain: chunk-graph builds `graph.jsonl`, tinyrag answers, pdf-rag-bench measures.

## Related work

- [vectara/open-rag-bench](https://github.com/vectara/open-rag-bench) — open RAG benchmark.
- [patronus-ai/financebench](https://github.com/patronus-ai/financebench) — financial question answering benchmark.
- [tobischimanski/pdfQA](https://github.com/tobischimanski/pdfQA) — PDF question answering study.
- Chunking studies: [roshan0774/rag-chunking-benchmark](https://github.com/roshan0774/rag-chunking-benchmark), [ashishdhillon](https://github.com/ashishdhillon), [Sahil-Arifi/rag-retrieval-bench](https://github.com/Sahil-Arifi/rag-retrieval-bench), [ViktorBuild/rag-chunking-benchmark](https://github.com/ViktorBuild/rag-chunking-benchmark).

What ours adds in one sentence: one small set of real PDFs with gold questions, chunks and free embeddings together, so any chunker or embedding model can be compared on the same target for free.

## Limits

Read `docs/LIMITS.md`: trimmed excerpts, 10-page cap, first-pass question set, sources swapped or blocked, licences checked per document.

## Repo rules

- `AGENTS.md` — short rules for agents.
- `CHANGELOG.md` — release notes, Unreleased section.
- MIT licence for the code and benchmark files; PDF excerpts keep their source licence (see `manifest.json`).
