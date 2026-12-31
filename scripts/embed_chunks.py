#!/usr/bin/env python3
"""Embed every chunk of every chunker, offline, and store float16 vectors as data.

Models (see MODELS):
  bge-small-en-v1.5         Hugging Face BAAI/bge-small-en-v1.5 (small, fast, 384d)
  nomic-embed-text-v2-moe   box Infinity embedding service (OpenAI-compatible, 768d)
  bge-large-en-v1.5         Hugging Face BAAI/bge-large-en-v1.5 (large, 1024d)

Outputs embeddings/<chunker>/<model>.f32.npy (float16 array, L2-normalised rows)
and embeddings/<chunker>/<model>.json (sidecar: model, dimension, revision,
chunk id order, size, time, sha256).

Needs either sentence-transformers (Hugging Face models) or an OpenAI-compatible
embedding endpoint from EMBED_BASE_URL (+ LLM_API_KEY / EMBED_API_KEY).
"""

import argparse
import datetime
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import pdfbench_lib as lib

CHUNKERS = ["deterministic_paragraph", "fixed_token_512_overlap15", "llm-qwen4"]

MODELS = {
    "bge-small-en-v1.5": {
        "kind": "hf",
        "model_id": "BAAI/bge-small-en-v1.5",
        "query_prefix": "Represent this sentence for searching relevant passages: ",
    },
    "nomic-embed-text-v2-moe": {
        "kind": "openai",
        "model_id": "nomic-ai/nomic-embed-text-v2-moe",
        "query_prefix": "",
    },
    "bge-large-en-v1.5": {
        "kind": "hf",
        "model_id": "BAAI/bge-large-en-v1.5",
        "query_prefix": "Represent this sentence for searching relevant passages: ",
    },
}


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


class Embedder:
    def __init__(self, slug, device="cpu"):
        self.slug = slug
        self.config = MODELS[slug]
        self.revision = "unknown"
        self._model = None
        if self.config["kind"] == "hf":
            from huggingface_hub import HfApi
            import sentence_transformers

            self._api = HfApi()
            self.revision = self._api.model_info(self.config["model_id"]).sha
            self._model = sentence_transformers.SentenceTransformer(
                self.config["model_id"], device=device
            )
        else:
            base = os.environ.get("EMBED_BASE_URL", "").rstrip("/")
            if not base:
                raise RuntimeError("EMBED_BASE_URL is not set for model " + slug)
            self.base_url = base
            self.api_key = os.environ.get("EMBED_API_KEY") or os.environ.get("LLM_API_KEY") or ""
            self.revision = "box-infinity-service"

    def embed(self, texts, batch_size=64):
        import numpy as np

        if self.config["kind"] == "hf":
            vectors = self._model.encode(
                texts, batch_size=batch_size, normalize_embeddings=True,
                convert_to_numpy=True, show_progress_bar=False,
            )
            return np.asarray(vectors, dtype=np.float32)
        import urllib.request

        out = []
        for start in range(0, len(texts), batch_size):
            batch = texts[start:start + batch_size]
            payload = json.dumps({"model": self.config["model_id"], "input": batch}).encode("utf-8")
            headers = {"Content-Type": "application/json", "Accept": "application/json"}
            if self.api_key:
                headers["Authorization"] = "Bearer " + self.api_key
            request = urllib.request.Request(self.base_url + "/embeddings", data=payload, headers=headers)
            with urllib.request.urlopen(request, timeout=300) as response:
                data = json.loads(response.read().decode("utf-8"))
            items = sorted(data["data"], key=lambda item: item["index"])
            out.extend(item["embedding"] for item in items)
        vectors = np.asarray(out, dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return vectors / norms

    def embed_queries(self, questions, batch_size=64):
        prefix = self.config.get("query_prefix", "")
        texts = [prefix + q["question"] for q in questions]
        return self.embed(texts, batch_size=batch_size)


def embed_chunker(chunker, model_slugs, out_dir, device="cpu", only_missing=False):
    rows = lib.read_jsonl(os.path.join(ROOT, "chunks", chunker + ".jsonl"))
    chunk_ids = [row["chunk_id"] for row in rows]
    texts = [row["text"] for row in rows]
    for slug in model_slugs:
        target_dir = os.path.join(out_dir, chunker)
        os.makedirs(target_dir, exist_ok=True)
        npy_path = os.path.join(target_dir, slug + ".f32.npy")
        json_path = os.path.join(target_dir, slug + ".json")
        if only_missing and os.path.exists(npy_path) and os.path.exists(json_path):
            print("skip existing: %s/%s" % (chunker, slug))
            continue
        print("embed: %s x %s (%d chunks)" % (chunker, slug, len(texts)), flush=True)
        started = time.perf_counter()
        embedder = Embedder(slug, device=device)
        vectors = embedder.embed(texts)
        elapsed = time.perf_counter() - started
        import numpy as np

        # L2-normalise in float32, then store float16.
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        vectors = (vectors / norms).astype(np.float16)
        np.save(npy_path, vectors)
        sidecar = {
            "model": slug,
            "model_id": embedder.config["model_id"],
            "dimension": int(vectors.shape[1]),
            "n_chunks": int(vectors.shape[0]),
            "revision": embedder.revision,
            "dtype": "float16",
            "normalized": True,
            "chunker": chunker,
            "chunk_ids": chunk_ids,
            "embedding_seconds": round(elapsed, 2),
            "file_bytes": os.path.getsize(npy_path),
            "sha256": sha256_file(npy_path),
            "query_prefix": embedder.config.get("query_prefix", ""),
            "created": datetime.date.today().isoformat(),
            "note": "float16 precision loss: vectors are normalised in float32 then cast to float16.",
        }
        with open(json_path, "w", encoding="utf-8") as handle:
            json.dump(sidecar, handle, indent=2, sort_keys=True, ensure_ascii=False)
            handle.write("\n")
        print("  done in %.2fs, shape %s, %.1f KB" % (
            elapsed, tuple(vectors.shape), os.path.getsize(npy_path) / 1024.0
        ), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chunkers", default=",".join(CHUNKERS))
    parser.add_argument("--models", default=",".join(MODELS.keys()))
    parser.add_argument("--out-dir", default=os.path.join(ROOT, "embeddings"))
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--only-missing", action="store_true")
    args = parser.parse_args()
    for chunker in [x for x in args.chunkers.split(",") if x]:
        embed_chunker(chunker, [x for x in args.models.split(",") if x],
                      args.out_dir, device=args.device, only_missing=args.only_missing)
    return 0


if __name__ == "__main__":
    sys.exit(main())
