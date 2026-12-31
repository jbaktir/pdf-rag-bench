"""Question-to-gold linkage checks."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import pdfbench_lib as lib

ALLOWED_TYPES = {"lookup", "two_document_multi_hop", "rule_or_definition", "table_or_number", "comparing_sections"}


class TestQuestions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chunks = lib.load_chunks()
        cls.questions = lib.load_questions()
        cls.chunk_map = {chunk["chunk_id"]: chunk for chunk in cls.chunks}
        cls.manifest = lib.load_manifest()
        cls.doc_ids = {doc["id"] for doc in cls.manifest["documents"] if doc["redistribution"] == "allowed"}

    def test_chunk_ids_unique(self):
        self.assertEqual(len(self.chunk_map), len(self.chunks))

    def test_question_count_and_ids(self):
        self.assertEqual(len(self.questions), 300)
        ids = [q["question_id"] for q in self.questions]
        self.assertEqual(len(set(ids)), 300)

    def test_labels_and_ground_truth_link(self):
        for question in self.questions:
            self.assertTrue(question["labels"], question["question_id"])
            self.assertIn(question["type"], ALLOWED_TYPES, question["question_id"])
            self.assertTrue(question.get("use_case"), question["question_id"])
            self.assertTrue(question.get("ground_truth"), question["question_id"])
            expected = []
            for label_id in question["labels"]:
                self.assertIn(label_id, self.chunk_map, "%s -> %s" % (question["question_id"], label_id))
                chunk = self.chunk_map[label_id]
                self.assertEqual(chunk["doc_id"], label_id.split("#")[0])
                self.assertIn(chunk["doc_id"], self.doc_ids)
                expected.append(chunk["ground_truth"])
            joined = expected[0] if len(expected) == 1 else " || ".join(expected)
            self.assertEqual(question["ground_truth"], joined)

    def test_chunk_pages_within_kept_pages(self):
        docs = {doc["id"]: doc for doc in self.manifest["documents"]}
        for chunk in self.chunks:
            doc = docs[chunk["doc_id"]]
            self.assertGreaterEqual(chunk["page_start"], 1)
            self.assertLessEqual(chunk["page_end"], doc["page_count"], chunk["chunk_id"])


if __name__ == "__main__":
    unittest.main()
