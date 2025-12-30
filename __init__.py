"""
RAG (Retrieval-Augmented Generation) Module for IEEE Paper Maker

This module provides keyword extraction from personal documents (CV, resume, publications)
to enhance the trend_analyst agent's research capabilities.

Components:
- config.yaml: User-configurable parameters for keyword extraction
- ingest_documents.py: Document ingestion script for building vector database
- rag_tool.py: CrewAI-compatible RAG keyword extraction tool
"""

from .rag_tool import rag_keyword_extractor

__all__ = ['rag_keyword_extractor']
