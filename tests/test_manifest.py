"""Manifest round-trip and field checks."""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "scripts")))

import pdfbench_lib as lib

REQUIRED_FIELDS = [
    "id", "use_case", "title", "publisher", "url", "pages_kept", "page_count",
    "sha256", "license", "redistribution", "fetch_date", "path",
]


class TestManifest(unittest.TestCase):
    def test_round_trip(self):
        sample = {
            "corpus": "test",
            "document_count": 1,
            "total_bytes": 123,
            "documents": [{
                "id": "tax_guidance__demo",
                "use_case": "tax_guidance",
                "title": "Demo",
                "publisher": "Test Publisher",
                "url": "https://example.org/demo.pdf",
                "license": "Public domain (U.S. Government work)",
                "redistribution": "allowed",
                "pages_kept": "1-2",
                "page_count": 2,
                "sha256": "a" * 64,
                "fetch_date": "2026-12-31",
                "path": "docs/tax_guidance/demo.pdf",
            }],
        }
        with tempfile.TemporaryDirectory() as tmp:
            loaded = lib.manifest_round_trip(sample, os.path.join(tmp, "manifest.json"))
        self.assertEqual(loaded, sample)

    def test_repo_manifest_fields(self):
        manifest = lib.load_manifest()
        self.assertEqual(manifest["document_count"], len(manifest["documents"]))
        self.assertGreaterEqual(len(manifest["documents"]), 1)
        seen = set()
        for doc in manifest["documents"]:
            for field in REQUIRED_FIELDS:
                self.assertIn(field, doc, "%s missing %s" % (doc.get("id"), field))
            self.assertNotIn(doc["id"], seen)
            seen.add(doc["id"])
            self.assertLessEqual(doc["page_count"], 10)
            self.assertIn(doc["redistribution"], ("allowed", "not_redistributed"))
            if doc["redistribution"] == "allowed":
                self.assertTrue(doc["redistribution_basis"])
            else:
                self.assertIsNone(doc.get("path"))


if __name__ == "__main__":
    unittest.main()
