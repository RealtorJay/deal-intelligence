import numpy as np
from sklearn.ensemble import RandomForestRegressor
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class RiskAssessor:
    """ML model for assessing deal risk"""
    
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train the model on historical data"""
        try:
            self.model.fit(X, y)
            self.is_trained = True
            logger.info("Risk assessor trained successfully")
        except Exception as e:
            logger.error(f"Error training risk assessor: {e}")
            raise
    
    def assess_risk(self, features: Dict) -> float:
        """
        Assess risk score for a deal (0-100, higher = more risky)
        
        Args:
            features: Dictionary with features like:
                - cap_rate
                - debt_service_coverage
                - occupancy_rate
                - tenant_quality_score
                - location_score
                - market_trend_score
        
        Returns:
            Risk score (0-100)
        """
        if not self.is_trained:
            return self._default_risk_assessment(features)
        
        try:
            # Convert features to array
            X = np.array([[
                features.get('cap_rate', 0),
                features.get('debt_service_coverage', 0),
                features.get('occupancy_rate', 0),
                features.get('tenant_quality_score', 50),
                features.get('location_score', 50),
                features.get('market_trend_score', 50),
            ]])
            
            risk_score = self.model.predict(X)[0]
            # Clamp to 0-100
            return max(0, min(100, risk_score))
        except Exception as e:
            logger.error(f"Error assessing risk: {e}")
            return self._default_risk_assessment(features)
    
    def _default_risk_assessment(self, features: Dict) -> float:
        """Default risk assessment based on simple rules"""
        dscr = features.get('debt_service_coverage', 0)
        occupancy = features.get('occupancy_rate', 0)
        cap_rate = features.get('cap_rate', 0)
        
        risk = 50.0  # Base risk
        
        # Lower DSCR = higher risk
        if dscr < 1.2:
            risk += 30
        elif dscr < 1.5:
            risk += 15
        
        # Lower occupancy = higher risk
        if occupancy < 80:
            risk += 20
        elif occupancy < 90:
            risk += 10
        
        # Very high cap rate might indicate risk
        if cap_rate > 10:
            risk += 10
        
        return max(0, min(100, risk))

