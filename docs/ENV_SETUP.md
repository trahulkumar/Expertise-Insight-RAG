# Environment Configuration Guide

## Overview

Personal directory paths are now stored in a `.env` file for better security and portability. This keeps sensitive paths out of version control.

## Setup

### 1. Copy the Example File

```powershell
# From rag directory
cp .env.example .env
```

### 2. Edit .env with Your Paths

Open `.env` and update with your actual paths:

```env
# Vector Database Directory
VECTOR_DB_DIR=C:/Users/YOUR_USERNAME/Documents/Git/personal_RAG/data/vector_db

# Personal Documents Directory
PERSONAL_DOCS_DIR=C:/Users/YOUR_USERNAME/Documents/Git/personal_RAG/data/personal_docs
```

### 3. Run Setup

```powershell
.\scripts\setup_and_run.ps1
```

## How It Works

### Priority Order

The system checks for paths in this order:

1. **Environment variables** (from `.env` file) - **Highest priority**
2. **Config.yaml** - Fallback to relative paths
3. **Relative resolution** - Resolved from project root

### Example

```python
# Checks VECTOR_DB_DIR env var first
vector_db_path = os.getenv('VECTOR_DB_DIR') or config['vector_db']['persist_directory']
```

## Files

### .env (gitignored)
Your actual local paths - **NOT committed to git**

### .env.example (committed)
Template with placeholder paths - **Safe to commit**

### config/config.yaml
Now uses relative paths as fallback:
```yaml
vector_db:
  persist_directory: "data/vector_db"  # Relative path
```

## Benefits

✅ **Security** - Personal paths not in version control  
✅ **Portability** - Easy to share project  
✅ **Flexibility** - Each developer can use different paths  
✅ **Clean commits** - No accidental path leaks  

## Troubleshooting

**"Module not found: dotenv"**
- Run: `uv pip install python-dotenv`
- Or: `.\scripts\setup_and_run.ps1` (installs automatically)

**Paths not loading**
- Check `.env` file exists in `rag/` directory
- Verify paths use forward slashes: `C:/Users/...`
- Ensure no quotes around values in `.env`
