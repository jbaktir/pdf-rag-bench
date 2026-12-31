"""BM25, hit rule, chunker and metric tests on tiny synthetic fixtures."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "scripts")))

import pdfbench_lib as lib


class TestMetrics(unittest.TestCase):
    def test_ranks_and_metrics(self):
        ranks = [1, 2, 4, 0]
        stats = lib.summarize_ranks(ranks, 6)
        self.assertEqual(stats["n"], 4)
        self.assertAlmostEqual(stats["recall@1"], 0.25)
        self.assertAlmostEqual(stats["recall@3"], 0.5)
        self.assertAlmostEqual(stats["recall@5"], 0.75)
        self.assertAlmostEqual(stats["mrr"], (1.0 + 0.5 + 0.25) / 4.0, places=4)
        self.assertAlmostEqual(stats["mean_first_rank"], (1 + 2 + 4 + 6) / 4.0, places=4)

    def test_cross_domain_needs_both_labels(self):
        first = {"chunk_id": "a#0000", "doc_id": "a", "char_start": 0, "char_end": 10,
                 "text": "alpha", "ground_truth": "alpha"}
        second = {"chunk_id": "b#0000", "doc_id": "b", "char_start": 0, "char_end": 10,
                  "text": "beta", "ground_truth": "beta"}
        rank, per_label = lib.find_first_hit_rank([first, second], [first, second])
        self.assertEqual(rank, 2)
        self.assertEqual(per_label, [1, 2])
        rank, _ = lib.find_first_hit_rank([first], [first, second])
        self.assertEqual(rank, 0)


class TestHitRule(unittest.TestCase):
    def setUp(self):
        self.label = {
            "chunk_id": "tax_guidance__demo#0001",
            "doc_id": "tax_guidance__demo",
            "char_start": 100,
            "char_end": 300,
            "text": "The standard deduction for single filers is $14,600.",
            "ground_truth": "The standard deduction for single filers is $14,600.",
        }

    def test_overlap_in_same_doc_hits(self):
        retrieved = {"doc_id": "tax_guidance__demo", "char_start": 250, "char_end": 500,
                     "text": "Other text.", "ground_truth": "Other."}
        self.assertTrue(lib.retrieved_hits_label(retrieved, self.label))

    def test_contains_ground_truth_hits(self):
        retrieved = {"doc_id": "tax_guidance__demo", "char_start": 5000, "char_end": 5400,
                     "text": "Intro. The standard deduction for single filers is $14,600. More.",
                     "ground_truth": "Different."}
        self.assertTrue(lib.retrieved_hits_label(retrieved, self.label))

    def test_other_doc_or_no_overlap_misses(self):
        other = {"doc_id": "patents__demo", "char_start": 100, "char_end": 300,
                 "text": self.label["text"], "ground_truth": self.label["ground_truth"]}
        self.assertFalse(lib.retrieved_hits_label(other, self.label))
        far = {"doc_id": "tax_guidance__demo", "char_start": 1000, "char_end": 1200,
               "text": "unrelated", "ground_truth": "unrelated"}
        self.assertFalse(lib.retrieved_hits_label(far, self.label))


class TestBM25(unittest.TestCase):
    def test_ranks_relevant_doc_first(self):
        docs = [
            "standard deduction amount for single filers",
            "aircraft maintenance handbook engine inspection",
            "poverty guidelines income table",
        ]
        bm25 = lib.BM25(docs)
        top = bm25.top_k("standard deduction single filers", k=3)
        self.assertEqual(top[0], 0)
        self.assertEqual(bm25.top_k("zzzzunknown", k=3), [])


class TestDeterministicChunker(unittest.TestCase):
    def test_chunk_ids_and_page_spans(self):
        doc = {"id": "tax_guidance__demo", "use_case": "tax_guidance", "title": "Demo"}
        blocks = [
            {"text": "The standard deduction is $14,600 for single filers in 2025. " * 3,
             "char_start": 0, "char_end": 200, "page_start": 1, "page_end": 1, "heading": "Deductions"},
            {"text": "The additional standard deduction applies to taxpayers age 65 or older. " * 3,
             "char_start": 205, "char_end": 400, "page_start": 1, "page_end": 2, "heading": "Deductions"},
        ]
        chunks = lib.deterministic_chunks(doc, blocks)
        self.assertGreaterEqual(len(chunks), 1)
        for index, chunk in enumerate(chunks):
            self.assertEqual(chunk["chunk_id"], "tax_guidance__demo#%04d" % index)
            self.assertTrue(chunk["ground_truth"])
            self.assertLessEqual(chunk["page_start"], chunk["page_end"])


if __name__ == "__main__":
    unittest.main()
