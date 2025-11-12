from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class ScoringResult(Base):
    __tablename__ = "scoring_results"

    id = Column(Integer, primary_key=True, index=True)
    deal_id = Column(Integer, ForeignKey("deals.id"), index=True)
    criteria_id = Column(Integer, ForeignKey("investment_criteria.id"), index=True)
    
    # Overall Score
    total_score = Column(Float, index=True)  # 0-100
    score_percentage = Column(Float)  # 0-100
    
    # Individual Factor Scores (0-100 each)
    cap_rate_score = Column(Float)
    noi_score = Column(Float)
    location_score = Column(Float)
    property_type_score = Column(Float)
    market_trend_score = Column(Float)
    tenant_quality_score = Column(Float)
    lease_type_score = Column(Float)
    debt_service_coverage_score = Column(Float)
    
    # Detailed Breakdown (stored as JSON)
    breakdown = Column(JSON)  # Detailed explanation of each score
    
    # Recommendations
    recommendation = Column(String)  # "strong_buy", "buy", "hold", "pass"
    strengths = Column(JSON)  # List of strengths
    weaknesses = Column(JSON)  # List of weaknesses
    
    # Notes
    notes = Column(Text)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    deal = relationship("Deal", back_populates="scoring_results")

