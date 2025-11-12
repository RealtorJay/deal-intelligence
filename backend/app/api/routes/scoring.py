from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.scoring_result import ScoringResult
from app.models.deal import Deal
from app.models.investment_criteria import InvestmentCriteria
from app.scoring.deal_scorer import DealScorer
from pydantic import BaseModel

router = APIRouter()
scorer = DealScorer()


class ScoringResultResponse(BaseModel):
    id: int
    deal_id: int
    criteria_id: int
    total_score: float
    score_percentage: float
    recommendation: Optional[str]
    breakdown: Optional[dict] = None
    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    
    class Config:
        from_attributes = True


@router.post("/scoring/score/{deal_id}", response_model=ScoringResultResponse)
async def score_deal(
    deal_id: int,
    criteria_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Score a deal using investment criteria"""
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    
    # Get criteria (use default if not specified)
    if criteria_id:
        criteria = db.query(InvestmentCriteria).filter(InvestmentCriteria.id == criteria_id).first()
    else:
        criteria = db.query(InvestmentCriteria).filter(InvestmentCriteria.is_default == 1).first()
    
    if not criteria:
        raise HTTPException(status_code=404, detail="Investment criteria not found")
    
    # Check if scoring result already exists
    existing_result = db.query(ScoringResult).filter(
        ScoringResult.deal_id == deal_id,
        ScoringResult.criteria_id == criteria.id
    ).first()
    
    # Score the deal
    scoring_result = scorer.score_deal(deal, criteria)
    
    if existing_result:
        # Update existing result
        for key, value in scoring_result.__dict__.items():
            if not key.startswith('_') and key != 'id':
                setattr(existing_result, key, value)
        db.commit()
        db.refresh(existing_result)
        return existing_result
    else:
        # Create new result
        db.add(scoring_result)
        db.commit()
        db.refresh(scoring_result)
        return scoring_result


@router.get("/scoring/results/{deal_id}", response_model=List[ScoringResultResponse])
async def get_scoring_results(deal_id: int, db: Session = Depends(get_db)):
    """Get scoring results for a deal"""
    results = db.query(ScoringResult).filter(ScoringResult.deal_id == deal_id).all()
    return results


@router.post("/scoring/batch")
async def batch_score_deals(
    deal_ids: List[int],
    criteria_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Score multiple deals at once"""
    results = []
    for deal_id in deal_ids:
        try:
            result = await score_deal(deal_id, criteria_id, db)
            results.append(result)
        except Exception as e:
            results.append({"deal_id": deal_id, "error": str(e)})
    return results

