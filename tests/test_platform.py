"""
Comprehensive test suite for pharmaceutical platform
"""
import pytest
import json
import os
from config import TestingConfig, Config
from app import app
from rag_pipeline import get_pipeline, RAGPipeline
from analysis import AnalysisEngine, CompetitionAnalyzer, MarketOpportunityAnalyzer, RiskAnalyzer
from utils import cache_manager, PerformanceMonitor


@pytest.fixture
def client():
    """Create Flask test client"""
    app.config.from_object(TestingConfig)
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_market_data():
    """Sample market data"""
    return {
        "market_size_millions": 10000,
        "growth_rate": 0.15,
        "saturation": 0.65,
        "volatility": 0.35,
        "innovation_level": 0.75
    }


@pytest.fixture
def sample_competitors():
    """Sample competitor data"""
    return [
        {"name": "Competitor1", "market_share": 0.25, "innovation_score": 0.85},
        {"name": "Competitor2", "market_share": 0.18, "innovation_score": 0.75},
        {"name": "Competitor3", "market_share": 0.12, "innovation_score": 0.65}
    ]


@pytest.fixture
def sample_regulatory():
    """Sample regulatory data"""
    return {
        "approval_difficulty": 0.75,
        "time_to_market_months": 36,
        "region": "Global"
    }


# ==================== Health & Status Tests ====================

class TestHealthEndpoints:
    """Test health and status endpoints"""
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "healthy"
        assert "timestamp" in data
    
    def test_stats_endpoint(self, client):
        """Test stats endpoint"""
        response = client.get("/stats")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "performance" in data
        assert "cache" in data


# ==================== Analysis Tests ====================

class TestAnalysisEngine:
    """Test analysis engine"""
    
    def test_competition_score_calculation(self, sample_competitors, sample_market_data):
        """Test competition score"""
        result = CompetitionAnalyzer.calculate_competition_score(
            sample_competitors,
            sample_market_data["saturation"],
            {"innovation_level": sample_market_data["innovation_level"]}
        )
        
        assert "score" in result
        assert 0 <= result["score"] <= 100
        assert "breakdown" in result
        assert result["risk_level"] in ["low", "moderate", "high", "critical"]
    
    def test_market_opportunity_calculation(self, sample_market_data):
        """Test market opportunity score"""
        result = MarketOpportunityAnalyzer.calculate_market_opportunity(
            sample_market_data,
            {"market_fit_score": 0.8, "price_premium_potential": 0.7},
            ["AI-driven discovery", "Personalized medicine"]
        )
        
        assert "score" in result
        assert 0 <= result["score"] <= 100
        assert result["opportunity_level"] in ["poor", "fair", "good", "excellent"]
    
    def test_risk_score_calculation(self, sample_competitors, sample_market_data, sample_regulatory):
        """Test risk score"""
        result = RiskAnalyzer.calculate_risk_score(
            sample_regulatory,
            sample_competitors,
            sample_market_data["volatility"]
        )
        
        assert "score" in result
        assert 0 <= result["score"] <= 100
        assert result["risk_level"] in ["low", "moderate", "high", "critical"]
    
    def test_complete_analysis(self, sample_market_data, sample_competitors, sample_regulatory):
        """Test complete analysis"""
        result = AnalysisEngine.analyze(
            "TEST_PRODUCT",
            sample_market_data,
            sample_competitors,
            sample_regulatory
        )
        
        assert result["product_id"] == "TEST_PRODUCT"
        assert "competition" in result
        assert "market_opportunity" in result
        assert "risk" in result
        assert "composite_score" in result
        assert "recommendation" in result


# ==================== API Tests ====================

class TestAnalysisAPI:
    """Test analysis API endpoints"""
    
    def test_analyze_endpoint(self, client, sample_market_data, sample_competitors, sample_regulatory):
        """Test /analyze endpoint"""
        payload = {
            "product_id": "TEST001",
            "market_data": sample_market_data,
            "competitors": sample_competitors,
            "regulatory_data": sample_regulatory,
            "additional_context": {
                "trends": ["AI", "Precision medicine"],
                "patent_risks": []
            }
        }
        
        response = client.post(
            "/analyze",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "success"
        assert data["product_id"] == "TEST001"
        assert "composite_score" in data
    
    def test_analyze_missing_product_id(self, client):
        """Test /analyze without product_id"""
        payload = {"market_data": {}}
        
        response = client.post(
            "/analyze",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data


# ==================== RAG Pipeline Tests ====================

class TestRAGPipeline:
    """Test RAG pipeline"""
    
    def test_pipeline_initialization(self):
        """Test pipeline can be initialized"""
        pipeline = get_pipeline()
        assert pipeline is not None
        assert hasattr(pipeline, "query")
        assert hasattr(pipeline, "ingest_and_index")
    
    def test_vector_store_stats(self):
        """Test vector store statistics"""
        pipeline = get_pipeline()
        stats = pipeline.get_stats()
        
        assert "vector_store" in stats
        assert "count" in stats["vector_store"]


# ==================== Cache Tests ====================

class TestCaching:
    """Test caching functionality"""
    
    def test_cache_set_and_get(self):
        """Test cache set and get"""
        cache_manager.set("test_key", "test_value", ttl=3600)
        value = cache_manager.get("test_key")
        
        assert value == "test_value"
    
    def test_cache_delete(self):
        """Test cache delete"""
        cache_manager.set("delete_test", "value")
        cache_manager.delete("delete_test")
        
        assert cache_manager.get("delete_test") is None
    
    def test_cache_clear(self):
        """Test cache clear"""
        cache_manager.set("key1", "value1")
        cache_manager.set("key2", "value2")
        cache_manager.clear()
        
        assert cache_manager.get("key1") is None
        assert cache_manager.get("key2") is None


# ==================== Performance Tests ====================

class TestPerformance:
    """Test performance monitoring"""
    
    def test_performance_monitor_profile(self):
        """Test performance profiling"""
        @PerformanceMonitor.profile
        def test_func():
            return "result"
        
        result = test_func()
        assert result == "result"
        
        stats = PerformanceMonitor.get_stats()
        assert "test_func" in stats
        assert stats["test_func"]["count"] > 0


# ==================== Error Handling Tests ====================

class TestErrorHandling:
    """Test error handling"""
    
    def test_404_error(self, client):
        """Test 404 error"""
        response = client.get("/nonexistent")
        assert response.status_code == 404
    
    def test_analyze_rag_missing_query(self, client):
        """Test RAG analyze without query"""
        payload = {"product_id": "TEST001"}
        
        response = client.post(
            "/analyze/rag",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        assert response.status_code == 400


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
