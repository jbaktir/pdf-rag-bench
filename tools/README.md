# Add your tool's score

Two ways to contribute:

1. Add a row to the table in `README.md`, or
2. Add a small JSON file here, e.g. `tools/mytool.json`:

```json
{
  "tool": "my-rag",
  "date": "2026-12-31",
  "recall@1": 0.0,
  "recall@3": 0.0,
  "recall@5": 0.0,
  "mrr": 0.0,
  "notes": "chunker, embedding model, top k, anything a reader must know"
}
```

`tools/chunker_results.json` holds the full v0.2.0 chunker x retriever metrics (per use case and overall).

Say how you chunked the PDFs and which model or retriever you used. Keep every question in the score. Do not edit `questions.jsonl` or `chunks.jsonl` to fit your tool.
