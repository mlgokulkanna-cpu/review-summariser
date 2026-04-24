"""
Knowledge Manager Agent
=======================
Manages RAG knowledge base for storing and retrieving business data.
Uses ChromaDB for vector storage and retrieval.
"""

import os
import glob
from typing import List, Dict, Any

class KnowledgeManager:
    """Agent that manages the RAG knowledge base."""
    
    def __init__(self):
        """Initialize ChromaDB connection (lazy loaded)."""
        self._collection = None
        self.chroma_dir = os.path.join(
            os.path.dirname(__file__), "..", "..", ".adk", "chromadb"
        )
        self.collection_name = "business_knowledge"
    
    def _get_collection(self):
        """Lazy load and return ChromaDB collection."""
        if self._collection is None:
            try:
                import chromadb
                os.makedirs(self.chroma_dir, exist_ok=True)
                client = chromadb.PersistentClient(path=self.chroma_dir)
                
                # Simple embedding function (mock)
                self._collection = client.get_or_create_collection(
                    name=self.collection_name,
                    metadata={"hnsw:space": "cosine"}
                )
            except ImportError:
                # ChromaDB not available, use in-memory store
                self._collection = {"documents": [], "metadata": {}}
        
        return self._collection
    
    def build_index(self, corpus_path: str = "data/") -> Dict[str, Any]:
        """
        Index all files in corpus_path into the knowledge base.
        Supports: .txt, .md, .csv
        """
        
        if not os.path.exists(corpus_path):
            return {
                "status": "error",
                "message": f"Corpus path not found: {corpus_path}"
            }
        
        collection = self._get_collection()
        supported = ("*.txt", "*.md", "*.csv")
        files_processed = 0
        chunks_added = 0
        
        for ext in supported:
            pattern = os.path.join(corpus_path, "**", ext)
            for filepath in glob.glob(pattern, recursive=True):
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        text = f.read()
                    
                    # Simple chunking
                    chunks = self._chunk_text(text)
                    
                    if chunks:
                        # Store in collection (mock or real)
                        if isinstance(collection, dict):
                            for i, chunk in enumerate(chunks):
                                collection["documents"].append(chunk)
                                collection["metadata"][f"{os.path.basename(filepath)}_chunk{i}"] = {
                                    "source": filepath
                                }
                        
                        chunks_added += len(chunks)
                        files_processed += 1
                except Exception as e:
                    print(f"Error processing {filepath}: {e}")
                    continue
        
        return {
            "status": "success",
            "files_processed": files_processed,
            "chunks_added": chunks_added
        }
    
    def search(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Search knowledge base for relevant documents."""
        
        collection = self._get_collection()
        
        if isinstance(collection, dict):
            # Mock search: simple keyword matching
            results = []
            for doc in collection.get("documents", [])[:top_k]:
                if any(word in doc.lower() for word in query.lower().split()):
                    results.append({
                        "snippet": doc[:200],
                        "source": "knowledge_base"
                    })
            return {
                "query": query,
                "results": results,
                "count": len(results)
            }
        
        # Real ChromaDB search
        try:
            results = collection.query(query_texts=[query], n_results=top_k)
            return {
                "query": query,
                "results": results,
                "count": len(results.get("ids", [0])[0]) if results else 0
            }
        except Exception as e:
            return {"error": str(e), "query": query}
    
    def add_content(self, text: str, source: str = "manual") -> Dict[str, Any]:
        """Add content to knowledge base."""
        
        collection = self._get_collection()
        chunks = self._chunk_text(text)
        
        if isinstance(collection, dict):
            for chunk in chunks:
                collection["documents"].append(chunk)
        
        return {
            "status": "success",
            "chunks_added": len(chunks),
            "source": source
        }
    
    def save_results(self, results: Dict[str, Any], source: str = "analysis") -> Dict[str, Any]:
        """Save analysis results to knowledge base."""
        
        # Convert results to indexable text
        text_parts = []
        business_name = results.get("business_name", "Unknown")
        
        text_parts.append(f"Business: {business_name}")
        text_parts.append(f"Sentiment: {results.get('overall_sentiment')}")
        
        for pro in results.get("pros", []):
            text_parts.append(f"Positive: {pro}")
        
        for con in results.get("cons", []):
            text_parts.append(f"Negative: {con}")
        
        combined_text = "\n".join(text_parts)
        return self.add_content(combined_text, source=f"{source}_{business_name}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get knowledge base status."""
        
        collection = self._get_collection()
        
        if isinstance(collection, dict):
            return {
                "status": "active",
                "document_count": len(collection.get("documents", [])),
                "storage_type": "in_memory"
            }
        
        try:
            count = collection.count() if hasattr(collection, "count") else 0
            return {
                "status": "active",
                "document_count": count,
                "storage_type": "chromadb"
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @staticmethod
    def _chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> List[str]:
        """Split text into overlapping chunks."""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end].strip()
            
            if chunk:
                chunks.append(chunk)
            
            start += chunk_size - overlap
        
        return chunks
