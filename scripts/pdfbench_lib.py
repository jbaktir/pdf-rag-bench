"""Shared helpers for pdf-rag-bench (standard library only)."""

import hashlib
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
MANIFEST_PATH = os.path.join(ROOT, "manifest.json")
CHUNKS_PATH = os.path.join(ROOT, "chunks.jsonl")
QUESTIONS_PATH = os.path.join(ROOT, "questions.jsonl")

MAX_PAGES_PER_DOC = 10
MAX_DOC_CHARS = 5000
MAX_CHUNK_CHARS = 950


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def load_manifest(path=None):
    with open(path or MANIFEST_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


def save_manifest(manifest, path=None):
    target = path or MANIFEST_PATH
    tmp = target + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True, ensure_ascii=False)
        handle.write("\n")
    os.replace(tmp, target)


def manifest_round_trip(manifest, path):
    """Write a manifest to path and read it back."""
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True, ensure_ascii=False)
        handle.write("\n")
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def read_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_chunks(path=None):
    return read_jsonl(path or CHUNKS_PATH)


def load_questions(path=None):
    return read_jsonl(path or QUESTIONS_PATH)


def normalize_ws(text):
    return re.sub(r"\s+", " ", text or "").strip().lower()


def text_overlap(a_start, a_end, b_start, b_end):
    return max(0, min(a_end, b_end) - max(a_start, b_start))


def retrieved_hits_label(retrieved, label):
    """Hit rule: same doc and (char span overlap OR ground truth in retrieved text)."""
    if retrieved.get("doc_id") != label.get("doc_id"):
        return False
    overlap = text_overlap(
        int(retrieved.get("char_start", 0)),
        int(retrieved.get("char_end", 0)),
        int(label.get("char_start", 0)),
        int(label.get("char_end", 0)),
    )
    if overlap > 0:
        return True
    ground_truth = normalize_ws(label.get("ground_truth", ""))
    if len(ground_truth) >= 20 and ground_truth in normalize_ws(retrieved.get("text", "")):
        return True
    return False


def find_first_hit_rank(ranked_chunks, labels):
    """Return (rank, per_label_ranks). A question needs all labels hit."""
    per_label = []
    for label in labels:
        rank = 0
        for position, chunk in enumerate(ranked_chunks, start=1):
            if retrieved_hits_label(chunk, label):
                rank = position
                break
        per_label.append(rank)
    if not per_label or any(rank == 0 for rank in per_label):
        return 0, per_label
    return max(per_label), per_label


def recall_at(ranks, k):
    if not ranks:
        return 0.0
    return sum(1 for rank in ranks if rank and rank <= k) / float(len(ranks))


def mrr(ranks):
    if not ranks:
        return 0.0
    return sum((1.0 / rank) for rank in ranks if rank and rank > 0) / float(len(ranks))


def summarize_ranks(ranks, miss_rank):
    return {
        "n": len(ranks),
        "recall@1": round(recall_at(ranks, 1), 4),
        "recall@3": round(recall_at(ranks, 3), 4),
        "recall@5": round(recall_at(ranks, 5), 4),
        "mrr": round(mrr(ranks), 4),
        "mean_first_rank": round(
            sum(rank if rank > 0 else miss_rank for rank in ranks) / float(len(ranks)), 4
        ) if ranks else 0.0,
    }


# ---- PDF text extraction and deterministic paragraph chunking ----

def extract_pages(pdf_path):
    result = subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", pdf_path, "-"],
        capture_output=True,
        timeout=600,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "pdftotext failed for %s: %s"
            % (pdf_path, result.stderr.decode("utf-8", "replace")[:200])
        )
    raw = result.stdout.decode("utf-8", "replace")
    pages = raw.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return pages


def build_marked_text(pages):
    parts = []
    markers = []
    cursor = 0
    for index, text in enumerate(pages):
        marker = "[[PAGE %d]]\n" % (index + 1)
        markers.append({"page": index + 1, "marker_start": cursor, "text_start": cursor + len(marker)})
        parts.append(marker)
        parts.append(text)
        cursor += len(marker) + len(text)
        if not text.endswith("\n"):
            parts.append("\n")
            cursor += 1
    return "".join(parts), markers


def pdf_text_record(pdf_path):
    pages = extract_pages(pdf_path)
    marked, markers = build_marked_text(pages)
    return {"text": marked, "page_markers": markers}


HEADING_RE = re.compile(
    r"^(?:(?:chapter|section|part|article|appendix|schedule|exhibit)\b|"
    r"\d+(?:\.\d+)*\.?\s+[A-Z]|[A-Z][A-Z0-9 ,&/()'.-]{5,}$)"
)


def is_heading(text):
    line = " ".join((text or "").split())
    if not line or len(line) > 110:
        return False
    if line.endswith((".", ";", ",")):
        return False
    return bool(HEADING_RE.match(line))


def page_for_offset(markers, offset):
    page = 1
    for item in markers:
        if item["marker_start"] <= offset:
            page = item["page"]
        else:
            break
    return page


def build_blocks(text_record, max_pages=MAX_PAGES_PER_DOC, max_chars=MAX_DOC_CHARS):
    text = text_record["text"]
    markers = text_record["page_markers"]
    page_limit_marker = None
    for item in markers:
        if item["page"] > max_pages:
            page_limit_marker = item["marker_start"]
            break
    limit = len(text)
    if page_limit_marker is not None:
        limit = min(limit, page_limit_marker)
    if limit > max_chars:
        cut = text.rfind("\n\n", 0, min(limit, max_chars))
        if cut < max_chars * 0.5:
            cut = text.rfind("\n", 0, min(limit, max_chars))
        limit = cut if cut > 0 else min(limit, max_chars)
    window = text[:limit]
    blocks = []
    heading = ""
    for match in re.finditer(r"[^\n](?:.*?)(?=\n\s*\n|\Z)", window, flags=re.S):
        raw = match.group(0)
        start = match.start()
        end = match.end()
        stripped = raw.strip()
        if not stripped:
            continue
        start += len(raw) - len(raw.lstrip())
        end = start + len(stripped)
        if is_heading(stripped) and len(stripped) < 110:
            heading = " ".join(stripped.split())
            continue
        blocks.append({
            "text": stripped,
            "char_start": start,
            "char_end": end,
            "page_start": page_for_offset(markers, start),
            "page_end": page_for_offset(markers, max(start, end - 1)),
            "heading": heading,
        })
    cooked = []
    carry = None
    for block in blocks:
        if len(block["text"]) < 120 and carry is not None:
            carry["text"] = carry["text"] + "\n\n" + block["text"]
            carry["char_end"] = block["char_end"]
            carry["page_end"] = block["page_end"]
            if len(carry["text"]) > 700:
                cooked.append(carry)
                carry = None
            continue
        if carry is not None:
            cooked.append(carry)
            carry = None
        if len(block["text"]) > 1600:
            pieces = re.split(r"(?<=[.!?])\s+", block["text"])
            current = ""
            cursor = block["char_start"]
            for sentence in pieces:
                candidate = (current + " " + sentence).strip()
                if current and len(candidate) > 900:
                    piece = dict(block)
                    piece["text"] = current
                    piece["char_start"] = cursor
                    p_end = cursor + len(current)
                    piece["char_end"] = min(p_end, block["char_end"])
                    piece["page_end"] = page_for_offset(markers, max(piece["char_start"], piece["char_end"] - 1))
                    cooked.append(piece)
                    cursor = piece["char_end"]
                    current = sentence
                else:
                    current = candidate
            if current:
                piece = dict(block)
                piece["text"] = current
                piece["char_start"] = cursor
                piece["char_end"] = block["char_end"]
                piece["page_end"] = block["page_end"]
                cooked.append(piece)
        else:
            cooked.append(block)
        carry = None
    if carry is not None:
        cooked.append(carry)
    return cooked, window, limit


def extractive_ground_truth(text):
    cleaned = re.sub(r"\[\[PAGE \d+\]\]", " ", text or "")
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(cleaned.split()))
    picked = []
    total = 0
    for sentence in sentences:
        if len(sentence) < 25:
            continue
        picked.append(sentence)
        total += len(sentence)
        if len(picked) >= 2 or total >= 200:
            break
    if not picked:
        picked = [" ".join(text.split())[:180]]
    return " ".join(picked)[:320]


def deterministic_chunks(doc, blocks, start_index=0):
    """Deterministic paragraph-window chunker (same rules as the tinyrag fallback)."""

    def make_chunk(index, selected, heading):
        text = "\n\n".join(block["text"] for block in selected).strip()
        text = re.sub(r"\[\[PAGE \d+\]\]\n?", "", text).strip()
        return {
            "id": "%s#%04d" % (doc["id"], index),
            "chunk_id": "%s#%04d" % (doc["id"], index),
            "doc_id": doc["id"],
            "use_case": doc["use_case"],
            "index": index,
            "title": doc["title"],
            "heading": heading or selected[0].get("heading") or doc["title"],
            "text": text,
            "ground_truth": extractive_ground_truth(text),
            "chunker": "deterministic_paragraph",
            "page_start": selected[0]["page_start"],
            "page_end": selected[-1]["page_end"],
            "char_start": selected[0]["char_start"],
            "char_end": selected[-1]["char_end"],
        }

    chunks = []
    index = start_index
    current = []
    current_len = 0
    current_heading = ""

    def flush():
        nonlocal current, current_len, index
        if not current:
            return
        chunks.append(make_chunk(index, current, current_heading))
        index += 1
        current = []
        current_len = 0

    for block in blocks:
        if current and block.get("heading") and block["heading"] != current_heading:
            flush()
        if current and current_len + len(block["text"]) + 2 > MAX_CHUNK_CHARS:
            flush()
        if not current:
            current_heading = block.get("heading") or ""
        current.append(block)
        current_len += len(block["text"]) + 2
    flush()
    return chunks


def chunk_document(doc, pdf_path):
    """Extract text from one PDF and return deterministic chunks."""
    record = pdf_text_record(pdf_path)
    blocks, _window, _limit = build_blocks(record)
    return deterministic_chunks(doc, blocks)


# ---- Tiny BM25 (Okapi) ----

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_RE.findall((text or "").lower())


class BM25:
    def __init__(self, documents, tokenizer=tokenize, k1=1.5, b=0.75):
        self.docs = [tokenizer(text) for text in documents]
        self.k1 = k1
        self.b = b
        self.doc_count = len(self.docs)
        self.avg_len = (
            sum(len(doc) for doc in self.docs) / float(self.doc_count)
            if self.doc_count else 0.0
        )
        self.tf = []
        self.df = {}
        for tokens in self.docs:
            counts = {}
            for token in tokens:
                counts[token] = counts.get(token, 0) + 1
                self.df[token] = self.df.get(token, 0) + 1
            self.tf.append(counts)
        self.idf = {
            token: __import__("math").log(1.0 + (self.doc_count - count + 0.5) / (count + 0.5))
            for token, count in self.df.items()
        }

    def scores(self, query):
        tokens = tokenize(query)
        out = []
        for index, counts in enumerate(self.tf):
            length = len(self.docs[index])
            score = 0.0
            for token in tokens:
                freq = counts.get(token)
                if not freq:
                    continue
                denom = freq + self.k1 * (1.0 - self.b + self.b * length / (self.avg_len or 1.0))
                score += self.idf.get(token, 0.0) * (freq * (self.k1 + 1.0)) / denom
            out.append(score)
        return out

    def top_k(self, query, k=5):
        scores = self.scores(query)
        order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
        return [index for index in order[:k] if scores[index] > 0]
