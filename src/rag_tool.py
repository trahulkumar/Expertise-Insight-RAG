"""
RAG Keyword Extraction Tool for CrewAI

This tool queries the vector database to extract relevant keywords from the user's
CV, resume, and publications to guide research and article searches.
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Any

import yaml
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from crewai.tools import tool
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(Path(__file__).parent.parent / ".env")

# Import high-level logging configuration
from logging_config import setup_logging

# Setup logging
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


class RAGKeywordExtractor:
    """Extracts keywords from personal documents using vector similarity search"""
    
    def __init__(self):
        """Initialize the RAG keyword extractor"""
        self.config = config
        self.vector_store = None
        self.index_path = VECTOR_DB_DIR / "faiss_index"
        
        # Check if vector database exists
        if not self.index_path.exists():
            logger.warning(f"Vector database not found at: {self.index_path}")
            logger.warning("RAG functionality will be disabled until you run document ingestion.")
            logger.info("To enable RAG: 1) Add documents to personal_docs, 2) Run 'python src/ingest_documents.py'")
            return
        
        try:
            # Initialize embeddings
            embeddings = HuggingFaceEmbeddings(
                model_name=config['vector_db']['embedding_model']
            )
            
            # Load FAISS index
            self.vector_store = FAISS.load_local(
                str(self.index_path),
                embeddings,
                allow_dangerous_deserialization=True
            )
            
            logger.warning(f"SUCCESS: RAG CONNECTED: FAISS index loaded from {self.index_path}")
            logger.info(f"Vector DB location: {VECTOR_DB_DIR}")
            
        except Exception as e:
            logger.warning(f"Could not load FAISS index: {e}")
            logger.warning("RAG functionality will be disabled. Run 'python src/ingest_documents.py' first.")
            self.vector_store = None
    
    def extract_keywords(self, query: str) -> str:
        """
        Extract comprehensive keywords and information from the knowledge base
        
        Args:
            query: Natural language query (e.g., "What are my research areas?")
            
        Returns:
            Formatted string with extracted keywords, phrases, context, and metadata
        """
        if self.vector_store is None:
            return (
                "RAG unavailable. Run: python src/ingest_documents.py\n"
                "Continuing with ArXiv/web search."
            )
        
        try:
            # Use Maximal Marginal Relevance (MMR) for more diverse results
            # This helps avoid redundant information from the same document
            top_k = self.config['keyword_extraction']['top_k']
            results = self.vector_store.max_marginal_relevance_search(
                query,
                k=top_k,
                fetch_k=top_k * 2
            )
            
            if not results:
                return "No relevant information found in knowledge base."
            
            # Extract comprehensive information from results
            keywords = set()
            technical_terms = set()
            phrases = set()
            skills = set()
            contexts = []
            
            # Common words to filter out (expanded list)
            common_words = {
                'This', 'That', 'With', 'From', 'Have', 'Been', 'Were', 'Their', 
                'About', 'Which', 'Where', 'When', 'What', 'There', 'These', 'Those',
                'Would', 'Could', 'Should', 'Being', 'While', 'During', 'Through',
                'Using', 'Based', 'Used', 'Research', 'Study', 'Results', 'Analysis'
            }
            
            # Technical indicators & skills
            skill_keywords = {'Python', 'Java', 'JavaScript', 'React', 'Node', 'Docker', 'Kubernetes', 'SQL', 'NoSQL', 'Git'}
            
            for i, doc in enumerate(results):
                # Extract single-word keywords and technical terms
                words = doc.page_content.split()
                for j, word in enumerate(words):
                    clean_word = word.strip('.,;:()[]{}"\'!?-')
                    
                    if not clean_word:
                        continue

                    # Extract technical terms (all caps, acronyms)
                    if clean_word.isupper() and len(clean_word) >= 2:
                        technical_terms.add(clean_word)
                    
                    # Extract keywords (capitalized, longer words)
                    elif len(clean_word) > 3 and clean_word[0].isupper() and clean_word not in common_words:
                        keywords.add(clean_word)
                    
                    # Extract known skills (case-insensitive check)
                    for skill in skill_keywords:
                        if clean_word.lower() == skill.lower():
                            skills.add(skill)
                    
                    # Extract multi-word phrases (2nd level concept extraction)
                    if j < len(words) - 1:
                        w2 = words[j+1].strip('.,;:()[]{}\"\'!?-')
                        if clean_word[0].isupper() and w2 and w2[0].isupper():
                            phrases.add(f"{clean_word} {w2}")
                    
                # Store context snippets
                if i < 4:  # Top 4 most relevant diverse snippets
                    context_text = doc.page_content[:400]
                    if len(doc.page_content) > 400:
                        context_text += "..."
                    
                    contexts.append({
                        'text': context_text,
                        'metadata': doc.metadata
                    })
            
            # Format comprehensive response
            response = "### 🧠 Knowledge Base Insights\n\n"
            
            if technical_terms:
                response += "**Technical Areas:** " + ", ".join(sorted(list(technical_terms))[:15]) + "\n"
            
            if skills:
                response += "**Core Skills:** " + ", ".join(sorted(list(skills))) + "\n"
            
            if keywords:
                response += "**Key Concepts:** " + ", ".join(sorted(list(keywords))[:20]) + "\n"
            
            if phrases:
                response += "**Key Phrases:** " + ", ".join(sorted(list(phrases))[:10]) + "\n"
            
            response += "\n---\n**Relevant Context:**\n\n"
            for i, ctx in enumerate(contexts, 1):
                source = ctx['metadata'].get('source', 'Unknown Document')
                doc_type = ctx['metadata'].get('document_type', 'Reference')
                response += f"> **{i}. [{source} ({doc_type})]**\n> {ctx['text']}\n\n"
            
            # Summary
            logger.warning(f"SUCCESS: RAG Extraction complete. Chunks: {len(results)}, Keywords: {len(keywords)}")
            return response
            
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return f"Error during depth-extraction: {str(e)}"
            
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return f"Error extracting keywords: {str(e)}"


# Initialize global extractor instance
_extractor = RAGKeywordExtractor()


@tool("RAG Keyword Extractor")
def rag_keyword_extractor(query: str) -> str:
    """
    Extract relevant keywords and expertise areas from the user's CV, resume, and publications.
    
    Use this tool FIRST before searching ArXiv or the web to identify the user's domain expertise,
    research interests, and technical background. The extracted keywords will guide your research
    to ensure alignment with the user's established expertise.
    
    Example queries:
    - "What are my key research areas and technical expertise?"
    - "What topics have I published about?"
    - "What are my domain specializations?"
    
    Args:
        query: Natural language query about the user's background
        
    Returns:
        Formatted string with extracted keywords, context, and source information
    """
    return _extractor.extract_keywords(query)
