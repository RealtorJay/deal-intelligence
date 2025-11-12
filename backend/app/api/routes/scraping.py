from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.scraping_job import ScrapingJob, JobStatus
from app.jobs.scraping_processor import scrape_listings_task
from pydantic import BaseModel
from datetime import datetime
import json

router = APIRouter()


class ScrapingJobResponse(BaseModel):
    id: int
    source: str
    status: str
    total_listings_found: int
    listings_scraped: int
    listings_failed: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ScrapingJobRequest(BaseModel):
    source: str
    search_query: Optional[dict] = None


@router.post("/scraping/jobs", response_model=ScrapingJobResponse)
async def create_scraping_job(
    job_request: ScrapingJobRequest,
    db: Session = Depends(get_db)
):
    """Create a new scraping job and start it in the background"""
    # Validate source
    valid_sources = ["loopnet", "costar", "off_market"]
    if job_request.source not in valid_sources:
        raise HTTPException(status_code=400, detail=f"Invalid source. Must be one of: {valid_sources}")
    
    job = ScrapingJob(
        source=job_request.source,
        status=JobStatus.PENDING,
        search_query=json.dumps(job_request.search_query) if job_request.search_query else None
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Start background task
    try:
        scrape_listings_task.delay(
            job_id=job.id,
            source=job_request.source,
            search_params=job_request.search_query
        )
    except Exception as e:
        # If task fails to start, mark job as failed
        job.status = JobStatus.FAILED
        job.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to start scraping job: {e}")
    
    return job


@router.get("/scraping/jobs", response_model=List[ScrapingJobResponse])
async def get_scraping_jobs(
    skip: int = 0,
    limit: int = 100,
    source: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of scraping jobs"""
    query = db.query(ScrapingJob)
    
    if source:
        query = query.filter(ScrapingJob.source == source)
    if status:
        query = query.filter(ScrapingJob.status == status)
    
    jobs = query.order_by(ScrapingJob.created_at.desc()).offset(skip).limit(limit).all()
    return jobs


@router.get("/scraping/jobs/{job_id}", response_model=ScrapingJobResponse)
async def get_scraping_job(job_id: int, db: Session = Depends(get_db)):
    """Get a specific scraping job"""
    job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    return job

