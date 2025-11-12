from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.investment_criteria import InvestmentCriteria
from pydantic import BaseModel

router = APIRouter()


class InvestmentCriteriaResponse(BaseModel):
    id: int
    name: str
    is_default: int
    min_cap_rate: Optional[float]
    max_cap_rate: Optional[float]
    
    class Config:
        from_attributes = True


class InvestmentCriteriaCreate(BaseModel):
    name: str
    is_default: bool = False
    description: Optional[str] = None
    
    # Cap Rate
    min_cap_rate: Optional[float] = None
    max_cap_rate: Optional[float] = None
    cap_rate_weight: Optional[float] = 0.2
    
    # NOI
    min_noi: Optional[float] = None
    noi_weight: Optional[float] = 0.15
    
    # Location
    preferred_states: Optional[List[str]] = None
    preferred_cities: Optional[List[str]] = None
    location_weight: Optional[float] = 0.15
    
    # Property Type
    preferred_property_types: Optional[List[str]] = None
    property_type_weight: Optional[float] = 0.1
    
    # Market Trends
    preferred_market_trends: Optional[List[str]] = None
    market_trend_weight: Optional[float] = 0.1
    
    # Tenant Quality
    min_tenant_quality: Optional[str] = None
    tenant_quality_weight: Optional[float] = 0.1
    
    # Lease Terms
    preferred_lease_types: Optional[List[str]] = None
    lease_type_weight: Optional[float] = 0.1
    
    # Debt Service Coverage
    min_debt_service_coverage: Optional[float] = None
    debt_service_coverage_weight: Optional[float] = 0.1
    
    # Additional
    min_square_feet: Optional[float] = None
    max_square_feet: Optional[float] = None
    min_occupancy_rate: Optional[float] = None


@router.get("/investment-criteria", response_model=List[InvestmentCriteriaResponse])
async def get_investment_criteria(db: Session = Depends(get_db)):
    """Get all investment criteria"""
    criteria = db.query(InvestmentCriteria).all()
    return criteria


@router.get("/investment-criteria/{criteria_id}", response_model=InvestmentCriteriaResponse)
async def get_investment_criteria_detail(criteria_id: int, db: Session = Depends(get_db)):
    """Get a specific investment criteria"""
    criteria = db.query(InvestmentCriteria).filter(InvestmentCriteria.id == criteria_id).first()
    if not criteria:
        raise HTTPException(status_code=404, detail="Investment criteria not found")
    return criteria


@router.post("/investment-criteria", response_model=InvestmentCriteriaResponse)
async def create_investment_criteria(
    criteria_data: InvestmentCriteriaCreate,
    db: Session = Depends(get_db)
):
    """Create new investment criteria"""
    # If this is set as default, unset other defaults
    if criteria_data.is_default:
        db.query(InvestmentCriteria).update({InvestmentCriteria.is_default: 0})
    
    criteria = InvestmentCriteria(
        name=criteria_data.name,
        is_default=1 if criteria_data.is_default else 0,
        description=criteria_data.description,
        min_cap_rate=criteria_data.min_cap_rate,
        max_cap_rate=criteria_data.max_cap_rate,
        cap_rate_weight=criteria_data.cap_rate_weight or 0.2,
        min_noi=criteria_data.min_noi,
        noi_weight=criteria_data.noi_weight or 0.15,
        preferred_states=criteria_data.preferred_states,
        preferred_cities=criteria_data.preferred_cities,
        location_weight=criteria_data.location_weight or 0.15,
        preferred_property_types=criteria_data.preferred_property_types,
        property_type_weight=criteria_data.property_type_weight or 0.1,
        preferred_market_trends=criteria_data.preferred_market_trends,
        market_trend_weight=criteria_data.market_trend_weight or 0.1,
        min_tenant_quality=criteria_data.min_tenant_quality,
        tenant_quality_weight=criteria_data.tenant_quality_weight or 0.1,
        preferred_lease_types=criteria_data.preferred_lease_types,
        lease_type_weight=criteria_data.lease_type_weight or 0.1,
        min_debt_service_coverage=criteria_data.min_debt_service_coverage,
        debt_service_coverage_weight=criteria_data.debt_service_coverage_weight or 0.1,
        min_square_feet=criteria_data.min_square_feet,
        max_square_feet=criteria_data.max_square_feet,
        min_occupancy_rate=criteria_data.min_occupancy_rate
    )
    db.add(criteria)
    db.commit()
    db.refresh(criteria)
    return criteria


@router.put("/investment-criteria/{criteria_id}", response_model=InvestmentCriteriaResponse)
async def update_investment_criteria(
    criteria_id: int,
    criteria_data: InvestmentCriteriaCreate,
    db: Session = Depends(get_db)
):
    """Update existing investment criteria"""
    criteria = db.query(InvestmentCriteria).filter(InvestmentCriteria.id == criteria_id).first()
    if not criteria:
        raise HTTPException(status_code=404, detail="Investment criteria not found")
    
    # If this is set as default, unset other defaults
    if criteria_data.is_default:
        db.query(InvestmentCriteria).filter(InvestmentCriteria.id != criteria_id).update({InvestmentCriteria.is_default: 0})
    
    # Update all fields
    for field, value in criteria_data.dict(exclude_unset=True).items():
        if field == "is_default":
            setattr(criteria, field, 1 if value else 0)
        else:
            setattr(criteria, field, value)
    
    db.commit()
    db.refresh(criteria)
    return criteria


@router.delete("/investment-criteria/{criteria_id}")
async def delete_investment_criteria(criteria_id: int, db: Session = Depends(get_db)):
    """Delete investment criteria"""
    criteria = db.query(InvestmentCriteria).filter(InvestmentCriteria.id == criteria_id).first()
    if not criteria:
        raise HTTPException(status_code=404, detail="Investment criteria not found")
    
    db.delete(criteria)
    db.commit()
    return {"message": "Investment criteria deleted successfully"}

