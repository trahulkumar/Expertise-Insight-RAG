# RAG Retrieval & Extraction Mechanics

This document provides a deep dive into how the RAG module processes your personal documents and extracts structured insights.

## Core Architecture

The system follows a local-first, privacy-preserving architecture using state-of-the-art retrieval technologies.

### 1. High-Fidelity Embeddings
We use `sentence-transformers/all-mpnet-base-v2` to map your document chunks into a high-dimensional vector space. 
- **Why MPNet?**: It consistently outperforms smaller models like MiniLM in semantic understanding and retrieval accuracy, making it ideal for technical CVs and specialized publications.

### 2. Diverse Retrieval (MMR)
Instead of simple similarity search, we implement **Maximal Marginal Relevance (MMR)**.
- **Problem**: Traditional search often returns many chunks from the same paragraph or document section if they all match the query.
- **Solution**: MMR re-ranks results to maximize both **relevance** to the query and **diversity** among the selected chunks. This ensures the output covers multiple facets of your expertise rather than repeating the same point.

### 3. Structured Information Extraction
The `RAGKeywordExtractor` tool doesn't just return raw text. It processes retrieved chunks to identify:
- **Technical Areas**: Acronyms and capitalized technical terms (e.g., AI, ML, ERP).
- **Core Skills**: Specific technologies and tools (e.g., Python, SQL, Docker).
- **Key Concepts**: Significant capitalized terms and domain-specific vocabulary.
- **Key Phrases**: Multi-word descriptors that provide contextual meaning.

## Configuration Parameters

You can fine-tune the system's behavior in `rag/config.yaml`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `top_k` | 10 | The number of diverse chunks to retrieve via MMR. |
| `chunk_size` | 500 | Character length of each document segment. |
| `chunk_overlap` | 100 | overlap between chunks to maintain context at boundaries. |
| `embedding_model`| `all-mpnet-base-v2` | The model used for semantic mapping. |

## How to Verify Results

After ingesting your documents, you can use the built-in inspection tool:

```powershell
python src/inspect_rag.py
```

This allows you to:
1. See how many chunks were successfully ingested.
2. View sample content from the index.
3. Run test queries to see exactly what the retrieval engine finds.

## Privacy & Security

- **Local Processing**: Your documents never leave your machine. Embeddings are generated locally using your CPU.
- **FAISS Storage**: The vector database is stored as a set of local files in `data/vector_db/`.
- **Git Safety**: The `data/` and `logs/` directories are automatically ignored by Git to prevent accidental leakage of personal information.
