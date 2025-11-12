from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class InvestmentCriteria(Base):
    __tablename__ = "investment_criteria"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)  # e.g., "Conservative", "Aggressive", "Default"
    is_default = Column(Integer, default=0)  # 0 or 1, only one should be default
    
    # Cap Rate Criteria
    min_cap_rate = Column(Float)
    max_cap_rate = Column(Float)
    cap_rate_weight = Column(Float, default=0.2)
    
    # NOI Criteria
    min_noi = Column(Float)
    noi_weight = Column(Float, default=0.15)
    
    # Location Criteria
    preferred_states = Column(JSON)  # List of state codes
    preferred_cities = Column(JSON)  # List of city names
    location_weight = Column(Float, default=0.15)
    
    # Property Type Criteria
    preferred_property_types = Column(JSON)  # List of property types
    property_type_weight = Column(Float, default=0.1)
    
    # Market Trends
    preferred_market_trends = Column(JSON)  # ["growing", "stable"]
    market_trend_weight = Column(Float, default=0.1)
    
    # Tenant Quality
    min_tenant_quality = Column(String)  # e.g., "investment_grade", "credit_worthy"
    tenant_quality_weight = Column(Float, default=0.1)
    
    # Lease Terms
    preferred_lease_types = Column(JSON)  # ["NNN", "Gross"]
    lease_type_weight = Column(Float, default=0.1)
    
    # Debt Service Coverage
    min_debt_service_coverage = Column(Float)
    debt_service_coverage_weight = Column(Float, default=0.1)
    
    # Additional Criteria
    min_square_feet = Column(Float)
    max_square_feet = Column(Float)
    min_occupancy_rate = Column(Float)
    
    # Metadata
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

