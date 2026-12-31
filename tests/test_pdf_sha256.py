"""Every kept PDF exists, matches its sha256, page count, and has selectable text."""

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import pdfbench_lib as lib


class TestPdfHashes(unittest.TestCase):
    def test_every_kept_pdf(self):
        manifest = lib.load_manifest()
        kept = [doc for doc in manifest["documents"] if doc["redistribution"] == "allowed"]
        self.assertGreater(len(kept), 0)
        for doc in kept:
            path = os.path.join(ROOT, doc["path"])
            self.assertTrue(os.path.exists(path), "missing PDF: " + doc["path"])
            self.assertEqual(lib.sha256_file(path), doc["sha256"], "sha256 mismatch: " + doc["id"])
            self.assertLessEqual(doc["page_count"], 10)
            pages = lib.extract_pages(path)
            self.assertEqual(len(pages), doc["page_count"], "page count mismatch: " + doc["id"])
            words = " ".join(pages).split()
            self.assertGreater(len(words), 20, "no selectable text: " + doc["id"])

    def test_total_size_under_25_mb(self):
        manifest = lib.load_manifest()
        self.assertLess(manifest["total_bytes"], 25 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
