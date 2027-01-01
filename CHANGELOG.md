# Changelog

## Unreleased

- README "Related repos" section linking chunk-graph and tinyrag.

## v0.2.0 — 2026-12-31

- Chunk data under `chunks/`: `deterministic_paragraph` (184), `fixed_token_512_overlap15` (41), `llm-qwen4` (136 LLM chunks copied as data).
- Embeddings under `embeddings/<chunker>/`: float16 `.f32.npy` + JSON sidecar for `bge-small-en-v1.5`, `nomic-embed-text-v2-moe`, `bge-large-en-v1.5`. Small and mid committed; large attached to the `v0.2.0` release.
- `scripts/build_chunkers.py`, `scripts/embed_chunks.py`, `scripts/eval_chunkers.py`: chunker data builder, offline embedder, and BM25 / dense / hybrid (0.5 and best simple weight) evaluation per use case and overall.
- `RESULTS.md` and README: chunker x retriever tables, size on disk, embedding times, weak spots kept visible; README "Related work" section.
- `scripts/fetch_full.py` tested live on one document (`tax_guidance__irs_pub501`): 1,553,735 bytes, sha256 matched, 31 pages.
- New tests for chunker files and embedding sidecars/arrays; gate stays green.

## v0.1.0 — 2026-12-31

- First public release: 32 trimmed PDF excerpts from 11 use cases + cross-domain, 300 questions, 162 gold chunks, manifest with per-document licence and sha256.
- Scripts: `fetch_full.py` (full official PDFs), `baseline_bm25.py` (deterministic paragraph chunker + BM25), `gate.py` (tests + 5-question dry run).
- Tests mirror file names: manifest, PDF sha256/text, question-to-gold linkage, tiny-fixture metrics.
- Reports tinyrag numbers from 2026-12-31 (qwen4) and the plain BM25 baseline.
