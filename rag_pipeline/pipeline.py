"""
RAG Pipeline orchestration
"""
from typing import List, Dict, Optional
from langchain.schema import Document
from rag_pipeline.ingestion import DocumentIngester, DocumentPreprocessor
from rag_pipeline.embeddings import embedding_manager
from rag_pipeline.retrieval import get_retriever, get_vector_store
from rag_pipeline.generation import get_llm_generator, ResponseComposer
from utils.logger import rag_logger
from utils.performance import measure_latency, StageTimer
from config import Config


class RAGPipeline:
    """Main RAG pipeline"""
    
    def __init__(self):
        self.ingester = DocumentIngester()
        self.preprocessor = DocumentPreprocessor()
        self.embeddings = embedding_manager
        self.vector_store = get_vector_store()
        self.retriever = get_retriever()
        self.generator = get_llm_generator()
    
    @measure_latency("data_pipeline")
    def ingest_and_index(self, file_path: str, file_type: str = None) -> Dict:
        """
        Ingest documents and add to vector store
        
        Args:
            file_path: Path to file or directory
            file_type: Type of file (csv, json, txt)
            
        Returns:
            Ingestion statistics
        """
        stats = {
            "ingestion": 0,
            "preprocessing": 0,
            "embedding": 0,
            "indexing": 0
        }
        
        try:
            # Ingestion stage
            with StageTimer("data_ingestion"):
                if file_type == "csv":
                    documents = self.ingester.ingest_csv(file_path)
                elif file_type == "json":
                    documents = self.ingester.ingest_json(file_path)
                elif file_type == "txt":
                    documents = self.ingester.ingest_text(file_path)
                else:
                    documents = self.ingester.ingest_directory(file_path)
            
            stats["ingestion"] = len(documents)
            rag_logger.info(f"Ingestion completed: {len(documents)} documents")
            
            # Preprocessing
            with StageTimer("data_preprocessing"):
                documents = self.preprocessor.chunk_documents(documents)
                documents = self.preprocessor.enrich_metadata(documents, file_type)
            
            stats["preprocessing"] = len(documents)
            rag_logger.info(f"Preprocessing completed: {len(documents)} chunks")
            
            # Embedding
            with StageTimer("data_embedding"):
                doc_data = self.embeddings.embed_documents(documents)
            
            stats["embedding"] = len(doc_data["ids"])
            rag_logger.info(f"Embedding completed: {len(doc_data['ids'])} embeddings")
            
            # Indexing
            with StageTimer("data_indexing"):
                self.vector_store.add_documents(doc_data)
            
            stats["indexing"] = len(doc_data["ids"])
            rag_logger.info(f"Indexing completed: {len(doc_data['ids'])} documents indexed")
            
        except Exception as e:
            rag_logger.error(f"Pipeline failed: {e}")
            raise
        
        return stats
    
    @measure_latency("rag_query")
    def query(self, query_text: str, top_k: int = None) -> Dict:
        """
        Execute RAG query
        
        Args:
            query_text: Query text
            top_k: Number of results
            
        Returns:
            Query results with context and generation
        """
        top_k = top_k or Config.RETRIEVAL_TOP_K
        
        try:
            # Encode query
            with StageTimer("query_embedding"):
                query_embedding = self.embeddings.embed_query(query_text)
            
            # Retrieve
            with StageTimer("document_retrieval"):
                documents = self.retriever.retrieve(query_embedding, top_k)
            
            context = [doc.page_content for doc in documents]
            
            # Generate
            with StageTimer("response_generation"):
                response = self.generator.generate(query_text, "\n---\n".join(context))
            
            result = {
                "query": query_text,
                "retrieved_docs": len(documents),
                "context": context,
                "response": response,
                "documents": [{
                    "content": doc.page_content,
                    "metadata": doc.metadata
                } for doc in documents]
            }
            
            rag_logger.info(
                f"Query completed",
                extra={"query": query_text, "results": len(documents)}
            )
            
            return result
        except Exception as e:
            rag_logger.error(f"Query failed: {e}")
            raise
    
    def get_stats(self) -> Dict:
        """Get pipeline statistics"""
        return {
            "vector_store": self.vector_store.get_collection_stats(),
            "cache": getattr(self.embeddings.embeddings, 'get_stats', lambda: {})()
        }


# Global instance
_pipeline = None


def get_pipeline() -> RAGPipeline:
    """Get or create global RAG pipeline"""
    global _pipeline
    if _pipeline is None:
        _pipeline = RAGPipeline()
    return _pipeline
