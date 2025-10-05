import os
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
from typing import List, Dict
from fastapi import FastAPI
from pydantic import BaseModel
from rag_cli import retrieve, generate_answer


class AskRequest(BaseModel):
    question: str
    top_k: int = 4
    embed_model: str = "BAAI/bge-small-en-v1.5"
    gen_model: str = "google/flan-t5-base"


class AskResponse(BaseModel):
    answer: str
    sources: List[Dict]


app = FastAPI(title="RAG API")


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    results = retrieve(req.question, top_k=req.top_k, embed_model=req.embed_model)
    if not results:
        return AskResponse(answer="No results found. Build the index first.", sources=[])
    ans = generate_answer(req.question, results, gen_model=req.gen_model)
    return AskResponse(answer=ans, sources=[
        {"document": r["source"], "page": r["page"], "score": r["score"]} for r in results
    ])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=False)


