from typing import Dict, Optional
from app.models.deal import Deal
from app.models.investment_criteria import InvestmentCriteria


class CriteriaEvaluator:
    """Evaluates deals against investment criteria"""
    
    @staticmethod
    def evaluate_cap_rate(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate cap rate against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.cap_rate or not criteria.min_cap_rate:
            return {"score": 50.0, "explanation": "Insufficient data for cap rate evaluation"}
        
        # Check if within range
        if criteria.max_cap_rate:
            if criteria.min_cap_rate <= deal.cap_rate <= criteria.max_cap_rate:
                score = 100.0
                explanation = f"Cap rate {deal.cap_rate:.2f}% is within preferred range ({criteria.min_cap_rate:.2f}% - {criteria.max_cap_rate:.2f}%)"
            elif deal.cap_rate < criteria.min_cap_rate:
                # Too low - calculate penalty
                diff = criteria.min_cap_rate - deal.cap_rate
                penalty = min(diff * 10, 50)  # Max 50 point penalty
                score = max(50.0 - penalty, 0.0)
                explanation = f"Cap rate {deal.cap_rate:.2f}% is below minimum {criteria.min_cap_rate:.2f}%"
            else:
                # Too high - calculate penalty
                diff = deal.cap_rate - criteria.max_cap_rate
                penalty = min(diff * 10, 50)
                score = max(50.0 - penalty, 0.0)
                explanation = f"Cap rate {deal.cap_rate:.2f}% is above maximum {criteria.max_cap_rate:.2f}%"
        else:
            # Only minimum specified
            if deal.cap_rate >= criteria.min_cap_rate:
                score = 100.0
                explanation = f"Cap rate {deal.cap_rate:.2f}% meets minimum {criteria.min_cap_rate:.2f}%"
            else:
                diff = criteria.min_cap_rate - deal.cap_rate
                penalty = min(diff * 10, 50)
                score = max(50.0 - penalty, 0.0)
                explanation = f"Cap rate {deal.cap_rate:.2f}% is below minimum {criteria.min_cap_rate:.2f}%"
        
        return {"score": score, "explanation": explanation}
    
    @staticmethod
    def evaluate_noi(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate NOI against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.noi or not criteria.min_noi:
            return {"score": 50.0, "explanation": "Insufficient data for NOI evaluation"}
        
        if deal.noi >= criteria.min_noi:
            score = 100.0
            explanation = f"NOI ${deal.noi:,.0f} meets minimum ${criteria.min_noi:,.0f}"
        else:
            # Calculate penalty based on how far below minimum
            ratio = deal.noi / criteria.min_noi if criteria.min_noi > 0 else 0
            score = max(ratio * 100, 0.0)
            explanation = f"NOI ${deal.noi:,.0f} is below minimum ${criteria.min_noi:,.0f}"
        
        return {"score": score, "explanation": explanation}
    
    @staticmethod
    def evaluate_location(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate location against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.state:
            return {"score": 50.0, "explanation": "No location data available"}
        
        # Check state
        state_match = False
        if criteria.preferred_states:
            state_match = deal.state.upper() in [s.upper() for s in criteria.preferred_states]
            if state_match:
                score += 60.0
                explanation = f"State {deal.state} is in preferred list"
        
        # Check city
        city_match = False
        if criteria.preferred_cities and deal.city:
            city_match = deal.city.lower() in [c.lower() for c in criteria.preferred_cities]
            if city_match:
                score += 40.0
                if explanation:
                    explanation += f", city {deal.city} is in preferred list"
                else:
                    explanation = f"City {deal.city} is in preferred list"
        
        if not state_match and not city_match:
            if criteria.preferred_states or criteria.preferred_cities:
                score = 30.0
                explanation = f"Location {deal.city or ''} {deal.state} not in preferred areas"
            else:
                score = 50.0
                explanation = "No location preferences specified"
        
        return {"score": min(score, 100.0), "explanation": explanation}
    
    @staticmethod
    def evaluate_property_type(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate property type against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.property_type:
            return {"score": 50.0, "explanation": "No property type data"}
        
        if not criteria.preferred_property_types:
            return {"score": 50.0, "explanation": "No property type preferences specified"}
        
        deal_type_str = deal.property_type.value if hasattr(deal.property_type, 'value') else str(deal.property_type)
        preferred_types = [pt.lower() for pt in criteria.preferred_property_types]
        
        if deal_type_str.lower() in preferred_types:
            score = 100.0
            explanation = f"Property type {deal_type_str} is in preferred list"
        else:
            score = 20.0
            explanation = f"Property type {deal_type_str} not in preferred list"
        
        return {"score": score, "explanation": explanation}
    
    @staticmethod
    def evaluate_market_trend(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate market trend against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.market_trend:
            return {"score": 50.0, "explanation": "No market trend data"}
        
        if not criteria.preferred_market_trends:
            return {"score": 50.0, "explanation": "No market trend preferences specified"}
        
        deal_trend = deal.market_trend.lower()
        preferred_trends = [t.lower() for t in criteria.preferred_market_trends]
        
        if deal_trend in preferred_trends:
            score = 100.0
            explanation = f"Market trend '{deal.market_trend}' is preferred"
        else:
            # Partial scoring based on trend
            if deal_trend == "growing" and "stable" in preferred_trends:
                score = 70.0
            elif deal_trend == "stable" and "growing" in preferred_trends:
                score = 80.0
            else:
                score = 30.0
            explanation = f"Market trend '{deal.market_trend}' not in preferred list"
        
        return {"score": score, "explanation": explanation}
    
    @staticmethod
    def evaluate_tenant_quality(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate tenant quality against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.tenant_quality:
            return {"score": 50.0, "explanation": "No tenant quality data"}
        
        if not criteria.min_tenant_quality:
            return {"score": 50.0, "explanation": "No tenant quality preferences specified"}
        
        quality_hierarchy = {
            "investment_grade": 3,
            "credit_worthy": 2,
            "credit_worthy": 1,
            "other": 0
        }
        
        deal_quality = deal.tenant_quality.lower()
        min_quality = criteria.min_tenant_quality.lower()
        
        deal_level = quality_hierarchy.get(deal_quality, 0)
        min_level = quality_hierarchy.get(min_quality, 0)
        
        if deal_level >= min_level:
            score = 100.0
            explanation = f"Tenant quality '{deal.tenant_quality}' meets minimum '{criteria.min_tenant_quality}'"
        else:
            score = 30.0
            explanation = f"Tenant quality '{deal.tenant_quality}' below minimum '{criteria.min_tenant_quality}'"
        
        return {"score": score, "explanation": explanation}
    
    @staticmethod
    def evaluate_lease_type(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate lease type against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.lease_type:
            return {"score": 50.0, "explanation": "No lease type data"}
        
        if not criteria.preferred_lease_types:
            return {"score": 50.0, "explanation": "No lease type preferences specified"}
        
        deal_lease = deal.lease_type.lower()
        preferred_leases = [lt.lower() for lt in criteria.preferred_lease_types]
        
        if deal_lease in preferred_leases:
            score = 100.0
            explanation = f"Lease type '{deal.lease_type}' is in preferred list"
        else:
            score = 40.0
            explanation = f"Lease type '{deal.lease_type}' not in preferred list"
        
        return {"score": score, "explanation": explanation}
    
    @staticmethod
    def evaluate_debt_service_coverage(deal: Deal, criteria: InvestmentCriteria) -> Dict:
        """Evaluate debt service coverage against criteria"""
        score = 0.0
        explanation = ""
        
        if not deal.debt_service_coverage or not criteria.min_debt_service_coverage:
            return {"score": 50.0, "explanation": "Insufficient data for debt service coverage evaluation"}
        
        if deal.debt_service_coverage >= criteria.min_debt_service_coverage:
            score = 100.0
            explanation = f"DSCR {deal.debt_service_coverage:.2f} meets minimum {criteria.min_debt_service_coverage:.2f}"
        else:
            # Calculate penalty
            ratio = deal.debt_service_coverage / criteria.min_debt_service_coverage if criteria.min_debt_service_coverage > 0 else 0
            score = max(ratio * 100, 0.0)
            explanation = f"DSCR {deal.debt_service_coverage:.2f} is below minimum {criteria.min_debt_service_coverage:.2f}"
        
        return {"score": score, "explanation": explanation}

