from sqlalchemy import Column, Integer, String, DateTime, Enum, Text
from sqlalchemy.sql import func
import enum
from app.database import Base


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScrapingJob(Base):
    __tablename__ = "scraping_jobs"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, index=True)  # loopnet, costar, off_market
    status = Column(Enum(JobStatus), default=JobStatus.PENDING, index=True)
    celery_task_id = Column(String, unique=True, index=True)
    
    # Job Details
    search_query = Column(Text)  # JSON string of search parameters
    total_listings_found = Column(Integer, default=0)
    listings_scraped = Column(Integer, default=0)
    listings_failed = Column(Integer, default=0)
    
    # Error Handling
    error_message = Column(Text)
    error_traceback = Column(Text)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

