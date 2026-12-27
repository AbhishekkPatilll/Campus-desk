"""On-device question answering over one PDF. Talks only to Ollama on localhost."""
import hashlib, json, math, re, time
from collections import Counter
from pathlib import Path

import pdfplumber
import requests

ROOT = Path(__file__).parent
PDF = ROOT / "data" / "syllabus.pdf"
OLLAMA = "http://127.0.0.1:11434"
LLM = "qwen2.5:3b"               # about 3 billion parameters (limit: 4 billion)
EMBED = "nomic-embed-text"       # used only by the "hybrid" method
CHUNK_WORDS, OVERLAP, TOP_K = 180, 40, 4
REFUSAL = "NOT_FOUND"

SYSTEM = (
    "You answer questions about a university regulations document. "
    "Use ONLY the passages given. Answer in one or two sentences and end with the "
    "page you used, like [p.12]. If the passages do not contain the answer, "
    f"reply with exactly {REFUSAL} and nothing else. Never guess."
)


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def post(path, payload):
    r = requests.post(OLLAMA + path, json=payload, timeout=600)
    r.raise_for_status()
    return r.json()


def embed(texts):
    return post("/api/embed", {"model": EMBED, "input": texts})["embeddings"]


def load_chunks():
    """Split each page into overlapping word windows, keeping the PDF page number."""
    if not PDF.exists():
        raise FileNotFoundError("data/syllabus.pdf is missing. Run: python download.py")
    chunks = []
    with pdfplumber.open(PDF) as pdf:
        if len(pdf.pages) < 40:
            raise ValueError(f"Document has {len(pdf.pages)} pages; at least 40 are required.")
        for number, page in enumerate(pdf.pages, start=1):
            words = (page.extract_text() or "").split()
            for start in range(0, len(words), CHUNK_WORDS - OVERLAP):
                chunks.append({"page": number, "text": " ".join(words[start:start + CHUNK_WORDS])})
                if start + CHUNK_WORDS >= len(words):
                    break
    if not chunks:
        raise ValueError("No text found. The PDF may be a scan.")
    return chunks


class Index:
    def __init__(self, method="bm25"):
        self.method = method
        self.chunks = load_chunks()
        self.docs = [Counter(tokens(c["text"])) for c in self.chunks]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lengths) / len(self.lengths)
        self.df = Counter(word for d in self.docs for word in d)
        if method == "hybrid":
            self.vectors = self._vectors()

    def _vectors(self):
        """Embed once and cache on disk; the cache key changes if the text changes."""
        key = hashlib.md5((EMBED + "".join(c["text"] for c in self.chunks)).encode()).hexdigest()
        cache = ROOT / "data" / f"vectors_{key}.json"
        if cache.exists():
            return json.loads(cache.read_text())
        vectors = []
        for i in range(0, len(self.chunks), 16):
            batch = self.chunks[i:i + 16]
            vectors += embed(["search_document: " + c["text"] for c in batch])
        cache.write_text(json.dumps(vectors))
        return vectors

    def _bm25(self, question, k1=1.5, b=0.75):
        n = len(self.docs)
        scores = []
        for doc, length in zip(self.docs, self.lengths):
            score = 0.0
            for w in set(tokens(question)):
                if w in doc:
                    idf = math.log(1 + (n - self.df[w] + 0.5) / (self.df[w] + 0.5))
                    score += idf * doc[w] * (k1 + 1) / (doc[w] + k1 * (1 - b + b * length / self.avg))
            scores.append(score)
        return sorted(range(n), key=lambda i: -scores[i])

    def search(self, question):
        order = self._bm25(question)
        if self.method == "hybrid":
            q = embed(["search_query: " + question])[0]
            norm = lambda v: math.sqrt(sum(x * x for x in v))
            sims = [sum(a * c for a, c in zip(q, v)) / (norm(q) * norm(v)) for v in self.vectors]
            dense = sorted(range(len(sims)), key=lambda i: -sims[i])
            # Reciprocal rank fusion: reward chunks that rank high in either list.
            fused = Counter()
            for ranking in (order, dense):
                for rank, i in enumerate(ranking):
                    fused[i] += 1 / (60 + rank)
            order = [i for i, _ in fused.most_common()]
        return [self.chunks[i] for i in order[:TOP_K]]

    def answer(self, question):
        start = time.perf_counter()
        passages = self.search(question)
        context = "\n\n".join(f"[p.{p['page']}] {p['text']}" for p in passages)
        reply = post("/api/chat", {
            "model": LLM, "stream": False,
            "options": {"temperature": 0, "seed": 42, "num_ctx": 4096},
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"},
            ],
        })["message"]["content"].strip()
        return {"answer": reply, "passages": passages, "seconds": time.perf_counter() - start}
