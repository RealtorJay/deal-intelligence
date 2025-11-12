from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class ProForma(Base):
    __tablename__ = "proformas"

    id = Column(Integer, primary_key=True, index=True)
    deal_id = Column(Integer, ForeignKey("deals.id"), index=True)
    
    # Pro Forma Data (stored as JSON for flexibility)
    income_statement = Column(JSON)  # Year-by-year income projections
    expense_statement = Column(JSON)  # Year-by-year expense projections
    cash_flow_statement = Column(JSON)  # Year-by-year cash flow
    assumptions = Column(JSON)  # Key assumptions used
    
    # Key Metrics
    noi = Column(Float)
    cap_rate = Column(Float)
    irr = Column(Float)  # Internal Rate of Return
    cash_on_cash_return = Column(Float)
    net_present_value = Column(Float)
    
    # Projection Period
    projection_years = Column(Integer, default=10)
    
    # Notes
    notes = Column(Text)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    deal = relationship("Deal", back_populates="proformas")

