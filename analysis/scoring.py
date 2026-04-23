"""
Pharmaceutical competition and market analysis scoring
"""
from typing import Dict, List, Optional
import statistics
from utils.logger import analysis_logger
from utils.performance import measure_latency, StageTimer
from utils.cache import cache_manager
from rag_pipeline.pipeline import get_pipeline
from config import Config


class CompetitionAnalyzer:
    """Analyze competition metrics"""
    
    @staticmethod
    @measure_latency("competition_analysis")
    def calculate_competition_score(competitors: List[Dict], 
                                   market_saturation: float,
                                   product_data: Dict) -> Dict:
        """
        Calculate competition score (0-100)
        
        Higher score = more competitive threat
        
        Args:
            competitors: List of competitor data
            market_saturation: Market saturation percentage (0-1)
            product_data: Product information
            
        Returns:
            Score details with breakdown
        """
        score = 0
        breakdown = {}
        
        # Number of competitors (0-30 points)
        competitor_count = len(competitors)
        comp_factor = min(30, competitor_count * 3)
        breakdown["competitor_count_factor"] = comp_factor
        score += comp_factor
        
        # Market saturation (0-30 points)
        saturation_factor = market_saturation * 30
        breakdown["market_saturation_factor"] = saturation_factor
        score += saturation_factor
        
        # Average competitor size (0-20 points)
        if competitors:
            avg_size = statistics.mean([c.get("market_share", 0) for c in competitors])
            size_factor = min(20, avg_size * 100)
        else:
            size_factor = 0
        breakdown["competitor_size_factor"] = size_factor
        score += size_factor
        
        # Market innovation rate (0-20 points)
        innovation_rate = CompetitionAnalyzer._estimate_innovation(competitors, product_data)
        breakdown["innovation_factor"] = innovation_rate * 20
        score += innovation_rate * 20
        
        final_score = min(100, max(0, score))
        
        analysis_logger.info(
            f"Competition score calculated",
            extra={
                "score": final_score,
                "competitors": len(competitors),
                "breakdown": breakdown
            }
        )
        
        return {
            "score": final_score,
            "breakdown": breakdown,
            "risk_level": CompetitionAnalyzer._get_risk_level(final_score),
            "insights": CompetitionAnalyzer._generate_insights(final_score, competitors)
        }
    
    @staticmethod
    def _estimate_innovation(competitors: List[Dict], product: Dict) -> float:
        """Estimate innovation rate (0-1)"""
        if not competitors:
            return 0.5
        
        innovation_scores = [c.get("innovation_score", 0.5) for c in competitors]
        avg_innovation = statistics.mean(innovation_scores)
        
        # Product innovation boost
        product_innovation = product.get("innovation_level", 0.5)
        
        return min(1.0, (avg_innovation + product_innovation) / 2)
    
    @staticmethod
    def _get_risk_level(score: float) -> str:
        """Map score to risk level"""
        if score < 20:
            return "low"
        elif score < 50:
            return "moderate"
        elif score < 75:
            return "high"
        else:
            return "critical"
    
    @staticmethod
    def _generate_insights(score: float, competitors: List[Dict]) -> List[str]:
        """Generate insights based on score"""
        insights = []
        
        if score > 75:
            insights.append("Critical competition level - immediate market differentiation needed")
            insights.append("Consider rapid product development or market repositioning")
        elif score > 50:
            insights.append("High competition - strong differentiation required")
            insights.append("Focus on unique value propositions")
        else:
            insights.append("Moderate to low competition - market entry viable")
            insights.append("Consider market share growth opportunities")
        
        if len(competitors) > 10:
            insights.append(f"Highly fragmented market with {len(competitors)} major competitors")
        
        return insights


class MarketOpportunityAnalyzer:
    """Analyze market opportunities"""
    
    @staticmethod
    @measure_latency("market_analysis")
    def calculate_market_opportunity(market_data: Dict,
                                     product_data: Dict,
                                     trends: List[str] = None) -> Dict:
        """
        Calculate market opportunity score (0-100)
        
        Higher score = better market opportunity
        
        Args:
            market_data: Market information
            product_data: Product information
            trends: List of market trends
            
        Returns:
            Opportunity score details
        """
        score = 0
        breakdown = {}
        
        # Market growth rate (0-25 points)
        growth_rate = market_data.get("growth_rate", 0)
        growth_factor = min(25, growth_rate * 250)  # Scale to 0-25
        breakdown["growth_factor"] = growth_factor
        score += growth_factor
        
        # Market size (0-20 points)
        market_size = market_data.get("market_size_millions", 0)
        size_factor = min(20, (market_size / 1000) * 20)  # Normalize to billions
        breakdown["size_factor"] = size_factor
        score += size_factor
        
        # Product-market fit (0-25 points)
        fit_score = product_data.get("market_fit_score", 0.5)
        breakdown["fit_factor"] = fit_score * 25
        score += fit_score * 25
        
        # Price opportunity (0-15 points)
        price_premium = product_data.get("price_premium_potential", 0)
        breakdown["price_factor"] = price_premium * 15
        score += price_premium * 15
        
        # Trend momentum (0-15 points)
        trend_score = len(trends or []) / 10 if trends else 0
        breakdown["trend_factor"] = min(15, trend_score * 15)
        score += min(15, trend_score * 15)
        
        final_score = min(100, max(0, score))
        
        analysis_logger.info(
            f"Market opportunity score calculated",
            extra={"score": final_score, "breakdown": breakdown}
        )
        
        return {
            "score": final_score,
            "breakdown": breakdown,
            "opportunity_level": MarketOpportunityAnalyzer._get_opportunity_level(final_score),
            "recommendations": MarketOpportunityAnalyzer._generate_recommendations(
                final_score, market_data, product_data
            )
        }
    
    @staticmethod
    def _get_opportunity_level(score: float) -> str:
        """Map score to opportunity level"""
        if score > 75:
            return "excellent"
        elif score > 50:
            return "good"
        elif score > 25:
            return "fair"
        else:
            return "poor"
    
    @staticmethod
    def _generate_recommendations(score: float, market: Dict, product: Dict) -> List[str]:
        """Generate recommendations based on opportunity"""
        recommendations = []
        
        if score > 75:
            recommendations.append("Strong market opportunity - prioritize product launch")
            recommendations.append("Increase marketing investment")
        elif score > 50:
            recommendations.append("Good opportunity - proceed with market entry")
            recommendations.append("Focus on competitive differentiation")
        else:
            recommendations.append("Limited opportunity - reconsider market strategy")
            recommendations.append("Conduct deeper market research before launch")
        
        if market.get("growth_rate", 0) > 0.1:
            recommendations.append("Market is growing rapidly - fast entry recommended")
        
        return recommendations


class RiskAnalyzer:
    """Analyze market and regulatory risks"""
    
    @staticmethod
    @measure_latency("risk_analysis")
    def calculate_risk_score(regulatory_data: Dict,
                            competitive_threats: List[Dict],
                            market_volatility: float,
                            patent_risks: List[Dict] = None) -> Dict:
        """
        Calculate risk score (0-100)
        
        Higher score = higher risk
        
        Args:
            regulatory_data: Regulatory environment
            competitive_threats: List of competitive threats
            market_volatility: Volatility index (0-1)
            patent_risks: Patent litigation risks
            
        Returns:
            Risk score details
        """
        score = 0
        breakdown = {}
        
        # Regulatory risk (0-30 points)
        reg_barrier = regulatory_data.get("approval_difficulty", 0)
        reg_factor = min(30, reg_barrier * 30)
        breakdown["regulatory_factor"] = reg_factor
        score += reg_factor
        
        # Competitive threat (0-25 points)
        threat_count = len(competitive_threats or [])
        threat_factor = min(25, threat_count * 2.5)
        breakdown["competitive_threat_factor"] = threat_factor
        score += threat_factor
        
        # Market volatility (0-25 points)
        volatility_factor = market_volatility * 25
        breakdown["volatility_factor"] = volatility_factor
        score += volatility_factor
        
        # Patent risk (0-20 points)
        patent_risk = RiskAnalyzer._calculate_patent_risk(patent_risks or [])
        breakdown["patent_factor"] = patent_risk * 20
        score += patent_risk * 20
        
        final_score = min(100, max(0, score))
        
        analysis_logger.info(
            f"Risk score calculated",
            extra={"score": final_score, "breakdown": breakdown}
        )
        
        return {
            "score": final_score,
            "breakdown": breakdown,
            "risk_level": RiskAnalyzer._get_risk_level(final_score),
            "mitigation_strategies": RiskAnalyzer._generate_mitigation(
                final_score, regulatory_data, competitive_threats
            )
        }
    
    @staticmethod
    def _calculate_patent_risk(patent_risks: List[Dict]) -> float:
        """Calculate patent risk (0-1)"""
        if not patent_risks:
            return 0.2  # Default low risk
        
        risk_scores = [r.get("litigation_risk", 0.5) for r in patent_risks]
        return min(1.0, statistics.mean(risk_scores))
    
    @staticmethod
    def _get_risk_level(score: float) -> str:
        """Map score to risk level"""
        if score > 75:
            return "critical"
        elif score > 50:
            return "high"
        elif score > 25:
            return "moderate"
        else:
            return "low"
    
    @staticmethod
    def _generate_mitigation(score: float, regulatory: Dict, 
                            threats: List[Dict]) -> List[str]:
        """Generate mitigation strategies"""
        strategies = []
        
        if score > 75:
            strategies.append("Critical risk level - develop comprehensive risk management plan")
            strategies.append("Consider partnerships to share regulatory burden")
            strategies.append("Establish IP defense strategy")
        elif score > 50:
            strategies.append("High risk - establish risk monitoring protocols")
            strategies.append("Develop contingency plans")
        else:
            strategies.append("Manageable risk - standard risk protocols sufficient")
        
        if regulatory.get("approval_difficulty", 0) > 0.7:
            strategies.append("Regulatory pathway is challenging - invest in regulatory affairs team")
        
        return strategies


class AnalysisEngine:
    """Main analysis engine combining all analyzers"""
    
    @staticmethod
    @measure_latency("analysis_engine")
    def analyze(product_id: str, 
               market_data: Dict,
               competitor_data: List[Dict],
               regulatory_data: Dict,
               additional_context: Dict = None) -> Dict:
        """
        Perform complete pharmaceutical analysis
        
        Args:
            product_id: Product identifier
            market_data: Market information
            competitor_data: Competitor information
            regulatory_data: Regulatory information
            additional_context: Additional context data
            
        Returns:
            Complete analysis with all scores and recommendations
        """
        analysis_logger.info(
            f"Analysis started",
            extra={"product_id": product_id}
        )
        
        additional_context = additional_context or {}
        
        # Calculate all scores
        competition_result = CompetitionAnalyzer.calculate_competition_score(
            competitor_data,
            market_data.get("saturation", 0.5),
            {"innovation_level": market_data.get("innovation_level", 0.5)}
        )
        
        opportunity_result = MarketOpportunityAnalyzer.calculate_market_opportunity(
            market_data,
            {"market_fit_score": 0.7, "price_premium_potential": 0.6},
            additional_context.get("trends")
        )
        
        risk_result = RiskAnalyzer.calculate_risk_score(
            regulatory_data,
            competitor_data,
            market_data.get("volatility", 0.3),
            additional_context.get("patent_risks")
        )
        
        # Composite score
        weights = {
            "competition": Config.COMPETITION_WEIGHT,
            "opportunity": Config.MARKET_WEIGHT,
            "risk": Config.RISK_WEIGHT
        }
        
        total_weight = sum(weights.values())
        composite_score = (
            (100 - competition_result["score"]) * weights["competition"] +
            opportunity_result["score"] * weights["opportunity"] +
            (100 - risk_result["score"]) * weights["risk"]
        ) / total_weight
        
        result = {
            "product_id": product_id,
            "competition": competition_result,
            "market_opportunity": opportunity_result,
            "risk": risk_result,
            "composite_score": round(composite_score, 2),
            "recommendation": AnalysisEngine._get_recommendation(
                composite_score,
                competition_result,
                opportunity_result,
                risk_result
            ),
            "summary": AnalysisEngine._generate_summary(
                product_id,
                competition_result,
                opportunity_result,
                risk_result,
                composite_score
            )
        }
        
        analysis_logger.info(
            f"Analysis completed",
            extra={
                "product_id": product_id,
                "composite_score": result["composite_score"]
            }
        )
        
        return result
    
    @staticmethod
    def _get_recommendation(composite: float, competition: Dict, 
                           opportunity: Dict, risk: Dict) -> str:
        """Generate overall recommendation"""
        if composite > 75 and risk["score"] < 50:
            return "STRONG RECOMMEND - Excellent opportunity with manageable risk"
        elif composite > 60 and risk["score"] < 65:
            return "RECOMMEND - Good opportunity, proceed with risk mitigation"
        elif composite > 40:
            return "CONDITIONAL - Proceed with caution, needs further investigation"
        else:
            return "NOT RECOMMENDED - Risk too high or opportunity too low"
    
    @staticmethod
    def _generate_summary(product_id: str, competition: Dict, 
                         opportunity: Dict, risk: Dict,
                         composite: float) -> str:
        """Generate executive summary"""
        return f"""
PHARMACEUTICAL MARKET ANALYSIS REPORT
=====================================

Product: {product_id}
Overall Score: {composite}/100

COMPETITION: {competition['score']}/100 ({competition['risk_level'].upper()})
  - {competition['insights'][0] if competition['insights'] else 'Market analysis complete'}

MARKET OPPORTUNITY: {opportunity['score']}/100 ({opportunity['opportunity_level'].upper()})
  - {opportunity['recommendations'][0] if opportunity['recommendations'] else 'Market opportunity assessed'}

RISK LEVEL: {risk['score']}/100 ({risk['risk_level'].upper()})
  - {risk['mitigation_strategies'][0] if risk['mitigation_strategies'] else 'Risk management recommended'}

NEXT STEPS:
1. Review detailed analysis sections
2. Implement recommended mitigation strategies
3. Monitor market dynamics and competitive landscape
4. Schedule follow-up analysis in 3 months
"""
