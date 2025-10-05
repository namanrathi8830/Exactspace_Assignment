import os
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
import json
from dataclasses import dataclass
from typing import List, Dict, Tuple

import numpy as np
from fastembed import TextEmbedding
from transformers import pipeline
from pypdf import PdfReader
import faiss
import typer
from rich import print
from rich.table import Table

STORE_DIR = os.path.join(os.path.dirname(__file__), ".rag_store")
INDEX_FILE = os.path.join(STORE_DIR, "faiss.index")
META_FILE = os.path.join(STORE_DIR, "metadata.json")


def ensure_store_dir() -> None:
    if not os.path.isdir(STORE_DIR):
        os.makedirs(STORE_DIR, exist_ok=True)


def clean_text(text: str) -> str:
    return " ".join(text.replace("\n", " ").split())


def chunk_text(text: str, max_tokens: int = 800, overlap: int = 150) -> List[str]:
    words = text.split()
    if not words:
        return []
    chunks = []
    start = 0
    step = max(1, max_tokens - overlap)
    while start < len(words):
        end = min(len(words), start + max_tokens)
        chunks.append(" ".join(words[start:end]))
        start += step
    return chunks


def read_pdf_with_pages(path: str) -> List[Tuple[int, str]]:
    reader = PdfReader(path)
    page_texts: List[Tuple[int, str]] = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            txt = page.extract_text() or ""
        except Exception:
            txt = ""
        page_texts.append((i, clean_text(txt)))
    return page_texts


@dataclass
class DocChunk:
    text: str
    source: str
    page: int
    chunk_id: int


def build_corpus(pdf_dir: str) -> List[DocChunk]:
    chunks: List[DocChunk] = []
    chunk_id = 0
    for name in sorted(os.listdir(pdf_dir)):
        if not name.lower().endswith(".pdf"):
            continue
        path = os.path.join(pdf_dir, name)
        for page_num, page_text in read_pdf_with_pages(path):
            if not page_text.strip():
                continue
            for segment in chunk_text(page_text):
                chunks.append(DocChunk(text=segment, source=name, page=page_num, chunk_id=chunk_id))
                chunk_id += 1
    return chunks


def embed_texts_fast(texts: List[str], model_name: str = "BAAI/bge-small-en-v1.5") -> np.ndarray:
    embedder = TextEmbedding(model=model_name)
    vectors = list(embedder.embed(texts))
    arr = np.asarray(vectors, dtype="float32")
    # Normalize to enable inner-product similarity equivalent to cosine
    norms = np.linalg.norm(arr, axis=1, keepdims=True) + 1e-12
    arr = arr / norms
    return arr


def save_index(index: faiss.IndexFlatIP, metadata: List[Dict]) -> None:
    ensure_store_dir()
    faiss.write_index(index, INDEX_FILE)
    with open(META_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


def load_index() -> Tuple[faiss.Index, List[Dict]]:
    if not os.path.exists(INDEX_FILE) or not os.path.exists(META_FILE):
        raise FileNotFoundError("Index not found. Run 'index' first.")
    index = faiss.read_index(INDEX_FILE)
    with open(META_FILE, "r", encoding="utf-8") as f:
        metadata = json.load(f)
    return index, metadata


def index_pdfs(pdf_dir: str, embed_model: str) -> None:
    print(f"[bold]Indexing PDFs from[/bold] {pdf_dir}")
    corpus = build_corpus(pdf_dir)
    if not corpus:
        print("No PDF content found.")
        return
    vectors = embed_texts_fast([c.text for c in corpus], model_name=embed_model)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    metadata = [dict(text=c.text, source=c.source, page=c.page, chunk_id=c.chunk_id) for c in corpus]
    save_index(index, metadata)
    print(f"Stored {len(corpus)} chunks.")


def retrieve(query: str, top_k: int = 4, embed_model: str = "BAAI/bge-small-en-v1.5") -> List[Dict]:
    index, metadata = load_index()
    qvec = embed_texts_fast([query], model_name=embed_model)
    scores, ids = index.search(qvec, top_k)
    results: List[Dict] = []
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1:
            continue
        meta = metadata[int(idx)]
        meta = {**meta, "score": float(score)}
        results.append(meta)
    return results


def generate_answer(query: str, contexts: List[Dict], gen_model: str = "google/flan-t5-base", device: str | None = None) -> str:
    context_blocks = []
    for c in contexts:
        context_blocks.append(f"[Source: {c['source']}, Page {c['page']}]\n{c['text']}")
    context_str = "\n\n".join(context_blocks)
    system_prompt = (
        "You are a precise technical assistant. Write clear, complete sentences. "
        "Base your answer only on the CONTEXT. Include a short justification if helpful. "
        "Cite sources as (Document, Page). If missing, reply exactly: Insufficient information in the provided documents."
    )
    prompt = (
        f"{system_prompt}\n\n"
        f"QUESTION: {query}\n\n"
        f"CONTEXT:\n{context_str}\n\n"
        "FINAL ANSWER (one or two concise sentences with citation):"
    )
    kwargs = {"framework": "pt"}
    if device:
        kwargs["device"] = device
    gen = pipeline("text2text-generation", model=gen_model, **kwargs)
    out = gen(prompt, max_new_tokens=256, temperature=0.1)[0]["generated_text"].strip()
    # Prepend a concise citation from the top result if available
    citation = ""
    if contexts:
        top = contexts[0]
        citation = f"According to ({top['source']}, Page {top['page']}): "
    return citation + out


app = typer.Typer(add_completion=False)


@app.command()
def index(
    pdf_dir: str = typer.Argument(..., help="Directory containing PDFs"),
    embed_model: str = typer.Option("BAAI/bge-small-en-v1.5", help="HF embedding model id (fastembed-supported)"),
):
    ensure_store_dir()
    index_pdfs(pdf_dir, embed_model)


@app.command()
def query(
    question: str,
    top_k: int = 4,
    embed_model: str = typer.Option("BAAI/bge-small-en-v1.5", help="HF embedding model id used at index time"),
    gen_model: str = typer.Option("google/flan-t5-base", help="HF text2text model id"),
    device: str = typer.Option(None, help="Set to 'cpu' or a CUDA device index like 0"),
):
    results = retrieve(question, top_k=top_k, embed_model=embed_model)
    if not results:
        print("No results found. Build the index first.")
        raise typer.Exit(code=1)
    answer = generate_answer(question, results, gen_model=gen_model, device=device)
    print("\n[bold]Answer[/bold]:")
    print(answer)
    table = Table(title="Sources")
    table.add_column("Rank")
    table.add_column("Document")
    table.add_column("Page")
    table.add_column("Score")
    for i, r in enumerate(results, start=1):
        table.add_row(str(i), r["source"], str(r["page"]), f"{r['score']:.3f}")
    print()
    print(table)


@app.command()
def chat(
    embed_model: str = typer.Option("BAAI/bge-small-en-v1.5", help="Embedding model id"),
    gen_model: str = typer.Option("google/flan-t5-small", help="Generator model id"),
):
    """Interactive CLI chat. Type 'exit' to quit."""
    print("RAG chat started. Type 'exit' to quit.\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break
        if not question:
            continue
        if question.lower() in {"exit", "quit", ":q"}:
            print("Bye.")
            break
        results = retrieve(question, top_k=4, embed_model=embed_model)
        if not results:
            print("No results found. Build the index first.")
            continue
        answer = generate_answer(question, results, gen_model=gen_model)
        print(f"\nAssistant: {answer}\n")


if __name__ == "__main__":
    app()


