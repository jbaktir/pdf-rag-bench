#!/usr/bin/env python3
"""Download the full official PDFs listed in manifest.json.

Writes full_pdfs/<use_case>/<name>.pdf. Polite: browser user agent, SEC user
agent with contact for sec.gov, one request per document, 0.7 s between
requests, 3 retries. Re-runnable: skips files whose sha256 matches the
original_sha256 in manifest.json. Official PDFs can change after the fetch date
(IRS and CMS update yearly), so a hash mismatch prints a warning and is kept.
"""

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import pdfbench_lib as lib

BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
SEC_UA = "pdf-rag-bench/0.1 (https://github.com/jbaktir/pdf-rag-bench; contact: jbaktir@users.noreply.github.com)"
RETRIES = 3
RATE_LIMIT_SECONDS = 0.7


def user_agent_for(url):
    if "sec.gov" in url:
        return SEC_UA
    return BROWSER_UA


def download(url, target):
    agent = user_agent_for(url)
    last_error = None
    for attempt in range(RETRIES):
        request = urllib.request.Request(
            url, headers={"User-Agent": agent, "Accept": "application/pdf,*/*"}
        )
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = response.read()
            if not data.startswith(b"%PDF"):
                raise RuntimeError("response is not a PDF (%d bytes)" % len(data))
            with open(target, "wb") as handle:
                handle.write(data)
            return len(data)
        except Exception as error:
            last_error = error
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError("download failed for %s: %s" % (url, last_error))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=os.path.join(ROOT, "full_pdfs"))
    parser.add_argument("--only", default="", help="comma-separated document ids")
    args = parser.parse_args()

    manifest = lib.load_manifest()
    only = set(x.strip() for x in args.only.split(",") if x.strip())
    downloaded = skipped = 0
    for doc in manifest["documents"]:
        if only and doc["id"] not in only:
            continue
        target = os.path.join(args.out, doc["use_case"], doc["name"] + ".pdf")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if os.path.exists(target):
            current = lib.sha256_file(target)
            if current == doc.get("original_sha256"):
                print("skip (sha match): %s" % doc["id"])
                skipped += 1
                continue
        print("fetch: %s <- %s" % (doc["id"], doc["url"]), flush=True)
        size = download(doc["url"], target)
        time.sleep(RATE_LIMIT_SECONDS)
        downloaded += 1
        current = lib.sha256_file(target)
        expected = doc.get("original_sha256")
        if expected and current != expected:
            print("  WARNING: full PDF changed since %s (sha %s != %s)" % (
                doc.get("fetch_date"), current[:12], expected[:12]))
        print("  ok: %d bytes, sha %s" % (size, current[:12]))
    print("done: downloaded %d, skipped %d, output %s" % (downloaded, skipped, args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
