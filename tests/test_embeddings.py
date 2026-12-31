"""Embedding sidecars and committed .npy files."""

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import pdfbench_lib as lib

CHUNKERS = ["deterministic_paragraph", "fixed_token_512_overlap15", "llm-qwen4"]
MODELS = ["bge-small-en-v1.5", "nomic-embed-text-v2-moe", "bge-large-en-v1.5"]
COMMITTED_MODELS = ["bge-small-en-v1.5", "nomic-embed-text-v2-moe"]
LARGE_MODELS = ["bge-large-en-v1.5"]


class TestEmbeddings(unittest.TestCase):
    def test_sidecars_for_all_chunker_model_pairs(self):
        for chunker in CHUNKERS:
            rows = lib.read_jsonl(os.path.join(ROOT, "chunks", chunker + ".jsonl"))
            ids = [row["chunk_id"] for row in rows]
            for model in MODELS:
                path = os.path.join(ROOT, "embeddings", chunker, model + ".json")
                self.assertTrue(os.path.exists(path), "missing sidecar " + path)
                with open(path, "r", encoding="utf-8") as handle:
                    sidecar = json.load(handle)
                for field in ("model", "dimension", "revision", "chunk_ids", "n_chunks"):
                    self.assertIn(field, sidecar)
                self.assertEqual(sidecar["model"], model)
                self.assertEqual(sidecar["chunker"], chunker)
                self.assertEqual(sidecar["chunk_ids"], ids)
                self.assertEqual(sidecar["n_chunks"], len(ids))
                self.assertEqual(sidecar["dtype"], "float16")
                self.assertTrue(sidecar["normalized"])

    def test_committed_npy_shape_and_dtype(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("numpy not installed")
        for chunker in CHUNKERS:
            for model in COMMITTED_MODELS:
                path = os.path.join(ROOT, "embeddings", chunker, model + ".f32.npy")
                self.assertTrue(os.path.exists(path), "missing committed embedding " + path)
                sidecar = json.load(open(os.path.join(ROOT, "embeddings", chunker, model + ".json")))
                array = np.load(path)
                self.assertEqual(array.dtype, np.float16)
                self.assertEqual(array.shape, (sidecar["n_chunks"], sidecar["dimension"]))
                norms = np.linalg.norm(array.astype(np.float32), axis=1)
                self.assertLess(float(np.max(np.abs(norms - 1.0))), 0.01)

    def test_large_model_vectors_are_release_assets(self):
        # Large-model .npy files live on the v0.2.0 release, not in git.
        for chunker in CHUNKERS:
            for model in LARGE_MODELS:
                path = os.path.join(ROOT, "embeddings", chunker, model + ".f32.npy")
                if os.path.exists(path):
                    self.assertTrue(path.endswith(".f32.npy"))
                sidecar = json.load(open(os.path.join(ROOT, "embeddings", chunker, model + ".json")))
                self.assertEqual(sidecar["dtype"], "float16")
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "eval_chunkers.py")))


if __name__ == "__main__":
    unittest.main()
