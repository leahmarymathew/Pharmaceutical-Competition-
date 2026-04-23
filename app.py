"""
Flask application - Pharmaceutical Competition Intelligence Platform
"""
import os
import traceback
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from rag_pipeline import get_pipeline
from analysis import AnalysisEngine, ScoreExplainer
from utils import (
    api_logger, performance_logger, app_logger,
    PerformanceMonitor, cache_manager
)
from config import Config, get_config

load_dotenv()

# Create Flask app
app = Flask(__name__)
CORS(app)

# Configure
env = os.getenv("FLASK_ENV", "development")
app.config.from_object(get_config(env))


# ==================== Health & Status ====================

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "pharmaceutical-intelligence-platform"
    }), 200


@app.route("/stats", methods=["GET"])
def get_stats():
    """Get system statistics"""
    try:
        pipeline = get_pipeline()
        perf_stats = PerformanceMonitor.get_stats()
        
        return jsonify({
            "performance": perf_stats,
            "pipeline": pipeline.get_stats(),
            "cache": {
                "enabled": Config.USE_CACHE,
                "type": "redis" if Config.USE_REDIS else "memory"
            }
        }), 200
    except Exception as e:
        api_logger.error(f"Stats retrieval failed: {e}")
        return jsonify({"error": str(e)}), 500


# ==================== Data Upload & Ingestion ====================

@app.route("/upload-data", methods=["POST"])
@PerformanceMonitor.profile
def upload_data():
    """
    Upload pharmaceutical dataset
    
    Request:
    {
        "file_path": "path/to/file.csv",
        "file_type": "csv|json|txt"
    }
    
    Response:
    {
        "status": "success",
        "ingestion_stats": {...},
        "timestamp": "..."
    }
    """
    try:
        data = request.get_json()
        file_path = data.get("file_path")
        file_type = data.get("file_type", "csv")
        
        if not file_path or not os.path.exists(file_path):
            api_logger.warning(f"Invalid file path: {file_path}")
            return jsonify({"error": "Invalid file path"}), 400
        
        # Check file exists in data directory
        full_path = os.path.join(Config.DATA_DIR, file_path)
        if not os.path.exists(full_path):
            full_path = file_path
        
        api_logger.info(f"Data upload started: {full_path}")
        
        # Ingest and index
        pipeline = get_pipeline()
        stats = pipeline.ingest_and_index(full_path, file_type)
        
        response = {
            "status": "success",
            "message": f"Successfully ingested {stats['ingestion']} documents",
            "stats": stats,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        api_logger.info(f"Data upload completed: {stats}")
        return jsonify(response), 200
        
    except Exception as e:
        api_logger.error(f"Upload failed: {e}\n{traceback.format_exc()}")
        return jsonify({"error": str(e), "details": traceback.format_exc()}), 500


# ==================== Analysis Endpoints ====================

@app.route("/analyze", methods=["POST"])
@PerformanceMonitor.profile
def analyze():
    """
    Analyze pharmaceutical market and competition
    
    Request:
    {
        "product_id": "PROD001",
        "market_data": {
            "market_size_millions": 5000,
            "growth_rate": 0.15,
            "saturation": 0.6,
            "volatility": 0.3,
            "innovation_level": 0.7
        },
        "competitors": [
            {
                "name": "Competitor1",
                "market_share": 0.25,
                "innovation_score": 0.8
            }
        ],
        "regulatory_data": {
            "approval_difficulty": 0.7,
            "time_to_market_months": 36
        },
        "additional_context": {
            "trends": ["AI-driven drug discovery", "Personalized medicine"],
            "patent_risks": [...]
        }
    }
    
    Response:
    {
        "product_id": "...",
        "competition": {...},
        "market_opportunity": {...},
        "risk": {...},
        "composite_score": 72.5,
        "recommendation": "..."
    }
    """
    try:
        data = request.get_json()
        product_id = data.get("product_id")
        market_data = data.get("market_data", {})
        competitors = data.get("competitors", [])
        regulatory_data = data.get("regulatory_data", {})
        additional_context = data.get("additional_context", {})
        
        if not product_id:
            return jsonify({"error": "product_id required"}), 400
        
        api_logger.info(f"Analysis started: {product_id}")
        
        # Perform analysis
        result = AnalysisEngine.analyze(
            product_id,
            market_data,
            competitors,
            regulatory_data,
            additional_context
        )
        
        response = {
            "status": "success",
            **result,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        api_logger.info(f"Analysis completed: {product_id} - Score: {result['composite_score']}")
        return jsonify(response), 200
        
    except Exception as e:
        api_logger.error(f"Analysis failed: {e}\n{traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500


@app.route("/analyze/rag", methods=["POST"])
@PerformanceMonitor.profile
def analyze_rag():
    """
    Analyze using RAG pipeline with context retrieval
    
    Request:
    {
        "product_id": "PROD001",
        "query": "What is the competitive landscape for cardiovascular drugs?",
        "top_k": 5
    }
    
    Response:
    {
        "product_id": "...",
        "query": "...",
        "context": [...],
        "reasoning": "...",
        "recommendations": [...]
    }
    """
    try:
        data = request.get_json()
        product_id = data.get("product_id")
        query = data.get("query")
        top_k = data.get("top_k", Config.RETRIEVAL_TOP_K)
        
        if not query:
            return jsonify({"error": "query required"}), 400
        
        api_logger.info(f"RAG analysis started: {product_id}")
        
        # Get RAG pipeline and query
        pipeline = get_pipeline()
        rag_result = pipeline.query(query, top_k)
        
        response = {
            "status": "success",
            "product_id": product_id,
            **rag_result,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        api_logger.info(f"RAG analysis completed")
        return jsonify(response), 200
        
    except Exception as e:
        api_logger.error(f"RAG analysis failed: {e}\n{traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500


# ==================== Explainability ====================

@app.route("/explain/<score_type>", methods=["POST"])
@PerformanceMonitor.profile
def explain_score(score_type):
    """
    Explain score with reasoning
    
    Score types: competition, opportunity, risk
    """
    try:
        data = request.get_json()
        score_result = data.get("score_result", {})
        
        explainer = ScoreExplainer()
        
        if score_type == "competition":
            explanation = explainer.explain_competition_score(score_result)
        elif score_type == "opportunity":
            explanation = explainer.explain_market_opportunity(score_result)
        elif score_type == "risk":
            explanation = explainer.explain_risk_score(score_result)
        else:
            return jsonify({"error": "Invalid score type"}), 400
        
        return jsonify({
            "status": "success",
            "score_type": score_type,
            **explanation,
            "timestamp": datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        api_logger.error(f"Explanation failed: {e}")
        return jsonify({"error": str(e)}), 500


# ==================== Cache Management ====================

@app.route("/cache/clear", methods=["POST"])
def clear_cache():
    """Clear cache"""
    try:
        cache_manager.clear()
        api_logger.info("Cache cleared")
        return jsonify({"status": "success", "message": "Cache cleared"}), 200
    except Exception as e:
        api_logger.error(f"Cache clear failed: {e}")
        return jsonify({"error": str(e)}), 500


# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    api_logger.error(f"Internal error: {error}")
    return jsonify({"error": "Internal server error"}), 500


# ==================== Middleware ====================

@app.before_request
def log_request():
    """Log incoming requests"""
    api_logger.info(
        f"Request received",
        extra={
            "method": request.method,
            "path": request.path,
            "remote_addr": request.remote_addr
        }
    )


@app.after_request
def log_response(response):
    """Log outgoing responses"""
    api_logger.info(
        f"Response sent",
        extra={
            "status": response.status_code,
            "path": request.path
        }
    )
    return response


# ==================== Main ====================

if __name__ == "__main__":
    app_logger.info(f"Starting Flask app in {env} mode")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG,
        use_reloader=False
    )
