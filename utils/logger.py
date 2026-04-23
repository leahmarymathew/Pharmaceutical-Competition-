"""
Structured logging setup for the platform
"""
import logging
import json
import sys
import os
from datetime import datetime
from pythonjsonlogger import jsonlogger
from config import Config


class JSONFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional context"""
    
    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)
        log_record["timestamp"] = datetime.utcnow().isoformat()
        log_record["level"] = record.levelname
        log_record["module"] = record.module
        log_record["function"] = record.funcName
        log_record["line"] = record.lineno


def setup_logger(name: str, log_level: str = None) -> logging.Logger:
    """
    Setup a logger with structured JSON output
    
    Args:
        name: Logger name
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        log_level = log_level or Config.LOG_LEVEL
        logger.setLevel(getattr(logging, log_level))
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level))
        
        # File handler
        os.makedirs(Config.LOGS_DIR, exist_ok=True)
        file_handler = logging.FileHandler(
            os.path.join(Config.LOGS_DIR, f"{name}.log")
        )
        file_handler.setLevel(getattr(logging, log_level))
        
        # JSON formatter
        formatter = JSONFormatter()
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger


# Global loggers
app_logger = setup_logger("app")
rag_logger = setup_logger("rag_pipeline")
analysis_logger = setup_logger("analysis")
api_logger = setup_logger("api")
performance_logger = setup_logger("performance")
