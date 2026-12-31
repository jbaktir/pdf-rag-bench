#!/usr/bin/env python3
"""Build chunker data files under chunks/.

Chunkers:
  deterministic_paragraph  - deterministic paragraph-window chunker (pdfbench_lib)
  fixed_token_512_overlap15 - fixed 512-token windows with 15% overlap (76 tokens)
  llm-qwen4                - LLM chunks copied as data from tinyrag/eval/pdf-domains/chunks
                             (script --llm-source points at that folder; never reruns the model)

All chunkers use the same 10-page / 5000-character first-pass window and the same
char offsets into the marked page text, so hit scoring works across chunkers.
"""

import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import pdfbench_lib as lib

WINDOW_TOKENS = 512
OVERLAP_FRACTION = 0.15
TOKEN_RE = re.compile(r"\S+")


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")


def build_deterministic(manifest):
    rows = []
    for doc in manifest["documents"]:
        if doc.get("redistribution") == "not_redistributed":
            continue
        rows.extend(lib.chunk_document(doc, os.path.join(ROOT, doc["path"])))
    return rows


def fixed_window_chunks(doc, text_record, window_tokens=WINDOW_TOKENS, overlap=OVERLAP_FRACTION):
    markers = text_record["page_markers"]
    _blocks, window, _limit = lib.build_blocks(text_record)
    tokens = [(m.start(), m.end()) for m in TOKEN_RE.finditer(window)]
    if not tokens:
        return []
    step = max(1, int(round(window_tokens * (1.0 - overlap))))
    chunks = []
    index = 0
    start = 0
    while start < len(tokens):
        end = min(start + window_tokens, len(tokens))
        char_start = tokens[start][0]
        char_end = tokens[end - 1][1]
        raw = window[char_start:char_end]
        text = re.sub(r"\[\[PAGE \d+\]\]\n?", "", raw).strip()
        chunks.append({
            "chunk_id": "%s#%04d" % (doc["id"], index),
            "id": "%s#%04d" % (doc["id"], index),
            "doc_id": doc["id"],
            "use_case": doc["use_case"],
            "index": index,
            "title": doc["title"],
            "page_start": lib.page_for_offset(markers, char_start),
            "page_end": lib.page_for_offset(markers, max(char_start, char_end - 1)),
            "char_start": char_start,
            "char_end": char_end,
            "text": text,
            "ground_truth": lib.extractive_ground_truth(text),
            "chunker": "fixed_token_512_overlap15",
            "token_start": start,
            "token_end": end,
        })
        index += 1
        if end >= len(tokens):
            break
        start += step
    return chunks


def build_fixed(manifest):
    rows = []
    for doc in manifest["documents"]:
        if doc.get("redistribution") == "not_redistributed":
            continue
        record = lib.pdf_text_record(os.path.join(ROOT, doc["path"]))
        rows.extend(fixed_window_chunks(doc, record))
    return rows


def build_llm(llm_source):
    rows = []
    for path in sorted(glob.glob(os.path.join(llm_source, "*", "*.jsonl"))):
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                if not str(row.get("chunker", "")).startswith("llm:"):
                    continue
                row["chunker"] = "llm-qwen4"
                row["source_chunker"] = "llm:local_qwen4"
                rows.append(row)
    rows.sort(key=lambda r: r["chunk_id"])
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", default=os.path.join(ROOT, "chunks"))
    parser.add_argument("--llm-source", default="", help="path to tinyrag eval/pdf-domains/chunks")
    parser.add_argument("--skip-llm", action="store_true")
    args = parser.parse_args()

    manifest = lib.load_manifest()
    det = build_deterministic(manifest)
    write_jsonl(os.path.join(args.out_dir, "deterministic_paragraph.jsonl"), det)
    print("deterministic_paragraph: %d chunks" % len(det))

    fixed = build_fixed(manifest)
    write_jsonl(os.path.join(args.out_dir, "fixed_token_512_overlap15.jsonl"), fixed)
    print("fixed_token_512_overlap15: %d chunks" % len(fixed))

    if args.llm_source and not args.skip_llm:
        llm = build_llm(args.llm_source)
        write_jsonl(os.path.join(args.out_dir, "llm-qwen4.jsonl"), llm)
        print("llm-qwen4: %d chunks" % len(llm))
    return 0


if __name__ == "__main__":
    sys.exit(main())
