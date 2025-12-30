"""
Document Ingestion Script for RAG Knowledge Base

This script ingests personal documents (CV, resume, publications) into a FAISS
vector database for keyword extraction and semantic search.

Usage:
    python rag/ingest_documents.py

The script will:
1. Load all documents from data/personal_docs/
2. Extract and chunk content with metadata
3. Generate embeddings using sentence-transformers
4. Store in FAISS for persistent vector search
"""

import os
import sys
import logging
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

import yaml
import pickle
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader
)
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(Path(__file__).parent.parent / ".env")

# Import high-level logging configuration
from logging_config import setup_logging

# Setup high-level logging (WARNING and above to file, INFO to console)
logger = setup_logging()

# Load configuration
CONFIG_PATH = Path(__file__).parent.parent / "config" / "config.yaml"
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# Paths - support environment variables, absolute, or relative paths
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Vector DB path - check env var first, then config
vector_db_path = os.getenv('VECTOR_DB_DIR') or config['vector_db']['persist_directory']
if Path(vector_db_path).is_absolute():
    VECTOR_DB_DIR = Path(vector_db_path)
else:
    VECTOR_DB_DIR = PROJECT_ROOT / vector_db_path

# Personal docs path - check env var first, then config
personal_docs_path = os.getenv('PERSONAL_DOCS_DIR') or config['personal_docs']['directory']
if Path(personal_docs_path).is_absolute():
    DOCS_DIR = Path(personal_docs_path)
else:
    DOCS_DIR = PROJECT_ROOT / personal_docs_path

# Ensure directories exist
DOCS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)


class DocumentIngester:
    """Handles document ingestion into FAISS vector database"""
    
    def __init__(self):
        """Initialize the document ingester with configuration"""
        self.config = config
        
        # Initialize embeddings using HuggingFace
        self.embeddings = HuggingFaceEmbeddings(
            model_name=config['vector_db']['embedding_model']
        )
        
        # FAISS vector store (will be created during ingestion)
        self.vector_store = None
        self.index_path = VECTOR_DB_DIR / "faiss_index"
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config['vector_db']['chunk_size'],
            chunk_overlap=config['vector_db']['chunk_overlap'],
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        logger.warning(f"SUCCESS: DocumentIngester initialized with model {config['vector_db']['embedding_model']}")
        logger.info(f"Vector DB location: {VECTOR_DB_DIR}")
    
    def load_document(self, file_path: Path) -> List[Dict[str, Any]]:
        """
        Load a document based on its file extension
        
        Args:
            file_path: Path to the document
            
        Returns:
            List of document chunks with metadata
        """
        extension = file_path.suffix.lower()
        
        try:
            if extension == '.pdf':
                loader = PyPDFLoader(str(file_path))
            elif extension in ['.docx', '.doc']:
                loader = Docx2txtLoader(str(file_path))
            elif extension == '.txt':
                loader = TextLoader(str(file_path))
            elif extension == '.md':
                loader = TextLoader(str(file_path))
            else:
                logger.warning(f"Unsupported file type: {extension} for {file_path.name}")
                return []
            
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} pages from {file_path.name}")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading {file_path.name}: {e}")
            return []
    
    def infer_document_type(self, filename: str) -> str:
        """Infer document type from filename"""
        filename_lower = filename.lower()
        
        if 'cv' in filename_lower:
            return 'cv'
        elif 'resume' in filename_lower:
            return 'resume'
        elif any(term in filename_lower for term in ['publication', 'paper', 'article']):
            return 'publication'
        elif 'whitepaper' in filename_lower or 'white_paper' in filename_lower:
            return 'white_paper'
        else:
            return 'document'
    
    def process_documents(self, file_path: Path) -> List[Dict[str, Any]]:
        """
        Process a document into chunks with metadata
        
        Args:
            file_path: Path to the document
            
        Returns:
            List of processed chunks with metadata
        """
        documents = self.load_document(file_path)
        if not documents:
            return []
        
        # Split into chunks
        chunks = self.text_splitter.split_documents(documents)
        
        # Add metadata
        doc_type = self.infer_document_type(file_path.name)
        processed_chunks = []
        
        for i, chunk in enumerate(chunks):
            processed_chunks.append({
                'content': chunk.page_content,
                'metadata': {
                    'source': file_path.name,
                    'document_type': doc_type,
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'ingestion_date': datetime.now().isoformat()
                }
            })
        
        logger.info(f"Processed {file_path.name} into {len(processed_chunks)} chunks")
        return processed_chunks
    
    def ingest_all_documents(self):
        """Ingest all documents from the personal_docs directory"""
        if not DOCS_DIR.exists():
            logger.error(f"Documents directory not found: {DOCS_DIR}")
            logger.info("Please create the directory and add your CV, resume, and publications")
            return
        
        # Find all supported documents
        supported_extensions = ['.pdf', '.docx', '.doc', '.txt', '.md']
        doc_files = [
            f for f in DOCS_DIR.iterdir() 
            if f.is_file() and f.suffix.lower() in supported_extensions
        ]
        
        if not doc_files:
            logger.warning(f"No documents found in {DOCS_DIR}")
            logger.info(f"Supported formats: {', '.join(supported_extensions)}")
            return
        
        logger.warning(f"FOUND: {len(doc_files)} documents to ingest")
        
        all_chunks = []
        for doc_file in doc_files:
            chunks = self.process_documents(doc_file)
            all_chunks.extend(chunks)
        
        if not all_chunks:
            logger.warning("No content extracted from documents")
            return
        
        # Generate embeddings and add to FAISS
        logger.warning(f"PROCESSING: Generating embeddings for {len(all_chunks)} chunks...")
        
        # Convert chunks to LangChain Document format
        from langchain_core.documents import Document
        documents = [
            Document(page_content=chunk['content'], metadata=chunk['metadata'])
            for chunk in all_chunks
        ]
        
        # Create FAISS vector store from documents
        logger.info("Creating FAISS index...")
        self.vector_store = FAISS.from_documents(documents, self.embeddings)
        
        # Save the index to disk
        logger.info(f"Saving FAISS index to {self.index_path}")
        self.vector_store.save_local(str(self.index_path))
        
        logger.warning(f"SUCCESS: Ingested {len(all_chunks)} chunks into vector database")
        logger.warning(f"COMPLETE: FAISS index saved with {len(documents)} items")
    
    def get_stats(self):
        """Print statistics about the vector database"""
        logger.info(f"\n{'='*60}")
        logger.info(f"Vector Database Statistics")
        logger.info(f"{'='*60}")
        logger.info(f"Type: FAISS")
        logger.info(f"Index location: {self.index_path}")
        logger.info(f"Location: {VECTOR_DB_DIR}")
        logger.info(f"{'='*60}\n")


def main():
    """Main execution function"""
    logger.warning("STARTING: Document ingestion process")
    logger.info(f"Looking for documents in: {DOCS_DIR}")
    
    ingester = DocumentIngester()
    ingester.ingest_all_documents()
    ingester.get_stats()
    
    logger.warning("COMPLETE: Ingestion finished successfully")


if __name__ == "__main__":
    main()
