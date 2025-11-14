"""
Memory Service - Vector Intelligence with ChromaDB and SentenceTransformers
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import numpy as np

try:
    import chromadb
    from chromadb.config import Settings
    from sentence_transformers import SentenceTransformer
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    print("Warning: ChromaDB or SentenceTransformers not available. Memory service will run in fallback mode.")

from ..utils.logger import get_logger


class MemoryService:
    """
    Memory Service - Contextual Memory for Provider Validation
    
    Features:
    - Vector embeddings using SentenceTransformers (MiniLM)
    - ChromaDB for local vector storage
    - Semantic search for similar providers
    - Reuse prior validation knowledge
    - No cloud dependencies (fully local)
    """
    
    def __init__(self, persist_directory: str = "./data/chroma_db"):
        self.logger = get_logger("memory_service")
        self.persist_directory = persist_directory
        
        # Initialize fallback memory first (always needed)
        self.fallback_memory: Dict[str, Any] = {}
        
        # Initialize components
        if CHROMA_AVAILABLE:
            self._initialize_chroma()
            self._initialize_embeddings()
        else:
            self.logger.warning("Running in fallback mode without vector database")
            self.chroma_client = None
            self.collection = None
            self.embedding_model = None
        
        self.logger.info("Memory Service initialized")
    
    def _initialize_chroma(self):
        """Initialize ChromaDB client."""
        try:
            # Use new ChromaDB API
            self.chroma_client = chromadb.PersistentClient(
                path=self.persist_directory
            )
            
            # Get or create collection
            self.collection = self.chroma_client.get_or_create_collection(
                name="provider_validations",
                metadata={"hnsw:space": "cosine"}
            )
            
            self.logger.info(f"ChromaDB initialized with {self.collection.count()} existing memories")
        except Exception as e:
            self.logger.error(f"Error initializing ChromaDB: {e}")
            self.chroma_client = None
            self.collection = None
    
    def _initialize_embeddings(self):
        """Initialize SentenceTransformer embedding model."""
        try:
            # Use lightweight MiniLM model (free, open-source)
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            self.logger.info("SentenceTransformer model loaded (all-MiniLM-L6-v2)")
        except Exception as e:
            self.logger.error(f"Error loading embedding model: {e}")
            self.embedding_model = None
    
    async def store_validation_memory(self, provider_id: str, provider_data: Dict[str, Any], 
                                     validation_results: Dict[str, Any]):
        """
        Store validation memory for a provider.
        
        Args:
            provider_id: Unique provider identifier
            provider_data: Provider information
            validation_results: Validation results
        """
        if not CHROMA_AVAILABLE or self.collection is None:
            # Fallback to simple dict storage
            self.fallback_memory[provider_id] = {
                "provider_data": provider_data,
                "validation_results": validation_results,
                "timestamp": datetime.utcnow().isoformat()
            }
            return
        
        try:
            # Create text representation for embedding
            text = self._create_provider_text(provider_data)
            
            # Generate embedding
            embedding = self.embedding_model.encode(text).tolist()
            
            # Store in ChromaDB
            self.collection.add(
                embeddings=[embedding],
                documents=[text],
                metadatas=[{
                    "provider_id": provider_id,
                    "name": provider_data.get("name", ""),
                    "npi": provider_data.get("npi", ""),
                    "specialty": provider_data.get("specialty", ""),
                    "confidence": validation_results.get("overall_confidence", 0.0),
                    "timestamp": datetime.utcnow().isoformat()
                }],
                ids=[f"{provider_id}_{int(datetime.utcnow().timestamp())}"]
            )
            
            self.logger.info(f"Stored validation memory for provider {provider_id}")
        except Exception as e:
            self.logger.error(f"Error storing memory: {e}")
    
    async def recall_similar_providers(self, provider_data: Dict[str, Any], 
                                       top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Recall similar providers from memory.
        
        Args:
            provider_data: Provider to find similar matches for
            top_k: Number of similar providers to return
            
        Returns:
            List of similar provider memories
        """
        if not CHROMA_AVAILABLE or self.collection is None:
            # Fallback mode - return empty list or simple matching
            return []
        
        try:
            # Create text representation
            text = self._create_provider_text(provider_data)
            
            # Generate embedding
            query_embedding = self.embedding_model.encode(text).tolist()
            
            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            # Format results
            similar_providers = []
            if results and results['metadatas']:
                for metadata, distance in zip(results['metadatas'][0], results['distances'][0]):
                    similar_providers.append({
                        "provider_id": metadata.get("provider_id"),
                        "name": metadata.get("name"),
                        "npi": metadata.get("npi"),
                        "specialty": metadata.get("specialty"),
                        "confidence": metadata.get("confidence"),
                        "similarity_score": 1 - distance,  # Convert distance to similarity
                        "timestamp": metadata.get("timestamp")
                    })
            
            self.logger.info(f"Found {len(similar_providers)} similar providers")
            return similar_providers
        except Exception as e:
            self.logger.error(f"Error recalling similar providers: {e}")
            return []
    
    async def get_validation_insights(self, provider_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get validation insights based on similar providers.
        
        Args:
            provider_data: Provider to get insights for
            
        Returns:
            Validation insights
        """
        # Recall similar providers
        similar = await self.recall_similar_providers(provider_data, top_k=10)
        
        if not similar:
            return {
                "has_insights": False,
                "message": "No similar providers found in memory"
            }
        
        # Analyze similar providers
        confidences = [p["confidence"] for p in similar]
        avg_confidence = np.mean(confidences) if confidences else 0.0
        
        # Identify common patterns
        specialties = [p.get("specialty") for p in similar if p.get("specialty")]
        common_specialty = max(set(specialties), key=specialties.count) if specialties else None
        
        return {
            "has_insights": True,
            "similar_count": len(similar),
            "avg_confidence": avg_confidence,
            "confidence_range": [min(confidences), max(confidences)] if confidences else [0, 0],
            "common_specialty": common_specialty,
            "recommendations": self._generate_recommendations(similar, provider_data)
        }
    
    def _create_provider_text(self, provider_data: Dict[str, Any]) -> str:
        """Create text representation of provider for embedding."""
        parts = []
        
        if provider_data.get("name"):
            parts.append(f"Name: {provider_data['name']}")
        
        if provider_data.get("npi"):
            parts.append(f"NPI: {provider_data['npi']}")
        
        if provider_data.get("specialty"):
            parts.append(f"Specialty: {provider_data['specialty']}")
        
        if provider_data.get("credentials"):
            parts.append(f"Credentials: {provider_data['credentials']}")
        
        if provider_data.get("address"):
            parts.append(f"Address: {provider_data['address']}")
        
        if provider_data.get("hospital_affiliation"):
            parts.append(f"Affiliation: {provider_data['hospital_affiliation']}")
        
        return " | ".join(parts)
    
    def _generate_recommendations(self, similar_providers: List[Dict[str, Any]], 
                                 provider_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on similar providers."""
        recommendations = []
        
        if not similar_providers:
            return recommendations
        
        # Check if similar providers have high confidence
        high_confidence_count = sum(1 for p in similar_providers if p["confidence"] > 0.8)
        if high_confidence_count > len(similar_providers) * 0.7:
            recommendations.append(
                f"Similar providers show high confidence ({high_confidence_count}/{len(similar_providers)}). "
                "This provider likely has good data quality."
            )
        
        # Check similarity scores
        high_similarity = sum(1 for p in similar_providers if p.get("similarity_score", 0) > 0.85)
        if high_similarity >= 3:
            recommendations.append(
                f"Found {high_similarity} highly similar providers. "
                "Consider reusing validation patterns."
            )
        
        return recommendations
    
    async def clear_old_memories(self, days: int = 30):
        """
        Clear memories older than specified days.
        
        Args:
            days: Number of days to keep
        """
        if not CHROMA_AVAILABLE or self.collection is None:
            self.logger.info("Memory clearing not available in fallback mode")
            return
        
        try:
            cutoff = datetime.utcnow().timestamp() - (days * 24 * 3600)
            
            # Get all items
            all_items = self.collection.get()
            
            # Find old items
            old_ids = []
            for idx, metadata in enumerate(all_items['metadatas']):
                timestamp = metadata.get("timestamp", "")
                if timestamp:
                    item_time = datetime.fromisoformat(timestamp).timestamp()
                    if item_time < cutoff:
                        old_ids.append(all_items['ids'][idx])
            
            # Delete old items
            if old_ids:
                self.collection.delete(ids=old_ids)
                self.logger.info(f"Cleared {len(old_ids)} old memories")
        except Exception as e:
            self.logger.error(f"Error clearing old memories: {e}")
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory service statistics."""
        if not CHROMA_AVAILABLE or self.collection is None:
            return {
                "mode": "fallback",
                "total_memories": len(self.fallback_memory),
                "chroma_available": False
            }
        
        try:
            count = self.collection.count()
            return {
                "mode": "vector_db",
                "total_memories": count,
                "chroma_available": True,
                "persist_directory": self.persist_directory,
                "embedding_model": "all-MiniLM-L6-v2"
            }
        except Exception as e:
            self.logger.error(f"Error getting memory stats: {e}")
            return {
                "mode": "error",
                "error": str(e)
            }


# Singleton instance
_memory_service_instance: Optional[MemoryService] = None


def get_memory_service(persist_directory: str = "./data/chroma_db") -> MemoryService:
    """Get or create memory service singleton."""
    global _memory_service_instance
    if _memory_service_instance is None:
        _memory_service_instance = MemoryService(persist_directory)
    return _memory_service_instance

