# Retrieval_LLM

A local, privacy-friendly Retrieval-Augmented Generation (RAG) assistant that answers questions using only the content of your own documents. It runs entirely on your machine using [Ollama](https://ollama.com) for embeddings/inference and [FAISS](https://github.com/facebookresearch/faiss) for vector search.

## How it works

1. Your documents are chunked and embedded using the **bge-m3** embedding model.
2. Chunks are stored in a local **FAISS** vector database (`database/vector_db`).
3. When you ask a question, the most relevant chunks are retrieved and passed as context to the **qwen2.5:1.5b** language model.
4. The model answers using *only* the retrieved context, and cites the source document and page for every claim.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com) installed and running locally
- ~2 GB free disk space for the models below

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/georgeedwardd/Retrieval_LLM.git
cd Retrieval_LLM
```

### 2. Create a virtual environment and install Python dependencies

```bash
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Install Ollama

Ollama is used to run the embedding and language models locally.

**macOS / Linux**

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows**

Download and run the installer from [ollama.com/download](https://ollama.com/download).

Verify the install:

```bash
ollama --version
```

Make sure the Ollama service is running (it usually starts automatically after installation; otherwise start it with `ollama serve`).

### 4. Download the required models

This project needs two local models pulled through Ollama:

```bash
# Embedding model used to vectorize documents and queries
ollama pull bge-m3

# Lightweight LLM used to generate answers
ollama pull qwen2.5:1.5b
```

You can confirm both models are available with:

```bash
ollama list
```

## Usage

Once dependencies are installed and both models are pulled, run the assistant:

```bash
python rag.py
```

You'll get an interactive prompt:

```
============================================================
Document RAG Assistant
Type 'exit' or 'quit' to end the session.
============================================================

You: What does the document say about X?

Assistant:
...answer with [document, p.page] citations...
```

Type `exit` or `quit` to end the session.

## Project structure

```
Retrieval_LLM/
├── rag.py                     # Main script: loads models, vector DB, and runs the Q&A loop
├── requirements.txt           # Python dependencies
├── data/                      # Source PDFs used to build the vector database
├── notebooks/                 # Exploratory/dev notebooks for building the pipeline
├── database/
│   └── vector_db/             # Pre-built FAISS index (index.faiss, index.pkl)
└── README.md
```

## Notebooks

The `notebooks/` folder contains the exploratory work used to build out the pipeline before it was consolidated into `rag.py`:

- `01_system_prompts.ipynb` - drafting and testing the system prompt used to constrain the LLM's answers
- `02_embeddings.ipynb` - chunking the PDFs in `data/` and generating embeddings with `bge-m3` to build the FAISS index
- `03_rag_loop.ipynb` - prototyping the retrieval + generation loop with `qwen2.5:1.5b`

These aren't required to run the assistant, but they're useful if you want to see how the vector database was built or tweak the chunking/prompting logic.

## Data

The `data/` folder contains the source PDFs that were used to build the FAISS index in `database/vector_db`. These are the documents the assistant can currently answer questions about:

- `A safer financial sector to serve South Africa better.pdf`
- `Financial Position of public.pdf`
- `Fiscal Policy.pdf`
- `Microsoft Annual Report 2025.pdf`
- `Principles for effective risk reporting.pdf`
- `Principles for Operational Resilience.pdf`

To add your own documents:

1. Drop your PDFs into `data/`.
2. Re-run your ingestion/indexing step (chunk + embed with `bge-m3`) to rebuild `database/vector_db`.
3. Restart `rag.py` so it loads the updated index.

## Notes

- The FAISS index in `database/vector_db` is loaded with `allow_dangerous_deserialization=True`, since it's a local pickle file created by this project. Only load vector databases you trust.
- If the assistant can't find relevant information in your documents, it will respond that the documents don't contain enough information rather than guessing.
- To index your own documents, build a new FAISS vector store (with the same `bge-m3` embeddings) and point `rag.py` at its path.

## Troubleshooting

- **`ConnectionError` / model not found** - make sure Ollama is running (`ollama serve`) and that both `bge-m3` and `qwen2.5:1.5b` were pulled successfully (`ollama list`).
- **Slow responses** - `qwen2.5:1.5b` is a small model chosen for speed on modest hardware; for better answer quality (at the cost of speed/RAM), swap in a larger Ollama model and update the `model` argument in `rag.py`.

## Data Sources

This project uses a small corpus of publicly available financial and regulatory documents:

- South African Reserve Bank (SARB) — *A Safer Financial Sector to Serve South Africa Better*
- South African National Treasury — *Financial Position of Public Entities*
- South African National Treasury — *Fiscal Policy* (budget review / policy document)
- Microsoft Corporation — *Annual Report 2025* (Form 10-K)
- Basel Committee on Banking Supervision — *Principles for Effective Risk Data Aggregation and Risk Reporting*
- Basel Committee on Banking Supervision — *Principles for Operational Resilience*

All documents are publicly published reports/filings used here for demonstration and educational purposes only. No proprietary or confidential data is included.
