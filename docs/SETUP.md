# RAG Module - Quick Setup Guide

## Prerequisites

Install UV (fast Python package installer):
```powershell
pip install uv
```

## Automated Setup (Recommended)

Run the automated setup script:
```powershell
cd rag
.\setup_and_run.ps1
```

This script will:
1. ✓ Check UV installation
2. ✓ Create virtual environment (`.venv`)
3. ✓ Install all dependencies
4. ✓ Run document ingestion
5. ✓ Generate execution logs

## Manual Setup

If you prefer manual setup:

```powershell
# 1. Create virtual environment
uv venv .venv

# 2. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
uv pip install -r requirements.txt

# 4. Run document ingestion
python ingest_documents.py
```

## Logging

Logs are saved to `logs/rag.log` with **high-level execution status only**:
- ✓ STARTING: Document ingestion process
- ✓ FOUND: X documents to ingest
- ✓ PROCESSING: Generating embeddings
- ✓ SUCCESS: Ingested X chunks
- ✓ COMPLETE: Collection contains X items

Console output shows INFO-level details for user feedback.

## Dependencies

All dependencies are in `requirements.txt`:
- chromadb - Vector database
- sentence-transformers - Embeddings
- langchain - Document processing
- PyPDF2/pypdf - PDF support
- python-docx/docx2txt - Word document support
- pyyaml - Configuration
- unstructured - Markdown support

## Next Steps

After setup, add your documents to the configured directory and run your main workflow.
