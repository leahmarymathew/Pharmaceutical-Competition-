"""
Configuration management for the Pharmaceutical Competition Intelligence Platform
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""
    
    # Flask settings
    DEBUG = os.getenv("FLASK_DEBUG", False)
    TESTING = os.getenv("FLASK_TESTING", False)
    HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    PORT = int(os.getenv("FLASK_PORT", 5000))
    
    # LLM settings
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-test-key")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
    TEMPERATURE = float(os.getenv("TEMPERATURE", 0.7))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", 1000))
    
    # Chroma settings
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    COLLECTION_NAME = os.getenv("COLLECTION_NAME", "pharmaceuticals")
    
    # Embedding settings
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))
    
    # Retrieval settings
    RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", 5))
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", 0.6))
    
    # Caching settings
    USE_CACHE = os.getenv("USE_CACHE", "true").lower() == "true"
    CACHE_TTL = int(os.getenv("CACHE_TTL", 3600))
    USE_REDIS = os.getenv("USE_REDIS", "false").lower() == "true"
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB = int(os.getenv("REDIS_DB", 0))
    
    # Performance settings
    BATCH_SIZE = int(os.getenv("BATCH_SIZE", 32))
    ENABLE_PROFILING = os.getenv("ENABLE_PROFILING", "true").lower() == "true"
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", 4))
    
    # Scoring weights
    COMPETITION_WEIGHT = float(os.getenv("COMPETITION_WEIGHT", 1.0))
    MARKET_WEIGHT = float(os.getenv("MARKET_WEIGHT", 1.0))
    RISK_WEIGHT = float(os.getenv("RISK_WEIGHT", 1.0))
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = os.getenv("LOG_FORMAT", "json")
    
    # Paths
    DATA_DIR = os.getenv("DATA_DIR", "./data")
    LOGS_DIR = os.getenv("LOGS_DIR", "./logs")


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = False
    TESTING = True
    CHROMA_DB_PATH = "./chroma_db_test"


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False


def get_config(env="development"):
    """Get configuration object based on environment"""
    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }
    return config_map.get(env, DevelopmentConfig)
