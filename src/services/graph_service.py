"""
Graph Service - Knowledge Graph Reasoning with NetworkX
"""

import asyncio
from typing import List, Dict, Any, Optional, Set, Tuple
from datetime import datetime
from collections import defaultdict

try:
    import networkx as nx
    import matplotlib
    matplotlib.use('Agg')  # Non-interactive backend
    import matplotlib.pyplot as plt
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    print("Warning: NetworkX not available. Graph service will run in fallback mode.")

from ..utils.logger import get_logger


class GraphService:
    """
    Graph Service - Knowledge Graph for Provider Relationships
    
    Features:
    - Provider → Hospital → Region relationship modeling
    - Duplicate detection via graph analysis
    - Affiliation network analysis
    - Specialty clustering
    - Reliability propagation
    - Free/local NetworkX implementation
    """
    
    def __init__(self):
        self.logger = get_logger("graph_service")
        
        if NETWORKX_AVAILABLE:
            # Initialize directed graph
            self.graph = nx.DiGraph()
            self.logger.info("NetworkX graph initialized")
        else:
            self.graph = None
            self.logger.warning("Running in fallback mode without graph capabilities")
            # Simple fallback storage
            self.fallback_nodes = {}
            self.fallback_edges = []
    
    async def add_provider(self, provider_id: str, provider_data: Dict[str, Any]):
        """
        Add provider node to graph.
        
        Args:
            provider_id: Unique provider identifier
            provider_data: Provider information
        """
        if not NETWORKX_AVAILABLE or self.graph is None:
            self.fallback_nodes[provider_id] = provider_data
            return
        
        try:
            self.graph.add_node(
                provider_id,
                node_type="provider",
                name=provider_data.get("name", ""),
                npi=provider_data.get("npi", ""),
                specialty=provider_data.get("specialty", ""),
                confidence=provider_data.get("confidence", 0.0),
                timestamp=datetime.utcnow().isoformat()
            )
            
            # Add relationships
            await self._add_provider_relationships(provider_id, provider_data)
            
            self.logger.debug(f"Added provider node: {provider_id}")
        except Exception as e:
            self.logger.error(f"Error adding provider: {e}")
    
    async def _add_provider_relationships(self, provider_id: str, provider_data: Dict[str, Any]):
        """Add relationships for a provider."""
        if not NETWORKX_AVAILABLE or self.graph is None:
            return
        
        try:
            # Add hospital affiliation
            if provider_data.get("hospital_affiliation"):
                hospital_id = f"hospital_{provider_data['hospital_affiliation']}"
                
                # Add hospital node if not exists
                if not self.graph.has_node(hospital_id):
                    self.graph.add_node(
                        hospital_id,
                        node_type="hospital",
                        name=provider_data['hospital_affiliation']
                    )
                
                # Add edge
                self.graph.add_edge(
                    provider_id,
                    hospital_id,
                    relationship="affiliated_with",
                    weight=1.0
                )
            
            # Add specialty node
            if provider_data.get("specialty"):
                specialty_id = f"specialty_{provider_data['specialty']}"
                
                # Add specialty node if not exists
                if not self.graph.has_node(specialty_id):
                    self.graph.add_node(
                        specialty_id,
                        node_type="specialty",
                        name=provider_data['specialty']
                    )
                
                # Add edge
                self.graph.add_edge(
                    provider_id,
                    specialty_id,
                    relationship="practices",
                    weight=1.0
                )
            
            # Add region/location node
            if provider_data.get("state"):
                region_id = f"region_{provider_data['state']}"
                
                # Add region node if not exists
                if not self.graph.has_node(region_id):
                    self.graph.add_node(
                        region_id,
                        node_type="region",
                        name=provider_data['state']
                    )
                
                # Add edge
                self.graph.add_edge(
                    provider_id,
                    region_id,
                    relationship="located_in",
                    weight=1.0
                )
        except Exception as e:
            self.logger.error(f"Error adding relationships: {e}")
    
    async def find_duplicate_providers(self, similarity_threshold: float = 0.8) -> List[Tuple[str, str, float]]:
        """
        Find potential duplicate providers using graph analysis.
        
        Args:
            similarity_threshold: Minimum similarity score for duplicates
            
        Returns:
            List of (provider1_id, provider2_id, similarity_score) tuples
        """
        if not NETWORKX_AVAILABLE or self.graph is None:
            return []
        
        duplicates = []
        
        try:
            # Get all provider nodes
            providers = [
                n for n, data in self.graph.nodes(data=True)
                if data.get("node_type") == "provider"
            ]
            
            # Compare pairs of providers
            for i, p1 in enumerate(providers):
                for p2 in providers[i+1:]:
                    similarity = self._calculate_provider_similarity(p1, p2)
                    if similarity >= similarity_threshold:
                        duplicates.append((p1, p2, similarity))
            
            self.logger.info(f"Found {len(duplicates)} potential duplicates")
            return duplicates
        except Exception as e:
            self.logger.error(f"Error finding duplicates: {e}")
            return []
    
    def _calculate_provider_similarity(self, provider1_id: str, provider2_id: str) -> float:
        """Calculate similarity between two providers."""
        if not NETWORKX_AVAILABLE or self.graph is None:
            return 0.0
        
        try:
            p1_data = self.graph.nodes[provider1_id]
            p2_data = self.graph.nodes[provider2_id]
            
            similarity_score = 0.0
            
            # Compare NPI (exact match)
            if p1_data.get("npi") and p2_data.get("npi"):
                if p1_data["npi"] == p2_data["npi"]:
                    similarity_score += 0.4
            
            # Compare name (fuzzy)
            if p1_data.get("name") and p2_data.get("name"):
                name_sim = self._fuzzy_string_match(p1_data["name"], p2_data["name"])
                similarity_score += 0.3 * name_sim
            
            # Compare specialty
            if p1_data.get("specialty") and p2_data.get("specialty"):
                if p1_data["specialty"] == p2_data["specialty"]:
                    similarity_score += 0.15
            
            # Compare shared affiliations (neighbors in graph)
            p1_neighbors = set(self.graph.neighbors(provider1_id))
            p2_neighbors = set(self.graph.neighbors(provider2_id))
            
            shared_neighbors = p1_neighbors.intersection(p2_neighbors)
            if p1_neighbors and p2_neighbors:
                jaccard_sim = len(shared_neighbors) / len(p1_neighbors.union(p2_neighbors))
                similarity_score += 0.15 * jaccard_sim
            
            return similarity_score
        except Exception as e:
            self.logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def _fuzzy_string_match(self, str1: str, str2: str) -> float:
        """Simple fuzzy string matching."""
        if not str1 or not str2:
            return 0.0
        
        str1 = str1.lower().strip()
        str2 = str2.lower().strip()
        
        if str1 == str2:
            return 1.0
        
        # Simple character-based similarity
        chars1 = set(str1)
        chars2 = set(str2)
        
        intersection = chars1.intersection(chars2)
        union = chars1.union(chars2)
        
        return len(intersection) / len(union) if union else 0.0
    
    async def get_provider_network(self, provider_id: str, depth: int = 2) -> Dict[str, Any]:
        """
        Get network around a provider.
        
        Args:
            provider_id: Provider to get network for
            depth: How many hops to traverse
            
        Returns:
            Network data
        """
        if not NETWORKX_AVAILABLE or self.graph is None or not self.graph.has_node(provider_id):
            return {"nodes": [], "edges": []}
        
        try:
            # Get subgraph within depth
            nodes_in_network = nx.single_source_shortest_path_length(
                self.graph, provider_id, cutoff=depth
            )
            
            subgraph = self.graph.subgraph(nodes_in_network.keys())
            
            # Format nodes
            nodes = []
            for node, data in subgraph.nodes(data=True):
                nodes.append({
                    "id": node,
                    "type": data.get("node_type", "unknown"),
                    "name": data.get("name", ""),
                    "confidence": data.get("confidence", 0.0)
                })
            
            # Format edges
            edges = []
            for u, v, data in subgraph.edges(data=True):
                edges.append({
                    "source": u,
                    "target": v,
                    "relationship": data.get("relationship", "connected"),
                    "weight": data.get("weight", 1.0)
                })
            
            return {
                "nodes": nodes,
                "edges": edges,
                "center": provider_id,
                "depth": depth
            }
        except Exception as e:
            self.logger.error(f"Error getting provider network: {e}")
            return {"nodes": [], "edges": []}
    
    async def analyze_affiliations(self, hospital_name: str) -> Dict[str, Any]:
        """
        Analyze provider affiliations for a hospital.
        
        Args:
            hospital_name: Hospital to analyze
            
        Returns:
            Affiliation analysis
        """
        if not NETWORKX_AVAILABLE or self.graph is None:
            return {}
        
        try:
            hospital_id = f"hospital_{hospital_name}"
            
            if not self.graph.has_node(hospital_id):
                return {
                    "hospital": hospital_name,
                    "found": False,
                    "provider_count": 0
                }
            
            # Get all providers affiliated with hospital
            affiliated_providers = [
                n for n in self.graph.predecessors(hospital_id)
                if self.graph.nodes[n].get("node_type") == "provider"
            ]
            
            # Analyze specialties
            specialties = defaultdict(int)
            for provider_id in affiliated_providers:
                specialty = self.graph.nodes[provider_id].get("specialty")
                if specialty:
                    specialties[specialty] += 1
            
            # Calculate average confidence
            confidences = [
                self.graph.nodes[p].get("confidence", 0.0)
                for p in affiliated_providers
            ]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            return {
                "hospital": hospital_name,
                "found": True,
                "provider_count": len(affiliated_providers),
                "specialties": dict(specialties),
                "avg_confidence": avg_confidence,
                "providers": affiliated_providers[:10]  # Top 10
            }
        except Exception as e:
            self.logger.error(f"Error analyzing affiliations: {e}")
            return {}
    
    async def get_low_reliability_providers(self, threshold: float = 0.7) -> List[Dict[str, Any]]:
        """
        Find providers with low reliability.
        
        Args:
            threshold: Reliability threshold
            
        Returns:
            List of low reliability providers
        """
        if not NETWORKX_AVAILABLE or self.graph is None:
            return []
        
        try:
            low_reliability = []
            
            for node, data in self.graph.nodes(data=True):
                if data.get("node_type") == "provider":
                    confidence = data.get("confidence", 0.0)
                    if confidence < threshold:
                        low_reliability.append({
                            "provider_id": node,
                            "name": data.get("name", ""),
                            "npi": data.get("npi", ""),
                            "confidence": confidence,
                            "specialty": data.get("specialty", "")
                        })
            
            # Sort by confidence (lowest first)
            low_reliability.sort(key=lambda x: x["confidence"])
            
            self.logger.info(f"Found {len(low_reliability)} providers with reliability < {threshold}")
            return low_reliability
        except Exception as e:
            self.logger.error(f"Error finding low reliability providers: {e}")
            return []
    
    async def query_graph(self, query_type: str, parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Execute graph query.
        
        Args:
            query_type: Type of query (specialty, region, reliability, affiliations)
            parameters: Query parameters
            
        Returns:
            Query results
        """
        if not NETWORKX_AVAILABLE or self.graph is None:
            return []
        
        try:
            if query_type == "specialty":
                return await self._query_by_specialty(parameters.get("specialty"))
            elif query_type == "region":
                return await self._query_by_region(parameters.get("region"))
            elif query_type == "reliability":
                threshold = parameters.get("threshold", 0.7)
                return await self.get_low_reliability_providers(threshold)
            elif query_type == "affiliations":
                result = await self.analyze_affiliations(parameters.get("hospital"))
                return [result]
            else:
                self.logger.warning(f"Unknown query type: {query_type}")
                return []
        except Exception as e:
            self.logger.error(f"Error executing query: {e}")
            return []
    
    async def _query_by_specialty(self, specialty: str) -> List[Dict[str, Any]]:
        """Query providers by specialty."""
        if not specialty:
            return []
        
        specialty_id = f"specialty_{specialty}"
        if not self.graph.has_node(specialty_id):
            return []
        
        # Get all providers with this specialty
        providers = [
            n for n in self.graph.predecessors(specialty_id)
            if self.graph.nodes[n].get("node_type") == "provider"
        ]
        
        results = []
        for provider_id in providers:
            data = self.graph.nodes[provider_id]
            results.append({
                "provider_id": provider_id,
                "name": data.get("name", ""),
                "npi": data.get("npi", ""),
                "confidence": data.get("confidence", 0.0)
            })
        
        return results
    
    async def _query_by_region(self, region: str) -> List[Dict[str, Any]]:
        """Query providers by region."""
        if not region:
            return []
        
        region_id = f"region_{region}"
        if not self.graph.has_node(region_id):
            return []
        
        # Get all providers in this region
        providers = [
            n for n in self.graph.predecessors(region_id)
            if self.graph.nodes[n].get("node_type") == "provider"
        ]
        
        results = []
        for provider_id in providers:
            data = self.graph.nodes[provider_id]
            results.append({
                "provider_id": provider_id,
                "name": data.get("name", ""),
                "npi": data.get("npi", ""),
                "confidence": data.get("confidence", 0.0)
            })
        
        return results
    
    def get_graph_stats(self) -> Dict[str, Any]:
        """Get graph statistics."""
        if not NETWORKX_AVAILABLE or self.graph is None:
            return {
                "mode": "fallback",
                "total_nodes": len(self.fallback_nodes),
                "total_edges": len(self.fallback_edges)
            }
        
        try:
            # Count node types
            node_types = defaultdict(int)
            for _, data in self.graph.nodes(data=True):
                node_type = data.get("node_type", "unknown")
                node_types[node_type] += 1
            
            # Count relationship types
            relationship_types = defaultdict(int)
            for _, _, data in self.graph.edges(data=True):
                rel_type = data.get("relationship", "unknown")
                relationship_types[rel_type] += 1
            
            return {
                "mode": "networkx",
                "total_nodes": self.graph.number_of_nodes(),
                "total_edges": self.graph.number_of_edges(),
                "node_types": dict(node_types),
                "relationship_types": dict(relationship_types),
                "is_directed": self.graph.is_directed()
            }
        except Exception as e:
            self.logger.error(f"Error getting graph stats: {e}")
            return {"error": str(e)}
    
    async def export_graph_visualization(self, output_path: str = "./data/graph_viz.png"):
        """Export graph visualization."""
        if not NETWORKX_AVAILABLE or self.graph is None:
            self.logger.warning("Graph visualization not available")
            return
        
        try:
            plt.figure(figsize=(12, 8))
            
            # Layout
            pos = nx.spring_layout(self.graph, k=0.5, iterations=50)
            
            # Node colors by type
            node_colors = []
            for node in self.graph.nodes():
                node_type = self.graph.nodes[node].get("node_type", "unknown")
                if node_type == "provider":
                    node_colors.append("#3b82f6")  # Blue
                elif node_type == "hospital":
                    node_colors.append("#10b981")  # Green
                elif node_type == "specialty":
                    node_colors.append("#f59e0b")  # Orange
                elif node_type == "region":
                    node_colors.append("#8b5cf6")  # Purple
                else:
                    node_colors.append("#6b7280")  # Gray
            
            # Draw
            nx.draw(
                self.graph, pos,
                node_color=node_colors,
                node_size=300,
                with_labels=False,
                edge_color="#d1d5db",
                alpha=0.7,
                arrows=True
            )
            
            plt.title("Provider Knowledge Graph", fontsize=16)
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close('all')  # Close all figures to prevent memory leak
            
            self.logger.info(f"Graph visualization saved to {output_path}")
        except Exception as e:
            self.logger.error(f"Error exporting visualization: {e}")
        finally:
            # Ensure figures are closed even if error occurs
            plt.close('all')


# Singleton instance
_graph_service_instance: Optional[GraphService] = None


def get_graph_service() -> GraphService:
    """Get or create graph service singleton."""
    global _graph_service_instance
    if _graph_service_instance is None:
        _graph_service_instance = GraphService()
    return _graph_service_instance


