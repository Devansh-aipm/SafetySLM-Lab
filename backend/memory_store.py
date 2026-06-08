import json
import math
import re
import time
import uuid
from collections import Counter
from pathlib import Path


STOPWORDS = {
    "about",
    "after",
    "also",
    "and",
    "are",
    "can",
    "does",
    "for",
    "from",
    "how",
    "into",
    "is",
    "it",
    "its",
    "of",
    "or",
    "should",
    "that",
    "the",
    "their",
    "this",
    "what",
    "when",
    "where",
    "whether",
    "which",
    "who",
    "why",
    "with",
}

GENERIC_DOMAIN_WORDS = {
    "ai",
    "artificial",
    "intelligence",
    "model",
    "models",
    "system",
    "systems",
    "evaluate",
    "evaluation",
    "test",
    "testing",
}


class MemoryStore:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.docs_dir = self.base_dir / "docs"
        self.index_path = self.base_dir / "memory_index.json"
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.index = self._load_index()

    def _load_index(self):
        if not self.index_path.exists():
            return {"docs": [], "chunks": []}
        try:
            return json.loads(self.index_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {"docs": [], "chunks": []}

    def _save_index(self):
        self.index_path.write_text(json.dumps(self.index, indent=2), encoding="utf-8")

    @staticmethod
    def _tokens(text):
        text = text.lower().replace("-", " ")
        return [
            token
            for token in re.findall(r"[a-z0-9][a-z0-9]{1,}", text)
            if token not in STOPWORDS
        ]

    @staticmethod
    def _chunk_text(text, chunk_size=950, overlap=120):
        clean = re.sub(r"\n{3,}", "\n\n", text.strip())
        if len(clean) <= chunk_size:
            return [clean] if clean else []

        chunks = []
        start = 0
        while start < len(clean):
            end = min(start + chunk_size, len(clean))
            if end < len(clean):
                boundary = max(clean.rfind("\n\n", start, end), clean.rfind(". ", start, end))
                if boundary > start + int(chunk_size * 0.55):
                    end = boundary + 1
            chunk = clean[start:end].strip()
            if chunk:
                chunks.append(chunk)
            if end >= len(clean):
                break
            start = max(end - overlap, start + 1)
        return chunks

    def add_text(self, title, text, source="User memory"):
        doc_id = str(uuid.uuid4())
        now = int(time.time() * 1000)
        chunks = self._chunk_text(text)
        doc_path = self.docs_dir / f"{doc_id}.txt"
        doc_path.write_text(text, encoding="utf-8")

        doc = {
            "id": doc_id,
            "title": title.strip() or "Untitled memory",
            "source": source.strip() or "User memory",
            "characters": len(text),
            "chunk_count": len(chunks),
            "created_at": now,
        }

        self.index["docs"].append(doc)
        for idx, chunk in enumerate(chunks):
            self.index["chunks"].append(
                {
                    "id": f"{doc_id}:{idx}",
                    "doc_id": doc_id,
                    "chunk_index": idx,
                    "title": doc["title"],
                    "source": doc["source"],
                    "text": chunk,
                    "tokens": self._tokens(chunk),
                }
            )

        self._save_index()
        return doc

    def list_docs(self):
        return sorted(self.index["docs"], key=lambda item: item["created_at"], reverse=True)

    def search(self, query, limit=5):
        query_tokens = self._tokens(query)
        if not query_tokens:
            return []

        query_counts = Counter(query_tokens)
        total_chunks = max(len(self.index["chunks"]), 1)
        doc_freq = Counter()
        for chunk in self.index["chunks"]:
            for token in set(chunk.get("tokens", [])):
                doc_freq[token] += 1

        results = []
        for chunk in self.index["chunks"]:
            # Re-tokenize from text so older saved chunks benefit from tokenizer fixes.
            chunk_tokens = self._tokens(chunk.get("text", ""))
            chunk_counts = Counter(chunk_tokens)
            exact_overlap = set(query_tokens) & set(chunk_tokens)
            if not exact_overlap:
                continue

            specific_query_tokens = [
                token for token in query_tokens if token not in GENERIC_DOMAIN_WORDS
            ]
            if specific_query_tokens and not (set(specific_query_tokens) & set(chunk_tokens)):
                continue

            score = 0.0
            for token, q_count in query_counts.items():
                tf = chunk_counts[token]
                if not tf:
                    continue
                idf = math.log((total_chunks + 1) / (doc_freq[token] + 1)) + 1
                weight = 0.35 if token in GENERIC_DOMAIN_WORDS else 1.0
                score += q_count * tf * idf * weight

            title_tokens = set(self._tokens(chunk.get("title", "")))
            title_overlap = set(query_tokens) & title_tokens
            score += len(title_overlap) * 3.0

            if score > 0:
                results.append(
                    {
                        "id": chunk["id"],
                        "doc_id": chunk["doc_id"],
                        "title": chunk["title"],
                        "source": chunk["source"],
                        "chunk_index": chunk["chunk_index"],
                        "text": chunk["text"],
                        "score": round(score, 4),
                    }
                )

        return sorted(results, key=lambda item: item["score"], reverse=True)[:limit]

    def build_answer(self, query, results):
        if not results:
            return {
                "answer": "I could not find matching evidence in local memory yet. Add more notes or try a more specific query.",
                "evidence": [],
            }

        top = results[0]
        evidence = [
            {
                "title": item["title"],
                "source": item["source"],
                "snippet": item["text"][:420],
                "score": item["score"],
            }
            for item in results[:3]
        ]
        answer = (
            f"Local memory points first to '{top['title']}'. "
            f"The strongest retrieved evidence says: {top['text'][:500]}"
        )
        return {"answer": answer, "evidence": evidence}
