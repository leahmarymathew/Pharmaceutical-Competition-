"""
Document ingestion and preprocessing
"""
import csv
import json
import os
from typing import List, Dict, Any
from langchain.schema import Document
from utils.logger import rag_logger
from utils.performance import measure_latency, batch_process, StageTimer
from config import Config


class DocumentIngester:
    """Ingest and preprocess documents"""
    
    @staticmethod
    @measure_latency("document_ingestion")
    def ingest_csv(file_path: str, metadata_cols: List[str] = None) -> List[Document]:
        """
        Ingest CSV file as documents
        
        Args:
            file_path: Path to CSV file
            metadata_cols: Columns to use as metadata
            
        Returns:
            List of Document objects
        """
        documents = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for idx, row in enumerate(reader):
                    content = " ".join([f"{k}: {v}" for k, v in row.items() 
                                       if k not in (metadata_cols or [])])
                    
                    metadata = {"source": file_path, "row": idx}
                    if metadata_cols:
                        metadata.update({k: row.get(k) for k in metadata_cols})
                    
                    doc = Document(page_content=content, metadata=metadata)
                    documents.append(doc)
            
            rag_logger.info(
                f"CSV ingestion completed",
                extra={"file": file_path, "documents": len(documents)}
            )
        except Exception as e:
            rag_logger.error(f"CSV ingestion failed: {e}", extra={"file": file_path})
            raise
        
        return documents
    
    @staticmethod
    @measure_latency("document_ingestion")
    def ingest_json(file_path: str, text_field: str = "text") -> List[Document]:
        """
        Ingest JSON file as documents
        
        Args:
            file_path: Path to JSON file
            text_field: Field to use as document content
            
        Returns:
            List of Document objects
        """
        documents = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            items = data if isinstance(data, list) else [data]
            
            for idx, item in enumerate(items):
                content = item.get(text_field, json.dumps(item))
                metadata = {"source": file_path, "index": idx}
                metadata.update({k: v for k, v in item.items() if k != text_field})
                
                doc = Document(page_content=content, metadata=metadata)
                documents.append(doc)
            
            rag_logger.info(
                f"JSON ingestion completed",
                extra={"file": file_path, "documents": len(documents)}
            )
        except Exception as e:
            rag_logger.error(f"JSON ingestion failed: {e}", extra={"file": file_path})
            raise
        
        return documents
    
    @staticmethod
    @measure_latency("document_ingestion")
    def ingest_text(file_path: str) -> List[Document]:
        """
        Ingest text file as document
        
        Args:
            file_path: Path to text file
            
        Returns:
            List with single Document object
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            doc = Document(page_content=content, metadata={"source": file_path})
            rag_logger.info(f"Text ingestion completed", extra={"file": file_path})
            return [doc]
        except Exception as e:
            rag_logger.error(f"Text ingestion failed: {e}", extra={"file": file_path})
            raise
    
    @staticmethod
    def ingest_directory(dir_path: str) -> List[Document]:
        """
        Ingest all supported files from directory
        
        Args:
            dir_path: Path to directory
            
        Returns:
            List of Document objects
        """
        documents = []
        
        for filename in os.listdir(dir_path):
            file_path = os.path.join(dir_path, filename)
            
            if not os.path.isfile(file_path):
                continue
            
            try:
                if filename.endswith('.csv'):
                    documents.extend(DocumentIngester.ingest_csv(file_path))
                elif filename.endswith('.json'):
                    documents.extend(DocumentIngester.ingest_json(file_path))
                elif filename.endswith('.txt'):
                    documents.extend(DocumentIngester.ingest_text(file_path))
            except Exception as e:
                rag_logger.warning(f"Skipped {filename}: {e}")
        
        return documents


class DocumentPreprocessor:
    """Preprocess documents for embedding"""
    
    @staticmethod
    def chunk_documents(documents: List[Document], 
                       chunk_size: int = None, 
                       chunk_overlap: int = None) -> List[Document]:
        """
        Split documents into chunks
        
        Args:
            documents: List of documents
            chunk_size: Size of chunks
            chunk_overlap: Overlap between chunks
            
        Returns:
            List of chunked documents
        """
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        
        chunk_size = chunk_size or Config.CHUNK_SIZE
        chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP
        
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )
        
        chunked = []
        for doc in documents:
            with StageTimer("document_chunking"):
                chunks = splitter.split_documents([doc])
                chunked.extend(chunks)
        
        rag_logger.info(
            f"Document chunking completed",
            extra={"original": len(documents), "chunked": len(chunked)}
        )
        return chunked
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        import re
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep alphanumeric and spaces
        text = re.sub(r'[^a-zA-Z0-9\s:.,;-]', '', text)
        
        return text.strip()
    
    @staticmethod
    def enrich_metadata(documents: List[Document], 
                       source_type: str = None) -> List[Document]:
        """Enrich document metadata"""
        for doc in documents:
            doc.metadata["processed_at"] = str(DocumentPreprocessor._get_timestamp())
            if source_type:
                doc.metadata["source_type"] = source_type
        
        return documents
    
    @staticmethod
    def _get_timestamp() -> str:
        from datetime import datetime
        return datetime.utcnow().isoformat()
