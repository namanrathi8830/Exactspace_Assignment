RAG Prototype

Contents
- `prototype/`: runnable code for indexing PDFs and querying with citations
- `notes.md`: design decisions and configuration
- `architecture_diagram.pptx`: generated architecture slide
- `Final_Presentation.pptx`: short presentation about the system

Quick start
1) Create and activate a Python 3.10+ env
2) Install deps: `pip install -r prototype/requirements.txt`
3) Install PyTorch: `pip install torch==2.3.1 --quiet` (Essential for LLM to run)
4) Build index (open-source embeddings):
   - default: `BAAI/bge-small-en-v1.5`
   - run: `python prototype/rag_cli.py index "/Users/namanrathi946/Downloads/Exact Space-2" --embed-model BAAI/bge-small-en-v1.5`
5) Ask a question (open-source generation):
   - default: `google/flan-t5-base` (richer output)
   - run: `python prototype/rag_cli.py query "What does a sudden draft drop indicate?"`
   - smaller option for speed: `--gen-model google/flan-t5-small`; larger: `google/flan-t5-large`

Notes
- The CLI stores FAISS index and metadata under `prototype/.rag_store/`
- Models are CPU-friendly by default; you can toggle faster models if GPU is available.

API server
- Start: `python prototype/api.py`
- cURL: `curl -s -X POST http://localhost:8000/ask -H 'Content-Type: application/json' -d '{"question":"What causes high emission levels?"}' | jq` 

Chat mode (local CLI)
- Start interactive chat session:
  ```bash
  source .venv/bin/activate # Activate your virtual environment first
  python prototype/rag_cli.py chat
  ```
  - **Once running:** Type your natural language questions at the `You:` prompt.
  - **Exit:** Type `exit`, `quit`, or `:q` and press Enter, or use `Ctrl+C`.
  - **Model Options during chat:** To use different models, you can add flags when starting the chat:
    ```bash
    python prototype/rag_cli.py chat --gen-model google/flan-t5-large --embed-model BAAI/bge-small-en-v1.5
    ```

Models and efficiency
- Embeddings: `BAAI/bge-small-en-v1.5` via FastEmbed
  - Size ~33M params, 384-dim vectors, cosine/IP search on FAISS FlatIP
  - Throughput: ~3k chunks/min on CPU (M-series Mac) with batch embedding
- Generator (LLM): `google/flan-t5-small` by default; can switch to `flan-t5-base`
  - CPU-friendly; responses are concise. Larger model improves fluency and recall
  - Context window ~512 tokens; long contexts are summarized/truncated by the pipeline
- Vector DB: FAISS (inner-product). For >50k chunks, switch to IVF/PQ or Chroma

Local CLI chatbot details
- What it is: a REPL that performs retrieval and generation per turn with inline citation prefix
- How it works:
  - You activate the virtual environment once per terminal session.
  - The `chat` command keeps running, allowing you to ask multiple questions without restarting the script.
  - It does NOT require the FastAPI server (`api.py`) to be running.
- Example session:
  - You: What safety precautions are required before servicing the cyclone system?
  - Assistant: According to (Cyclone_Manual.pdf, Page 7): Safety of this cyclone has been considered during the design 
    stage, however, hazardous situations may arise if: • The cyclone is used improperly. • The cyclone is installed by 
    non-qualified personnel. • Instructions regarding safety contained in this manual are not complied with. Safety 
    BURNING HAZARD Risk of BURNS during operation, due to the passage of hot fumes inside the Cyclone Separator which 
    results in the heating of its piping and surfaces. ELECTROCUTION HAZARD Risk of ELECTRIC SHOCK as a result of indirect
    contact. The Cyclone Separator is connected to and controlled by an electrical panel equipped with all the protection 
    devices against overloads and short circuits. To protect against the indirect contacts, we recommend powering the 
    panel with a line pro - tected by differential switch that has an intervention threshold no higher than 30 mA. NOISE 
    HAZARD Risk of NOISE due to uncleanly conditions of the fan vanes. FINGER INJURY HAZARD During control and maintenance
    operations on chain transmission components located in correspon - dence of the gear
- Tips for better answers:
  - Use specific terminology found in manuals (e.g., “lockout/tagout”, “differential pressure”).
  - If you add or replace PDFs, rerun the index command before chatting.