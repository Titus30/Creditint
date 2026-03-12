"""
Unit Tests for Fraud Detection Graph Analysis
"""

import pytest
import networkx as nx
from src.analysis.fraud_graph import FraudDetector


class TestFraudDetector:
    """Test cases for fraud detection using graph analysis"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.detector = FraudDetector()
    
    def test_create_transaction_graph(self):
        """Test creating a transaction graph"""
        transactions = [
            {"from": "A", "to": "B", "amount": 1000},
            {"from": "B", "to": "C", "amount": 500},
            {"from": "C", "to": "A", "amount": 800}
        ]
        
        graph = self.detector.create_transaction_graph(transactions)
        
        assert isinstance(graph, nx.DiGraph)
        assert graph.number_of_nodes() == 3
        assert graph.number_of_edges() == 3
    
    def test_detect_cycle(self):
        """Test cycle detection in transaction graph"""
        # Create a circular transaction pattern
        transactions = [
            {"from": "Entity_A", "to": "Entity_B", "amount": 10000},
            {"from": "Entity_B", "to": "Entity_C", "amount": 9500},
            {"from": "Entity_C", "to": "Entity_A", "amount": 9000}
        ]
        
        cycles = self.detector.detect_cycles(transactions)
        
        assert len(cycles) > 0
    
    def test_no_cycle_detection(self):
        """Test that no cycles are detected in linear transactions"""
        transactions = [
            {"from": "A", "to": "B", "amount": 1000},
            {"from": "B", "to": "C", "amount": 500},
            {"from": "C", "to": "D", "amount": 300}
        ]
        
        cycles = self.detector.detect_cycles(transactions)
        
        assert len(cycles) == 0
    
    def test_calculate_fraud_score(self):
        """Test fraud score calculation"""
        transactions = [
            {"from": "A", "to": "B", "amount": 50000},
            {"from": "B", "to": "A", "amount": 49000},
            {"from": "A", "to": "B", "amount": 48000}
        ]
        
        score = self.detector.calculate_fraud_score(transactions)
        
        assert isinstance(score, float)
        assert 0 <= score <= 1
    
    def test_identify_suspicious_patterns(self):
        """Test identification of suspicious patterns"""
        # Round-trip transactions
        transactions = [
            {"from": "X", "to": "Y", "amount": 100000},
            {"from": "Y", "to": "X", "amount": 99000},
        ]
        
        patterns = self.detector.identify_suspicious_patterns(transactions)
        
        assert isinstance(patterns, list)
    
    def test_empty_transactions(self):
        """Test with empty transaction list"""
        transactions = []
        
        graph = self.detector.create_transaction_graph(transactions)
        
        assert graph.number_of_nodes() == 0
        assert graph.number_of_edges() == 0
    
    def test_single_transaction(self):
        """Test with single transaction"""
        transactions = [{"from": "A", "to": "B", "amount": 1000}]
        
        graph = self.detector.create_transaction_graph(transactions)
        
        assert graph.number_of_nodes() == 2
        assert graph.number_of_edges() == 1
        
        cycles = self.detector.detect_cycles(transactions)
        assert len(cycles) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
