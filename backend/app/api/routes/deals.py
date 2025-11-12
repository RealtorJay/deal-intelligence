from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.deal import Deal, PropertyType
from pydantic import BaseModel

router = APIRouter()


class DealResponse(BaseModel):
    id: int
    source: str
    source_id: Optional[str]
    title: Optional[str]
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    property_type: Optional[str]
    asking_price: Optional[float]
    cap_rate: Optional[float]
    noi: Optional[float]
    
    class Config:
        from_attributes = True


@router.get("/deals", response_model=List[DealResponse])
async def get_deals(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    source: Optional[str] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Get list of deals with optional filtering"""
    query = db.query(Deal)
    
    if source:
        query = query.filter(Deal.source == source)
    if city:
        query = query.filter(Deal.city.ilike(f"%{city}%"))
    if state:
        query = query.filter(Deal.state == state.upper())
    if property_type:
        query = query.filter(Deal.property_type == property_type)
    if min_price:
        query = query.filter(Deal.asking_price >= min_price)
    if max_price:
        query = query.filter(Deal.asking_price <= max_price)
    
    deals = query.order_by(Deal.created_at.desc()).offset(skip).limit(limit).all()
    return deals


@router.get("/deals/{deal_id}", response_model=DealResponse)
async def get_deal(deal_id: int, db: Session = Depends(get_db)):
    """Get a specific deal by ID"""
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return deal


@router.delete("/deals/{deal_id}")
async def delete_deal(deal_id: int, db: Session = Depends(get_db)):
    """Delete a deal"""
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    db.delete(deal)
    db.commit()
    return {"message": "Deal deleted successfully"}

