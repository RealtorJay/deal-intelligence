import numpy as np
from sklearn.ensemble import RandomForestClassifier
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class MarketTrendPredictor:
    """ML model for predicting market trends"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train the model on historical data"""
        try:
            self.model.fit(X, y)
            self.is_trained = True
            logger.info("Market trend predictor trained successfully")
        except Exception as e:
            logger.error(f"Error training market trend predictor: {e}")
            raise
    
    def predict(self, features: Dict) -> str:
        """
        Predict market trend based on deal features
        
        Args:
            features: Dictionary with features like:
                - cap_rate
                - noi
                - occupancy_rate
                - location_score (0-100)
                - property_type_encoded
        
        Returns:
            Predicted trend: "growing", "stable", or "declining"
        """
        if not self.is_trained:
            # Return default prediction if model not trained
            return self._default_prediction(features)
        
        try:
            # Convert features to array
            X = np.array([[
                features.get('cap_rate', 0),
                features.get('noi', 0),
                features.get('occupancy_rate', 0),
                features.get('location_score', 50),
                features.get('property_type_encoded', 0),
            ]])
            
            prediction = self.model.predict(X)[0]
            return prediction
        except Exception as e:
            logger.error(f"Error predicting market trend: {e}")
            return self._default_prediction(features)
    
    def _default_prediction(self, features: Dict) -> str:
        """Default prediction based on simple rules"""
        cap_rate = features.get('cap_rate', 0)
        occupancy = features.get('occupancy_rate', 0)
        
        if cap_rate > 7 and occupancy > 90:
            return "growing"
        elif cap_rate > 5 and occupancy > 85:
            return "stable"
        else:
            return "declining"

