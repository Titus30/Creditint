"""
NetworkX-based Fraud Detection with Cycle Detection
"""

import networkx as nx
from typing import Dict, List, Tuple, Optional
from collections import defaultdict


class FraudDetector:
    """
    Fraud detection using graph analysis
    Identifies suspicious patterns like circular transactions, money laundering rings
    """
    
    def __init__(self):
        self.graph = None
    
    def create_transaction_graph(self, transactions: List[Dict]) -> nx.DiGraph:
        """
        Create a directed graph from transaction data
        
        Args:
            transactions: List of dicts with 'from', 'to', 'amount' keys
            
        Returns:
            NetworkX DiGraph
        """
        self.graph = nx.DiGraph()
        
        for txn in transactions:
            from_entity = txn.get('from')
            to_entity = txn.get('to')
            amount = txn.get('amount', 0)
            
            if from_entity and to_entity:
                # Add edge with amount as weight
                if self.graph.has_edge(from_entity, to_entity):
                    self.graph[from_entity][to_entity]['weight'] += amount
                    self.graph[from_entity][to_entity]['count'] += 1
                else:
                    self.graph.add_edge(
                        from_entity, 
                        to_entity, 
                        weight=amount,
                        count=1
                    )
        
        return self.graph
    
    def detect_cycles(self, transactions: List[Dict] = None) -> List[List[str]]:
        """
        Detect circular transaction patterns (potential money laundering)
        
        Args:
            transactions: Optional transaction list (uses existing graph if None)
            
        Returns:
            List of cycles (each cycle is a list of entity names)
        """
        if transactions:
            self.create_transaction_graph(transactions)
        
        if not self.graph or self.graph.number_of_nodes() == 0:
            return []
        
        # Find all simple cycles
        try:
            cycles = list(nx.simple_cycles(self.graph))
            # Filter cycles with length >= 3 (meaningful circular patterns)
            meaningful_cycles = [cycle for cycle in cycles if len(cycle) >= 3]
            return meaningful_cycles
        except nx.NetworkXNoCycle:
            return []
    
    def calculate_fraud_score(self, transactions: List[Dict]) -> float:
        """
        Calculate overall fraud risk score (0-1)
        
        Args:
            transactions: List of transactions
            
        Returns:
            Fraud score between 0 and 1
        """
        if not transactions:
            return 0.0
        
        self.create_transaction_graph(transactions)
        
        score = 0.0
        max_score = 0.0
        
        # Factor 1: Presence of cycles
        cycles = self.detect_cycles()
        if cycles:
            score += min(len(cycles) * 0.2, 0.4)  # Max 0.4 from cycles
        max_score += 0.4
        
        # Factor 2: Round-trip transactions (A->B->A patterns)
        round_trips = self._detect_round_trips()
        if round_trips:
            score += min(len(round_trips) * 0.15, 0.3)
        max_score += 0.3
        
        # Factor 3: High-value transactions in short cycles
        high_value_in_cycles = self._analyze_cycle_values(cycles)
        if high_value_in_cycles:
            score += 0.2
        max_score += 0.2
        
        # Factor 4: Graph density (highly connected entities)
        if self.graph.number_of_nodes() > 2:
            density = nx.density(self.graph)
            if density > 0.5:
                score += 0.1
        max_score += 0.1
        
        return score / max_score if max_score > 0 else 0.0
    
    def _detect_round_trips(self) -> List[Tuple[str, str]]:
        """Detect A->B->A transaction patterns"""
        round_trips = []
        
        if not self.graph:
            return round_trips
        
        for u, v in self.graph.edges():
            if self.graph.has_edge(v, u):
                round_trips.append((u, v))
        
        return round_trips
    
    def _analyze_cycle_values(self, cycles: List[List[str]]) -> bool:
        """Check if cycles contain high-value transactions"""
        if not cycles or not self.graph:
            return False
        
        total_cycle_value = 0
        for cycle in cycles:
            for i in range(len(cycle)):
                u = cycle[i]
                v = cycle[(i + 1) % len(cycle)]
                if self.graph.has_edge(u, v):
                    total_cycle_value += self.graph[u][v].get('weight', 0)
        
        # Consider high value if average transaction > 50,000
        avg_value = total_cycle_value / sum(len(c) for c in cycles) if cycles else 0
        return avg_value > 50000
    
    def identify_suspicious_patterns(self, transactions: List[Dict]) -> List[Dict]:
        """
        Identify various suspicious transaction patterns
        
        Args:
            transactions: List of transactions
            
        Returns:
            List of suspicious pattern descriptions
        """
        patterns = []
        
        if not transactions:
            return patterns
        
        self.create_transaction_graph(transactions)
        
        # Pattern 1: Circular transactions
        cycles = self.detect_cycles()
        for cycle in cycles:
            patterns.append({
                "type": "circular_transaction",
                "severity": "high" if len(cycle) >= 4 else "medium",
                "entities": cycle,
                "description": f"Circular transaction detected involving {len(cycle)} entities"
            })
        
        # Pattern 2: Round-trip transactions
        round_trips = self._detect_round_trips()
        for u, v in round_trips:
            patterns.append({
                "type": "round_trip",
                "severity": "medium",
                "entities": [u, v],
                "description": f"Round-trip transaction between {u} and {v}"
            })
        
        # Pattern 3: Hub entities (unusually high connectivity)
        if self.graph:
            degrees = dict(self.graph.degree())
            avg_degree = sum(degrees.values()) / len(degrees) if degrees else 0
            
            for entity, degree in degrees.items():
                if degree > avg_degree * 3:  # 3x average connectivity
                    patterns.append({
                        "type": "hub_entity",
                        "severity": "low",
                        "entities": [entity],
                        "description": f"Entity {entity} has unusually high connectivity ({degree} connections)"
                    })
        
        return patterns
    
    def get_graph_metrics(self) -> Dict:
        """Get various graph metrics for analysis"""
        if not self.graph or self.graph.number_of_nodes() == 0:
            return {}
        
        return {
            "num_nodes": self.graph.number_of_nodes(),
            "num_edges": self.graph.number_of_edges(),
            "density": nx.density(self.graph),
            "avg_clustering": nx.average_clustering(self.graph.to_undirected()),
            "is_connected": nx.is_weakly_connected(self.graph) if self.graph else False,
            "num_components": nx.number_weakly_connected_components(self.graph)
        }
    
    def visualize_graph(self, output_path: str = "fraud_graph.png"):
        """
        Create visualization of the transaction graph
        Requires matplotlib
        """
        try:
            import matplotlib.pyplot as plt
            
            if not self.graph:
                return
            
            pos = nx.spring_layout(self.graph)
            
            plt.figure(figsize=(12, 8))
            nx.draw(self.graph, pos, with_labels=True, node_color='lightblue',
                   node_size=2000, font_size=10, font_weight='bold')
            
            # Draw edge weights
            edge_labels = nx.get_edge_attributes(self.graph, 'weight')
            nx.draw_networkx_edge_labels(self.graph, pos, edge_labels=edge_labels)
            
            plt.title("Transaction Network Graph")
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
        except ImportError:
            pass


# Global detector instance
detector = FraudDetector()
