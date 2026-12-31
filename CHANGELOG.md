# Changelog

## Unreleased

- Nothing yet.

## v0.1.0 — 2026-12-31

- First public release: 32 trimmed PDF excerpts from 11 use cases + cross-domain, 300 questions, 162 gold chunks, manifest with per-document licence and sha256.
- Scripts: `fetch_full.py` (full official PDFs), `baseline_bm25.py` (deterministic paragraph chunker + BM25), `gate.py` (tests + 5-question dry run).
- Tests mirror file names: manifest, PDF sha256/text, question-to-gold linkage, tiny-fixture metrics.
- Reports tinyrag numbers from 2026-12-31 (qwen4) and the plain BM25 baseline.
