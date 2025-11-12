from typing import Dict, List, Optional
from app.models.deal import Deal
from app.models.investment_criteria import InvestmentCriteria
from app.models.scoring_result import ScoringResult
from app.scoring.criteria_evaluator import CriteriaEvaluator
from app.scoring.ml_models.market_trend_predictor import MarketTrendPredictor
from app.scoring.ml_models.risk_assessor import RiskAssessor


class DealScorer:
    """Main scoring orchestrator for deals"""
    
    def __init__(self):
        self.evaluator = CriteriaEvaluator()
        self.market_trend_predictor = MarketTrendPredictor()
        self.risk_assessor = RiskAssessor()
    
    def score_deal(self, deal: Deal, criteria: InvestmentCriteria) -> ScoringResult:
        """
        Score a deal against investment criteria
        
        Returns:
            ScoringResult object with detailed scoring breakdown
        """
        # Evaluate each factor
        cap_rate_eval = self.evaluator.evaluate_cap_rate(deal, criteria)
        noi_eval = self.evaluator.evaluate_noi(deal, criteria)
        location_eval = self.evaluator.evaluate_location(deal, criteria)
        property_type_eval = self.evaluator.evaluate_property_type(deal, criteria)
        market_trend_eval = self.evaluator.evaluate_market_trend(deal, criteria)
        tenant_quality_eval = self.evaluator.evaluate_tenant_quality(deal, criteria)
        lease_type_eval = self.evaluator.evaluate_lease_type(deal, criteria)
        dscr_eval = self.evaluator.evaluate_debt_service_coverage(deal, criteria)
        
        # Calculate weighted total score
        total_score = (
            cap_rate_eval["score"] * criteria.cap_rate_weight +
            noi_eval["score"] * criteria.noi_weight +
            location_eval["score"] * criteria.location_weight +
            property_type_eval["score"] * criteria.property_type_weight +
            market_trend_eval["score"] * criteria.market_trend_weight +
            tenant_quality_eval["score"] * criteria.tenant_quality_weight +
            lease_type_eval["score"] * criteria.lease_type_weight +
            dscr_eval["score"] * criteria.debt_service_coverage_weight
        )
        
        # Normalize to 0-100
        total_weight = (
            criteria.cap_rate_weight +
            criteria.noi_weight +
            criteria.location_weight +
            criteria.property_type_weight +
            criteria.market_trend_weight +
            criteria.tenant_quality_weight +
            criteria.lease_type_weight +
            criteria.debt_service_coverage_weight
        )
        
        if total_weight > 0:
            total_score = total_score / total_weight
        else:
            total_score = 50.0  # Default if no weights
        
        # Determine recommendation
        recommendation = self._get_recommendation(total_score)
        
        # Identify strengths and weaknesses
        strengths, weaknesses = self._identify_strengths_weaknesses({
            "cap_rate": cap_rate_eval,
            "noi": noi_eval,
            "location": location_eval,
            "property_type": property_type_eval,
            "market_trend": market_trend_eval,
            "tenant_quality": tenant_quality_eval,
            "lease_type": lease_type_eval,
            "debt_service_coverage": dscr_eval
        })
        
        # Create breakdown dictionary
        breakdown = {
            "cap_rate": {
                "score": cap_rate_eval["score"],
                "weight": criteria.cap_rate_weight,
                "explanation": cap_rate_eval["explanation"]
            },
            "noi": {
                "score": noi_eval["score"],
                "weight": criteria.noi_weight,
                "explanation": noi_eval["explanation"]
            },
            "location": {
                "score": location_eval["score"],
                "weight": criteria.location_weight,
                "explanation": location_eval["explanation"]
            },
            "property_type": {
                "score": property_type_eval["score"],
                "weight": criteria.property_type_weight,
                "explanation": property_type_eval["explanation"]
            },
            "market_trend": {
                "score": market_trend_eval["score"],
                "weight": criteria.market_trend_weight,
                "explanation": market_trend_eval["explanation"]
            },
            "tenant_quality": {
                "score": tenant_quality_eval["score"],
                "weight": criteria.tenant_quality_weight,
                "explanation": tenant_quality_eval["explanation"]
            },
            "lease_type": {
                "score": lease_type_eval["score"],
                "weight": criteria.lease_type_weight,
                "explanation": lease_type_eval["explanation"]
            },
            "debt_service_coverage": {
                "score": dscr_eval["score"],
                "weight": criteria.debt_service_coverage_weight,
                "explanation": dscr_eval["explanation"]
            }
        }
        
        # Create ScoringResult
        scoring_result = ScoringResult(
            deal_id=deal.id,
            criteria_id=criteria.id,
            total_score=total_score,
            score_percentage=total_score,
            cap_rate_score=cap_rate_eval["score"],
            noi_score=noi_eval["score"],
            location_score=location_eval["score"],
            property_type_score=property_type_eval["score"],
            market_trend_score=market_trend_eval["score"],
            tenant_quality_score=tenant_quality_eval["score"],
            lease_type_score=lease_type_eval["score"],
            debt_service_coverage_score=dscr_eval["score"],
            breakdown=breakdown,
            recommendation=recommendation,
            strengths=strengths,
            weaknesses=weaknesses
        )
        
        return scoring_result
    
    def _get_recommendation(self, score: float) -> str:
        """Get recommendation based on total score"""
        if score >= 80:
            return "strong_buy"
        elif score >= 65:
            return "buy"
        elif score >= 50:
            return "hold"
        else:
            return "pass"
    
    def _identify_strengths_weaknesses(self, evaluations: Dict) -> tuple:
        """Identify strengths and weaknesses from evaluations"""
        strengths = []
        weaknesses = []
        
        for factor, eval_result in evaluations.items():
            score = eval_result["score"]
            explanation = eval_result["explanation"]
            
            if score >= 80:
                strengths.append(f"{factor.replace('_', ' ').title()}: {explanation}")
            elif score < 50:
                weaknesses.append(f"{factor.replace('_', ' ').title()}: {explanation}")
        
        return strengths, weaknesses

