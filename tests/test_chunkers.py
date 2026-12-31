"""Chunker data files under chunks/."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import pdfbench_lib as lib

CHUNKERS = ["deterministic_paragraph", "fixed_token_512_overlap15", "llm-qwen4"]
REQUIRED = ["chunk_id", "doc_id", "use_case", "page_start", "page_end", "char_start", "char_end", "text", "chunker"]


class TestChunkers(unittest.TestCase):
    def test_three_chunker_files(self):
        manifest = lib.load_manifest()
        docs = {doc["id"]: doc for doc in manifest["documents"]}
        for chunker in CHUNKERS:
            path = os.path.join(ROOT, "chunks", chunker + ".jsonl")
            self.assertTrue(os.path.exists(path), "missing chunks/" + chunker + ".jsonl")
            rows = lib.read_jsonl(path)
            self.assertGreater(len(rows), 0)
            ids = set()
            for row in rows:
                for field in REQUIRED:
                    self.assertIn(field, row, "%s missing %s" % (chunker, field))
                self.assertEqual(row["chunker"], chunker)
                self.assertNotIn(row["chunk_id"], ids, "duplicate id in " + chunker)
                ids.add(row["chunk_id"])
                doc = docs[row["doc_id"]]
                self.assertGreaterEqual(row["page_start"], 1)
                self.assertLessEqual(row["page_end"], doc["page_count"], row["chunk_id"])
                self.assertLessEqual(row["char_start"], row["char_end"])
                self.assertIsInstance(row["text"], str)
                if chunker != "llm-qwen4":
                    self.assertTrue(row["text"].strip())
                else:
                    # One copied LLM chunk (osha_hazard_communication#0000) has empty text
                    # in the source data; its chunk id is still a gold label.
                    empty = [r["chunk_id"] for r in rows if not r["text"].strip()]
                    self.assertEqual(empty, ["workplace_safety__osha_hazard_communication#0000"])

    def test_gold_questions_link_to_llm_chunker_spans(self):
        # Every gold label in questions.jsonl must have a matching chunk in chunks.jsonl (gold set).
        gold = {chunk["chunk_id"]: chunk for chunk in lib.load_chunks()}
        for question in lib.load_questions():
            for label in question["labels"]:
                self.assertIn(label, gold)
        # llm-qwen4 preserves the LLM chunk ids from the gold set.
        llm = {chunk["chunk_id"]: chunk for chunk in lib.read_jsonl(os.path.join(ROOT, "chunks", "llm-qwen4.jsonl"))}
        self.assertGreater(len(llm), 100)
        for chunk_id in llm:
            self.assertIn(chunk_id, gold)


if __name__ == "__main__":
    unittest.main()
