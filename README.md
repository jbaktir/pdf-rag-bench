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
- `chunks.jsonl` — 162 gold chunks with text, page span, char span, heading and ground-truth sentence. Same ids as the tinyrag eval.
- `RESULTS.md` — tinyrag numbers copied from the tinyrag eval, with the weak spots left visible.
- `docs/LIMITS.md` — limits a reader must know.
- `tools/` — add your tool's score row here, or open a PR with a row in the table below.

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

## Limits

Read `docs/LIMITS.md`: trimmed excerpts, 10-page cap, first-pass question set, sources swapped or blocked, licences checked per document.

## Repo rules

- `AGENTS.md` — short rules for agents.
- `CHANGELOG.md` — release notes, Unreleased section.
- MIT licence for the code and benchmark files; PDF excerpts keep their source licence (see `manifest.json`).
