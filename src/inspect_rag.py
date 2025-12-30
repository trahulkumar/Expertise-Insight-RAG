"""
RAG Inspection Utility

This script allows you to check the contents of the FAISS vector database,
view sample chunks, and run test queries to verify retrieval quality.

Usage:
    python src/inspect_rag.py
"""

import os
import yaml
from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

# Load environment variables
load_dotenv(Path(__file__).parent.parent / ".env")

# Configure paths
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"

def main():
    print("="*60)
    print("RAG Index Inspector")
    print("="*60)

    # 1. Load Configuration
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading config: {e}")
        return

    # Determine paths
    vector_db_path = os.getenv('VECTOR_DB_DIR') or config['vector_db']['persist_directory']
    if Path(vector_db_path).is_absolute():
        vector_db_dir = Path(vector_db_path)
    else:
        # Check if we are inside the 'rag' folder or the parent
        if Path("rag").exists():
            vector_db_dir = Path("rag") / vector_db_path
        else:
            vector_db_dir = Path(vector_db_path)
    
    index_path = vector_db_dir / "faiss_index"

    print(f"Configured Index Path: {index_path}")

    if not index_path.exists():
        print(f"Error: Index not found at {index_path}")
        print("Please run document ingestion first: .\\scripts\\setup_and_run.bat")
        return

    # 2. Load Index
    print(f"Loading embeddings model: {config['vector_db']['embedding_model']}...")
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name=config['vector_db']['embedding_model']
        )
        
        print("Loading FAISS index...")
        vector_store = FAISS.load_local(
            str(index_path),
            embeddings,
            allow_dangerous_deserialization=True
        )
    except Exception as e:
        print(f"Error loading index: {e}")
        return

    # 3. Display Statistics
    # FAISS in LangChain doesn't have a direct 'len', but we can access the docstore
    try:
        num_docs = len(vector_store.docstore._dict)
        print(f"\nSUCCESS: Index loaded successfully.")
        print(f"Total Chunks Ingested: {num_docs}")
    except:
        print("\nSUCCESS: Index loaded, but could not determine total count directly.")

    # 4. Show Sample Content
    print("\n" + "-"*30)
    print("Sample Content (Top 3 Chunks):")
    print("-"*30)
    
    # We can retrieve all docs or just use a dummy search
    try:
        # Performing a generic search to get some results
        samples = vector_store.similarity_search("", k=3)
        for i, doc in enumerate(samples, 1):
            print(f"\n[Chunk {i}]")
            print(f"Source: {doc.metadata.get('source', 'Unknown')}")
            print(f"Type: {doc.metadata.get('document_type', 'Unknown')}")
            content = doc.page_content[:200].replace('\n', ' ')
            print(f"Content: {content}...")
    except Exception as e:
        print(f"Could not retrieve samples: {e}")

    # 5. Interactive Test Query
    print("\n" + "-"*30)
    print("Test Search")
    print("-"*30)
    
    # Check if running in a background command environment where input might hang
    if os.environ.get('NON_INTERACTIVE') == '1':
        query = "artificial intelligence" # Default test query for verification
        print(f"Non-interactive mode. Using default test query: '{query}'")
    else:
        try:
            query = input("Enter a test query to search your documents (or enter to skip): ")
        except EOFError:
            query = ""
    if query.strip():
        print(f"\nSearching for: '{query}'...")
        results = vector_store.similarity_search_with_score(query, k=3)
        for i, (doc, score) in enumerate(results, 1):
            print(f"\nResult {i} (Distance Score: {score:.4f})")
            print(f"Source: {doc.metadata.get('source', 'Unknown')}")
            print(f"Content: {doc.page_content[:300]}...")
    
    print("\n" + "="*60)
    print("Inspection Complete")
    print("="*60)

if __name__ == "__main__":
    main()
