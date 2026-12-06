"""RAG pipeline for the College Assistant.

Same steps as app.py (PDF -> chunks -> MiniLM embeddings -> FAISS -> Gemini),
packaged as functions so the Streamlit UI can call them.
"""

import io
import os
import time
from dataclasses import dataclass, field

import faiss
import numpy as np
from dotenv import load_dotenv
from pypdf import PdfReader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PDF = os.path.join(BASE_DIR, "College_Regulations_and_Student_Data.pdf")

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
FALLBACK_MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.5-flash"]
NOT_FOUND = "The information is not available in the uploaded document."

load_dotenv(os.path.join(BASE_DIR, ".env"))


@dataclass
class Chunk:
    text: str
    source: str
    number: int  # position of the chunk inside its document, from 1


@dataclass
class KnowledgeBase:
    index: faiss.Index
    chunks: list
    documents: dict = field(default_factory=dict)  # name -> {"pages", "chars", "chunks"}

    @property
    def dimension(self) -> int:
        return self.index.d


@dataclass
class Hit:
    chunk: Chunk
    distance: float

    @property
    def score(self) -> float:
        """Cosine similarity, 0..1. MiniLM vectors are unit length, so L2^2 = 2 - 2cos."""
        return float(min(1.0, max(0.0, 1.0 - self.distance / 2.0)))


def load_embedder():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBED_MODEL_NAME)


def extract_text(pdf_bytes: bytes):
    reader = PdfReader(io.BytesIO(pdf_bytes))
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text, len(reader.pages)


def split_text(text: str):
    pieces = []
    start = 0
    while start < len(text):
        piece = text[start:start + CHUNK_SIZE]
        if piece.strip():
            pieces.append(piece)
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return pieces


def build_knowledge_base(embedder, files) -> KnowledgeBase:
    """files: list of (name, pdf_bytes). Raises ValueError if no text is found."""
    chunks, documents = [], {}
    for name, data in files:
        text, pages = extract_text(data)
        pieces = split_text(text)
        documents[name] = {"pages": pages, "chars": len(text), "chunks": len(pieces)}
        chunks += [Chunk(p, name, i + 1) for i, p in enumerate(pieces)]
    if not chunks:
        raise ValueError("No readable text was found in the PDF(s). Scanned PDFs need OCR first.")

    vectors = np.asarray(embedder.encode([c.text for c in chunks]), dtype="float32")
    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)
    return KnowledgeBase(index=index, chunks=chunks, documents=documents)


def retrieve(embedder, kb: KnowledgeBase, question: str, k: int = 3):
    query = np.asarray(embedder.encode([question]), dtype="float32")
    distances, indices = kb.index.search(query, min(k, len(kb.chunks)))
    return [
        Hit(kb.chunks[idx], float(dist))
        for dist, idx in zip(distances[0], indices[0])
        if idx != -1
    ]


def build_prompt(question: str, hits, history=()):
    context = "\n\n".join(
        f"[{h.chunk.source} · chunk {h.chunk.number}]\n{h.chunk.text}" for h in hits
    )
    past = "\n".join(f"{role.title()}: {text}" for role, text in history)
    return f"""
You are a helpful college assistant.

Answer the question using ONLY the provided document context.
Be concise and state exact figures from the context when they exist.

If the answer is not available in the context, say:
"{NOT_FOUND}"

Context:
{context}

Earlier conversation (only to understand what the question refers to):
{past or "(none)"}

Question:
{question}

Answer:
"""


def model_candidates():
    preferred = os.getenv("GEMINI_MODEL", "").strip()
    return list(dict.fromkeys(([preferred] if preferred else []) + FALLBACK_MODELS))


def generate_answer(prompt: str):
    """Returns (answer, model_name). Raises RuntimeError with a readable reason on failure."""
    from google import genai
    from google.genai import errors

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Add it to the .env file next to app.py.")

    client = genai.Client(api_key=api_key)
    problems = []
    for model_name in model_candidates():
        for attempt in range(3):
            try:
                response = client.models.generate_content(model=model_name, contents=prompt)
                return (response.text or "").strip() or NOT_FOUND, model_name
            except errors.ServerError as e:  # 503 high demand -> wait and retry
                problems.append(f"{model_name}: busy ({e.code})")
                time.sleep(2 ** attempt)
            except errors.ClientError as e:  # 404 / 429 -> try next model
                problems.append(f"{model_name}: {e.code} {e.message}")
                break
    raise RuntimeError("All Gemini models failed. " + " | ".join(dict.fromkeys(problems)))
