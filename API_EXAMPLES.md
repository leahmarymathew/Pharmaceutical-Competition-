"""
API Usage Examples
"""

# Example 1: Health Check
curl_health = """
curl -X GET http://localhost:5000/health
"""

# Example 2: Get System Stats
curl_stats = """
curl -X GET http://localhost:5000/stats
"""

# Example 3: Upload Pharmaceutical Data
curl_upload = """
curl -X POST http://localhost:5000/upload-data \\
  -H "Content-Type: application/json" \\
  -d '{
    "file_path": "data/pharmaceutical_drugs.csv",
    "file_type": "csv"
  }'
"""

# Example 4: Perform Comprehensive Analysis
curl_analyze = """
curl -X POST http://localhost:5000/analyze \\
  -H "Content-Type: application/json" \\
  -d '{
    "product_id": "ONCOLOGY-001",
    "market_data": {
      "market_size_millions": 50000,
      "growth_rate": 0.18,
      "saturation": 0.72,
      "volatility": 0.35,
      "innovation_level": 0.88
    },
    "competitors": [
      {
        "name": "PharmaCorp Global",
        "market_share": 0.22,
        "innovation_score": 0.88
      },
      {
        "name": "BioMed Innovations",
        "market_share": 0.18,
        "innovation_score": 0.75
      },
      {
        "name": "MediTech Solutions",
        "market_share": 0.15,
        "innovation_score": 0.82
      }
    ],
    "regulatory_data": {
      "approval_difficulty": 0.85,
      "time_to_market_months": 36
    },
    "additional_context": {
      "trends": [
        "AI-driven drug discovery",
        "Personalized medicine and biomarkers",
        "Combination therapies",
        "CAR-T cell therapies"
      ],
      "patent_risks": [
        {
          "company": "PharmaCorp Global",
          "litigation_risk": 0.25
        }
      ]
    }
  }'
"""

# Example 5: RAG-based Analysis with Context Retrieval
curl_rag_analyze = """
curl -X POST http://localhost:5000/analyze/rag \\
  -H "Content-Type: application/json" \\
  -d '{
    "product_id": "ONCOLOGY-001",
    "query": "What is the competitive landscape and market opportunities in oncology for next-generation immunotherapies?",
    "top_k": 5
  }'
"""

# Example 6: Explain Competition Score
curl_explain_competition = """
curl -X POST http://localhost:5000/explain/competition \\
  -H "Content-Type: application/json" \\
  -d '{
    "score_result": {
      "score": 72.5,
      "breakdown": {
        "competitor_count_factor": 24,
        "market_saturation_factor": 21.6,
        "competitor_size_factor": 18,
        "innovation_factor": 8.9
      },
      "risk_level": "high",
      "insights": ["High competition level - strong differentiation required"]
    }
  }'
"""

# Example 7: Explain Market Opportunity
curl_explain_opportunity = """
curl -X POST http://localhost:5000/explain/opportunity \\
  -H "Content-Type: application/json" \\
  -d '{
    "score_result": {
      "score": 78.5,
      "breakdown": {
        "growth_factor": 18,
        "size_factor": 16,
        "fit_factor": 17.5,
        "price_factor": 12,
        "trend_factor": 15
      },
      "opportunity_level": "excellent",
      "recommendations": ["Strong opportunity - prioritize launch"]
    }
  }'
"""

# Example 8: Explain Risk Score
curl_explain_risk = """
curl -X POST http://localhost:5000/explain/risk \\
  -H "Content-Type: application/json" \\
  -d '{
    "score_result": {
      "score": 42.0,
      "breakdown": {
        "regulatory_factor": 21,
        "competitive_threat_factor": 12,
        "volatility_factor": 6.0,
        "patent_factor": 3.0
      },
      "risk_level": "moderate",
      "mitigation_strategies": ["Develop comprehensive risk management plan"]
    }
  }'
"""

# Example 9: Clear Cache
curl_clear_cache = """
curl -X POST http://localhost:5000/cache/clear
"""

# ==================== Python Examples ====================

python_example = """
import requests
import json

BASE_URL = "http://localhost:5000"

# Example 1: Health Check
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# Example 2: Perform Analysis
analysis_payload = {
    "product_id": "ONCOLOGY-001",
    "market_data": {
        "market_size_millions": 50000,
        "growth_rate": 0.18,
        "saturation": 0.72,
        "volatility": 0.35,
        "innovation_level": 0.88
    },
    "competitors": [
        {
            "name": "PharmaCorp Global",
            "market_share": 0.22,
            "innovation_score": 0.88
        }
    ],
    "regulatory_data": {
        "approval_difficulty": 0.85,
        "time_to_market_months": 36
    },
    "additional_context": {
        "trends": ["AI-driven drug discovery", "Personalized medicine"]
    }
}

response = requests.post(
    f"{BASE_URL}/analyze",
    json=analysis_payload
)

result = response.json()
print(f"Analysis Result for {result['product_id']}:")
print(f"  Composite Score: {result['composite_score']}/100")
print(f"  Competition: {result['competition']['score']}/100")
print(f"  Opportunity: {result['market_opportunity']['score']}/100")
print(f"  Risk: {result['risk']['score']}/100")
print(f"  Recommendation: {result['recommendation']}")
print(f"\\n{result['summary']}")

# Example 3: RAG-based Analysis
rag_payload = {
    "product_id": "ONCOLOGY-001",
    "query": "What are the key market trends and competitive dynamics in oncology?",
    "top_k": 5
}

response = requests.post(
    f"{BASE_URL}/analyze/rag",
    json=rag_payload
)

rag_result = response.json()
print(f"RAG Analysis for {rag_result['product_id']}:")
print(f"  Retrieved Documents: {rag_result['retrieved_docs']}")
print(f"  Response:\\n{rag_result['response']}")
"""

# ==================== Postman Collection ====================

postman_collection = {
    "info": {
        "name": "Pharmaceutical Intelligence Platform",
        "description": "API for pharmaceutical competition analysis",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "item": [
        {
            "name": "Health Check",
            "request": {
                "method": "GET",
                "url": {
                    "raw": "{{base_url}}/health",
                    "host": ["{{base_url}}"],
                    "path": ["health"]
                }
            }
        },
        {
            "name": "Get Stats",
            "request": {
                "method": "GET",
                "url": {
                    "raw": "{{base_url}}/stats",
                    "host": ["{{base_url}}"],
                    "path": ["stats"]
                }
            }
        },
        {
            "name": "Upload Data",
            "request": {
                "method": "POST",
                "header": [
                    {
                        "key": "Content-Type",
                        "value": "application/json"
                    }
                ],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "file_path": "data/pharmaceutical_drugs.csv",
                        "file_type": "csv"
                    }, indent=2)
                },
                "url": {
                    "raw": "{{base_url}}/upload-data",
                    "host": ["{{base_url}}"],
                    "path": ["upload-data"]
                }
            }
        },
        {
            "name": "Analyze Product",
            "request": {
                "method": "POST",
                "header": [
                    {
                        "key": "Content-Type",
                        "value": "application/json"
                    }
                ],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "product_id": "ONCOLOGY-001",
                        "market_data": {
                            "market_size_millions": 50000,
                            "growth_rate": 0.18,
                            "saturation": 0.72,
                            "volatility": 0.35,
                            "innovation_level": 0.88
                        },
                        "competitors": [
                            {
                                "name": "PharmaCorp",
                                "market_share": 0.22,
                                "innovation_score": 0.88
                            }
                        ],
                        "regulatory_data": {
                            "approval_difficulty": 0.85,
                            "time_to_market_months": 36
                        }
                    }, indent=2)
                },
                "url": {
                    "raw": "{{base_url}}/analyze",
                    "host": ["{{base_url}}"],
                    "path": ["analyze"]
                }
            }
        }
    ],
    "variable": [
        {
            "key": "base_url",
            "value": "http://localhost:5000"
        }
    ]
}

if __name__ == "__main__":
    print("=== CURL EXAMPLES ===\\n")
    print("1. Health Check:")
    print(curl_health)
    print("\\n2. Upload Data:")
    print(curl_upload)
    print("\\n3. Analyze Product:")
    print(curl_analyze)
    print("\\n4. RAG Analysis:")
    print(curl_rag_analyze)
    print("\\n=== POSTMAN COLLECTION ===")
    print(json.dumps(postman_collection, indent=2))
