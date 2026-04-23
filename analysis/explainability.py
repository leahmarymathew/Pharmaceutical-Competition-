"""
Score explainability and reasoning
"""
from typing import Dict, List
from utils.logger import analysis_logger


class ScoreExplainer:
    """Explain scores with reasoning"""
    
    @staticmethod
    def explain_competition_score(score_result: Dict) -> Dict:
        """
        Explain competition score with detailed reasoning
        
        Args:
            score_result: Competition score result
            
        Returns:
            Detailed explanation
        """
        breakdown = score_result["breakdown"]
        score = score_result["score"]
        
        explanations = []
        
        # Competitor count factor
        comp_count_factor = breakdown.get("competitor_count_factor", 0)
        if comp_count_factor > 20:
            explanations.append(
                f"High number of competitors (+{comp_count_factor} pts) indicates "
                "a fragmented, competitive market with multiple players"
            )
        else:
            explanations.append(
                f"Moderate competitor presence (+{comp_count_factor} pts) suggests "
                "room for differentiation"
            )
        
        # Market saturation
        sat_factor = breakdown.get("market_saturation_factor", 0)
        if sat_factor > 20:
            explanations.append(
                f"High market saturation (+{sat_factor} pts) means limited untapped "
                "customer segments and established competitor relationships"
            )
        else:
            explanations.append(
                f"Moderate market saturation (+{sat_factor} pts) provides opportunity "
                "for market penetration"
            )
        
        # Competitor size
        size_factor = breakdown.get("competitor_size_factor", 0)
        if size_factor > 15:
            explanations.append(
                f"Large competitor size (+{size_factor} pts) represents significant "
                "barriers to entry and resource advantages"
            )
        
        # Innovation
        innov_factor = breakdown.get("innovation_factor", 0)
        if innov_factor > 15:
            explanations.append(
                f"Rapid innovation (+{innov_factor} pts) in competitors increases "
                "pressure for continuous R&D investment"
            )
        
        final_explanation = {
            "score": score,
            "risk_level": score_result["risk_level"],
            "reasoning": explanations,
            "key_drivers": [
                k for k, v in breakdown.items() if v > sum(breakdown.values()) * 0.25
            ]
        }
        
        analysis_logger.info(
            f"Competition score explained",
            extra={"score": score}
        )
        
        return final_explanation
    
    @staticmethod
    def explain_market_opportunity(score_result: Dict) -> Dict:
        """Explain market opportunity score"""
        breakdown = score_result["breakdown"]
        score = score_result["score"]
        
        explanations = []
        
        # Growth
        growth_factor = breakdown.get("growth_factor", 0)
        if growth_factor > 15:
            explanations.append(
                f"Strong market growth ({growth_factor} pts) creates tailwind for "
                "new market entrants and product adoption"
            )
        else:
            explanations.append(
                f"Moderate market growth ({growth_factor} pts) requires focused "
                "market penetration strategies"
            )
        
        # Size
        size_factor = breakdown.get("size_factor", 0)
        if size_factor > 15:
            explanations.append(
                f"Large addressable market ({size_factor} pts) provides significant "
                "revenue potential and scaling opportunity"
            )
        
        # Fit
        fit_factor = breakdown.get("fit_factor", 0)
        if fit_factor > 18:
            explanations.append(
                f"Excellent product-market fit ({fit_factor} pts) indicates strong "
                "customer demand and adoption potential"
            )
        
        return {
            "score": score,
            "opportunity_level": score_result["opportunity_level"],
            "reasoning": explanations,
            "opportunity_drivers": list(breakdown.keys())
        }
    
    @staticmethod
    def explain_risk_score(score_result: Dict) -> Dict:
        """Explain risk score"""
        breakdown = score_result["breakdown"]
        score = score_result["score"]
        
        risk_factors = []
        
        for factor, value in breakdown.items():
            if value > 0:
                risk_factors.append({
                    "factor": factor,
                    "impact": value,
                    "severity": "high" if value > 20 else "medium" if value > 10 else "low"
                })
        
        # Sort by impact
        risk_factors.sort(key=lambda x: x["impact"], reverse=True)
        
        return {
            "score": score,
            "risk_level": score_result["risk_level"],
            "top_risks": risk_factors[:3],
            "all_risk_factors": risk_factors,
            "mitigation_focus": [f["factor"] for f in risk_factors[:2]]
        }
    
    @staticmethod
    def generate_executive_summary(analysis_result: Dict) -> str:
        """Generate executive summary of analysis"""
        comp = analysis_result["competition"]
        opp = analysis_result["market_opportunity"]
        risk = analysis_result["risk"]
        composite = analysis_result["composite_score"]
        
        summary = f"""
EXECUTIVE SUMMARY
=================

OVERALL ASSESSMENT: {composite}/100
{analysis_result['recommendation']}

KEY METRICS:
  • Competition Score: {comp['score']}/100 ({comp['risk_level']})
  • Market Opportunity: {opp['score']}/100 ({opp['opportunity_level']})
  • Risk Score: {risk['score']}/100 ({risk['risk_level']})

COMPETITION LANDSCAPE:
  {comp['insights'][0] if comp['insights'] else 'Competitive analysis complete'}

MARKET OPPORTUNITY:
  {opp['recommendations'][0] if opp['recommendations'] else 'Market opportunity identified'}

PRIMARY RISK FACTORS:
  {risk['mitigation_strategies'][0] if risk['mitigation_strategies'] else 'Risk management in place'}

STRATEGIC RECOMMENDATION:
  Based on the composite score of {composite}/100, the market presents a
  {analysis_result['recommendation'].lower().split('-')[0].strip()} opportunity.
  Key focus areas include competitive differentiation, market positioning, and
  proactive risk management.

ACTION ITEMS:
  1. Develop detailed go-to-market strategy
  2. Establish competitive intelligence monitoring
  3. Implement risk mitigation protocols
  4. Schedule quarterly re-assessment
"""
        return summary


# Export functions
__all__ = ["ScoreExplainer"]
