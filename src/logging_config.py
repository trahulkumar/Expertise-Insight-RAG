"""
Logging Configuration for RAG Module

Provides high-level execution status logging (WARNING level and above).
Logs are saved to logs/rag.log for tracking execution status.
"""

import logging
import sys
from pathlib import Path

def setup_logging(log_level=logging.WARNING):
    """
    Configure high-level logging for RAG module
    
    Args:
        log_level: Logging level (default: WARNING for execution status only)
    """
    # Create logs directory
    log_dir = Path(__file__).parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / "rag.log"
    
    # Configure logging format
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Remove existing handlers
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # File handler - WARNING level (execution status)
    file_handler = logging.FileHandler(log_file, mode='a')
    file_handler.setLevel(log_level)
    file_handler.setFormatter(logging.Formatter(log_format, date_format))
    
    # Console handler - INFO level (for user feedback)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format, date_format))
    
    # Configure root logger
    root_logger.setLevel(logging.DEBUG)  # Capture all, filter by handlers
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    return logging.getLogger(__name__)
