from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.proforma import ProForma
from app.models.deal import Deal
from app.proforma.proforma_engine import ProFormaEngine
from pydantic import BaseModel
from typing import Optional, Dict

router = APIRouter()
proforma_engine = ProFormaEngine()


class ProFormaResponse(BaseModel):
    id: int
    deal_id: int
    noi: Optional[float]
    cap_rate: Optional[float]
    irr: Optional[float]
    cash_on_cash_return: Optional[float]
    net_present_value: Optional[float]
    projection_years: int
    income_statement: Optional[list] = None
    expense_statement: Optional[list] = None
    cash_flow_statement: Optional[list] = None
    assumptions: Optional[dict] = None
    
    class Config:
        from_attributes = True


class ProFormaAssumptions(BaseModel):
    income_growth_rate: Optional[float] = None
    expense_growth_rate: Optional[float] = None
    vacancy_rate: Optional[float] = None
    cap_ex_rate: Optional[float] = None
    discount_rate: Optional[float] = None
    loan_amount: Optional[float] = None
    interest_rate: Optional[float] = None
    loan_term_years: Optional[int] = None


@router.post("/proforma/generate/{deal_id}", response_model=ProFormaResponse)
async def generate_proforma(
    deal_id: int,
    projection_years: int = 10,
    assumptions: Optional[ProFormaAssumptions] = None,
    db: Session = Depends(get_db)
):
    """Generate a pro forma for a deal"""
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    
    # Convert assumptions to dict
    assumptions_dict = assumptions.dict(exclude_unset=True) if assumptions else None
    
    # Generate pro forma
    proforma = proforma_engine.generate_proforma(
        deal=deal,
        projection_years=projection_years,
        assumptions=assumptions_dict
    )
    
    # Check if pro forma already exists
    existing_proforma = db.query(ProForma).filter(ProForma.deal_id == deal_id).order_by(ProForma.created_at.desc()).first()
    
    if existing_proforma:
        # Update existing
        for key, value in proforma.__dict__.items():
            if not key.startswith('_') and key != 'id':
                setattr(existing_proforma, key, value)
        db.commit()
        db.refresh(existing_proforma)
        return existing_proforma
    else:
        # Create new
        db.add(proforma)
        db.commit()
        db.refresh(proforma)
        return proforma


@router.get("/proforma/{deal_id}", response_model=ProFormaResponse)
async def get_proforma(deal_id: int, db: Session = Depends(get_db)):
    """Get pro forma for a deal"""
    proforma = db.query(ProForma).filter(ProForma.deal_id == deal_id).order_by(ProForma.created_at.desc()).first()
    if not proforma:
        raise HTTPException(status_code=404, detail="Pro forma not found")
    return proforma


@router.get("/proforma/{deal_id}/export/{format}")
async def export_proforma(
    deal_id: int,
    format: str,
    db: Session = Depends(get_db)
):
    """Export pro forma in various formats (pdf, excel, csv, json)"""
    from fastapi.responses import Response, StreamingResponse
    from app.proforma.exporters.pdf_exporter import PDFExporter
    from app.proforma.exporters.excel_exporter import ExcelExporter
    from app.proforma.exporters.csv_exporter import CSVExporter
    from app.proforma.exporters.json_exporter import JSONExporter
    
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    
    proforma = db.query(ProForma).filter(ProForma.deal_id == deal_id).order_by(ProForma.created_at.desc()).first()
    if not proforma:
        raise HTTPException(status_code=404, detail="Pro forma not found")
    
    format_lower = format.lower()
    
    if format_lower == "pdf":
        pdf_buffer = PDFExporter.export(proforma, deal)
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=proforma_{deal_id}.pdf"}
        )
    elif format_lower == "excel" or format_lower == "xlsx":
        excel_buffer = ExcelExporter.export(proforma, deal)
        return StreamingResponse(
            excel_buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=proforma_{deal_id}.xlsx"}
        )
    elif format_lower == "csv":
        csv_content = CSVExporter.export(proforma, deal)
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=proforma_{deal_id}.csv"}
        )
    elif format_lower == "json":
        json_content = JSONExporter.export(proforma, deal)
        return Response(
            content=json_content,
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=proforma_{deal_id}.json"}
        )
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}. Supported: pdf, excel, csv, json")

