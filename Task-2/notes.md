Design Notes

Goals
- Accurate Q&A over provided cyclone/collector PDFs with transparent citations.

Key choices
- Embeddings: `sentence-transformers/all-MiniLM-L6-v2` (fast, free, good semantic recall)
- Vector DB: FAISS flat index (L2) persisted locally; simple and fast for <1000 docs
- Chunking: semantic-friendly fixed windows: 800 tokens with 150 overlap after text cleaning
- Retriever: top_k=4 + Maximal Marginal Relevance (MMR) to reduce redundancy
- Generator (LLM): `google/flan-t5-base` via transformers pipeline (free CPU model)
- Prompting: provide citations context, instruct to answer strictly from context, otherwise say "insufficient information"

Hallucination controls
- Strict instruction to quote and cite page + document
- Provide only retrieved chunks to the LLM
- If the LLM confidence is low (short output or generic language), fall back to extractive answer using highlighted spans

Scalability
- Swap FAISS to Chroma or a hosted vector DB without changing retriever interface
- Switch to larger embedding and generator models if GPU available; batching during ingestion
- Parallel PDF parsing using multiprocessing for many files

Evaluation
- Manual spot checks with known questions
- Track retrieval hit-rate and answer length distribution in logs

