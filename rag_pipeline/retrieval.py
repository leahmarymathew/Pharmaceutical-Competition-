"""
Document retrieval from vector database
"""
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from langchain.schema import Document
from utils.logger import rag_logger
from utils.performance import measure_latency, StageTimer
from utils.cache import cache_manager
from config import Config


class VectorStore:
    """Vector store interface for Chroma"""
    
    def __init__(self, db_path: str = None, collection_name: str = None):
        self.db_path = db_path or Config.CHROMA_DB_PATH
        self.collection_name = collection_name or Config.COLLECTION_NAME
        
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=self.db_path,
            anonymized_telemetry=False
        )
        self.client = chromadb.Client(settings)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        rag_logger.info(
            f"Vector store initialized",
            extra={"db_path": self.db_path, "collection": self.collection_name}
        )
    
    @measure_latency("vector_store_add")
    def add_documents(self, doc_data: dict) -> None:
        """
        Add documents to vector store
        
        Args:
            doc_data: Dictionary with ids, embeddings, metadatas, documents
        """
        try:
            with StageTimer("vector_store_add_documents"):
                self.collection.upsert(
                    ids=doc_data["ids"],
                    embeddings=doc_data["embeddings"],
                    metadatas=doc_data["metadatas"],
                    documents=doc_data["documents"]
                )
            
            rag_logger.info(
                f"Documents added to vector store",
                extra={"count": len(doc_data["ids"])}
            )
        except Exception as e:
            rag_logger.error(f"Failed to add documents: {e}")
            raise
    
    @measure_latency("vector_store_query")
    def query(self, query_embedding: List[float], top_k: int = None) -> dict:
        """
        Query vector store for similar documents
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            
        Returns:
            Query results with documents and distances
        """
        top_k = top_k or Config.RETRIEVAL_TOP_K
        
        try:
            with StageTimer("vector_store_query_execution"):
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=top_k,
                    include=["embeddings", "documents", "metadatas", "distances"]
                )
            
            # Flatten results (query returns list of lists)
            return {
                "documents": results["documents"][0] if results["documents"] else [],
                "metadatas": results["metadatas"][0] if results["metadatas"] else [],
                "distances": results["distances"][0] if results["distances"] else []
            }
        except Exception as e:
            rag_logger.error(f"Query failed: {e}")
            raise
    
    def get_collection_stats(self) -> dict:
        """Get collection statistics"""
        return {
            "name": self.collection_name,
            "count": self.collection.count(),
            "db_path": self.db_path
        }
    
    def delete_collection(self) -> None:
        """Delete collection"""
        try:
            self.client.delete_collection(name=self.collection_name)
            rag_logger.info(f"Collection deleted: {self.collection_name}")
        except Exception as e:
            rag_logger.error(f"Failed to delete collection: {e}")
            raise


class Retriever:
    """Document retrieval with caching"""
    
    def __init__(self, vector_store: VectorStore = None):
        self.vector_store = vector_store or VectorStore()
    
    @measure_latency("retrieval")
    def retrieve(self, query_embedding: List[float], 
                 top_k: int = None,
                 min_similarity: float = None) -> List[Document]:
        """
        Retrieve documents similar to query
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            min_similarity: Minimum similarity threshold (0-1)
            
        Returns:
            List of Document objects
        """
        min_similarity = min_similarity or Config.SIMILARITY_THRESHOLD
        
        results = self.vector_store.query(query_embedding, top_k)
        
        documents = []
        for doc_text, metadata, distance in zip(
            results["documents"],
            results["metadatas"],
            results["distances"]
        ):
            # Normalize distance to similarity (lower distance = higher similarity)
            similarity = 1 - (distance / 2)  # Chroma returns distances in [0, 2] for cosine
            
            if similarity >= min_similarity:
                doc = Document(
                    page_content=doc_text,
                    metadata={**metadata, "similarity": similarity}
                )
                documents.append(doc)
        
        rag_logger.info(
            f"Retrieval completed",
            extra={
                "top_k": top_k or Config.RETRIEVAL_TOP_K,
                "returned": len(documents),
                "min_similarity": min_similarity
            }
        )
        return documents


# Global instances
_vector_store = None
_retriever = None


def get_vector_store() -> VectorStore:
    """Get or create global vector store"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


def get_retriever() -> Retriever:
    """Get or create global retriever"""
    global _retriever
    if _retriever is None:
        _retriever = Retriever(get_vector_store())
    return _retriever
