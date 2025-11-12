from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class PropertyType(str, enum.Enum):
    OFFICE = "office"
    RETAIL = "retail"
    INDUSTRIAL = "industrial"
    MULTIFAMILY = "multifamily"
    MIXED_USE = "mixed_use"
    OTHER = "other"


class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, index=True)  # loopnet, costar, off_market
    source_id = Column(String, index=True)  # Original ID from source
    title = Column(String)
    description = Column(Text)
    
    # Location
    address = Column(String)
    city = Column(String, index=True)
    state = Column(String, index=True)
    zip_code = Column(String)
    county = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    
    # Property Details
    property_type = Column(Enum(PropertyType), index=True)
    square_feet = Column(Float)
    lot_size = Column(Float)
    year_built = Column(Integer)
    number_of_units = Column(Integer)
    number_of_floors = Column(Integer)
    
    # Financials
    asking_price = Column(Float)
    price_per_sqft = Column(Float)
    cap_rate = Column(Float)
    noi = Column(Float)  # Net Operating Income
    gross_rent = Column(Float)
    operating_expenses = Column(Float)
    
    # Additional Details
    occupancy_rate = Column(Float)
    lease_type = Column(String)  # NNN, Gross, Modified Gross, etc.
    tenant_quality = Column(String)  # Credit rating or quality assessment
    
    # Market Data
    market_trend = Column(String)  # growing, stable, declining
    market_notes = Column(Text)
    
    # Debt Service
    debt_service_coverage = Column(Float)
    loan_amount = Column(Float)
    interest_rate = Column(Float)
    
    # Metadata
    url = Column(String)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    scoring_results = relationship("ScoringResult", back_populates="deal", cascade="all, delete-orphan")
    proformas = relationship("ProForma", back_populates="deal", cascade="all, delete-orphan")

