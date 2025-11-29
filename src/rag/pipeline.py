"""
Complete RAG pipeline combining retrieval and generation.
"""

import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
from src.retrieval.bm25_retriever import BM25Retriever
try:
    from src.retrieval.embedding_retriever_improved import EmbeddingRetrieverImproved as EmbeddingRetriever
except ImportError:
    from src.retrieval.embedding_retriever import EmbeddingRetriever
from src.retrieval.hybrid_retriever import HybridRetriever
from src.rag.generator import RecipeGenerator
from dotenv import load_dotenv

load_dotenv()


class RecipeRAGPipeline:
    """Complete RAG pipeline for recipe assistant."""
    
    def __init__(
        self,
        retrieval_method: str = "hybrid",
        config_path: str = "config.yaml"
    ):
        """
        Initialize RAG pipeline.
        
        Args:
            retrieval_method: One of "bm25", "embedding", or "hybrid"
            config_path: Path to configuration file
        """
        self.retrieval_method = retrieval_method
        
        # Load config
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Load indices
        self._load_indices()
        
        # Initialize generator
        self.generator = RecipeGenerator(
            model=self.config['openai']['model'],
            temperature=self.config['openai']['temperature'],
            max_tokens=self.config['openai']['max_tokens']
        )
    
    def _load_indices(self):
        """Load retrieval indices."""
        index_dir = Path(self.config['data']['index_dir'])
        
        # Load retrievers based on method
        # Note: Each retriever loads its own chunks from the saved index files
        # This is much faster than loading the full dataset
        if self.retrieval_method in ["bm25", "hybrid"]:
            bm25_path = index_dir / "bm25_retriever.pkl"
            if not bm25_path.exists():
                raise FileNotFoundError(
                    f"BM25 index not found: {bm25_path}. "
                    "Please run build_indices.py first."
                )
            print("Loading BM25 index...")
            self.bm25_retriever = BM25Retriever()
            self.bm25_retriever.load(str(bm25_path))
            print(f"BM25 loaded: {len(self.bm25_retriever.chunks)} chunks")
        
        if self.retrieval_method in ["embedding", "hybrid"]:
            embedding_path = index_dir / "embedding_retriever.pkl"
            if not embedding_path.exists():
                raise FileNotFoundError(
                    f"Embedding index not found: {embedding_path}. "
                    "Please run build_indices.py first."
                )
            print("Loading embedding index (this may take a moment)...")
            self.embedding_retriever = EmbeddingRetriever()
            self.embedding_retriever.load(str(embedding_path))
            print(f"Embedding loaded: {len(self.embedding_retriever.chunks)} chunks")
        
        # Initialize retriever
        if self.retrieval_method == "bm25":
            self.retriever = self.bm25_retriever
        elif self.retrieval_method == "embedding":
            self.retriever = self.embedding_retriever
        elif self.retrieval_method == "hybrid":
            self.retriever = HybridRetriever(
                self.bm25_retriever,
                self.embedding_retriever,
                bm25_weight=self.config['retrieval']['bm25_weight'],
                embedding_weight=self.config['retrieval']['embedding_weight']
            )
        else:
            raise ValueError(
                f"Unknown retrieval method: {self.retrieval_method}. "
                "Must be one of: bm25, embedding, hybrid"
            )
    
    def query(self, query: str, top_k: Optional[int] = None) -> Dict[str, Any]:
        """
        Process a query and return response.
        
        Args:
            query: User's question
            top_k: Number of chunks to retrieve (defaults to config value)
        
        Returns:
            Dictionary with response, sources, and metadata
        """
        if top_k is None:
            top_k = self.config['retrieval']['top_k']
        
        # Retrieve relevant chunks
        retrieved_chunks = self.retriever.retrieve(query, top_k=top_k)
        
        # Generate response
        result = self.generator.generate(query, retrieved_chunks)
        
        # Add metadata
        result['query'] = query
        result['retrieval_method'] = self.retrieval_method
        result['num_retrieved'] = len(retrieved_chunks)
        
        return result
    
    def format_response(self, result: Dict[str, Any]) -> str:
        """Format result for user-friendly display."""
        output = []
        
        # Add confirmation
        output.append(f"Query: {result['query']}\n")
        output.append("=" * 50 + "\n")
        
        # Add response
        output.append(result['response'])
        output.append("\n")
        
        # Add sources
        if result['sources']:
            output.append("\n" + "=" * 50)
            output.append("Sources:")
            output.append("=" * 50 + "\n")
            for i, source in enumerate(result['sources'], 1):
                output.append(f"{i}. {source['title']}")
                output.append(f"   Source: {source.get('source', 'Unknown')}")
                output.append(f"   Ingredients: {source['ingredients'][:100]}...")
                output.append(f"   Relevance Score: {source['score']:.3f}\n")
        
        return "\n".join(output)

