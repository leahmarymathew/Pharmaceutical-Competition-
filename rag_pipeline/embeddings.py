"""
Embedding generation and management
"""
from typing import List, Optional
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document
from utils.logger import rag_logger
from utils.performance import measure_latency, batch_process, StageTimer
from utils.cache import cache_manager
from config import Config


class EmbeddingManager:
    """Manage document embeddings"""
    
    _instance = None
    _embeddings = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._embeddings = HuggingFaceEmbeddings(model_name=Config.EMBEDDING_MODEL)
        return cls._instance
    
    @property
    def embeddings(self):
        return self._embeddings
    
    @measure_latency("embedding_generation")
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for texts
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        
        # Process in batches for efficiency
        for batch in batch_process(texts, Config.BATCH_SIZE):
            with StageTimer("embedding_batch"):
                batch_embeddings = self.embeddings.embed_documents(batch)
                embeddings.extend(batch_embeddings)
        
        rag_logger.info(
            f"Embedding generation completed",
            extra={"texts": len(texts), "batches": len(texts) // Config.BATCH_SIZE + 1}
        )
        return embeddings
    
    @measure_latency("embedding_generation")
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embedding for query
        
        Args:
            query: Query text
            
        Returns:
            Embedding vector
        """
        cache_key = cache_manager.cache._generate_key("embedding:query", query)
        cached = cache_manager.get(cache_key)
        
        if cached:
            rag_logger.info("Query embedding retrieved from cache")
            return cached
        
        embedding = self.embeddings.embed_query(query)
        cache_manager.set(cache_key, embedding)
        
        return embedding
    
    @measure_latency("embedding_generation")
    def embed_documents(self, documents: List[Document]) -> dict:
        """
        Generate embeddings for documents
        
        Args:
            documents: List of Document objects
            
        Returns:
            Dictionary with ids, embeddings, and metadatas
        """
        texts = [doc.page_content for doc in documents]
        embeddings = self.embed_texts(texts)
        
        result = {
            "ids": [f"doc_{i}" for i in range(len(documents))],
            "embeddings": embeddings,
            "metadatas": [doc.metadata for doc in documents],
            "documents": texts
        }
        
        return result


class EmbeddingCache:
    """Cache for embeddings"""
    
    @staticmethod
    def get_cached_embedding(text: str) -> Optional[List[float]]:
        """Get cached embedding for text"""
        key = cache_manager.cache._generate_key("embedding", text)
        return cache_manager.get(key)
    
    @staticmethod
    def cache_embedding(text: str, embedding: List[float]) -> None:
        """Cache embedding for text"""
        key = cache_manager.cache._generate_key("embedding", text)
        cache_manager.set(key, embedding)


# Global embedding manager
embedding_manager = EmbeddingManager()
