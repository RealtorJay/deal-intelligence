import logging
from typing import Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.scraping_job import ScrapingJob, JobStatus
from app.models.deal import Deal
from app.scrapers.loopnet_scraper import LoopNetScraper
from app.scrapers.costar_scraper import CoStarScraper
from app.scrapers.off_market_scraper import OffMarketScraper
from app.jobs.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="scrape_listings")
def scrape_listings_task(self, job_id: int, source: str, search_params: Optional[Dict] = None):
    """
    Celery task to scrape listings from a source
    
    Args:
        job_id: ID of the scraping job
        source: Source to scrape from (loopnet, costar, etc.)
        search_params: Search parameters for the scraper
    """
    db: Session = SessionLocal()
    
    try:
        # Update job status
        job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
        if not job:
            logger.error(f"Scraping job {job_id} not found")
            return
        
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()
        job.celery_task_id = self.request.id
        db.commit()
        
        # Initialize appropriate scraper
        scraper = None
        if source == "loopnet":
            scraper = LoopNetScraper()
        elif source == "costar":
            scraper = CoStarScraper()
        elif source == "off_market":
            scraper = OffMarketScraper()
        else:
            raise ValueError(f"Unknown source: {source}")
        
        # Scrape listings
        with scraper:
            listings = scraper.scrape_listings(search_params)
        
        # Save listings to database
        saved_count = 0
        failed_count = 0
        
        for listing_data in listings:
            try:
                # Check if deal already exists
                existing_deal = db.query(Deal).filter(
                    Deal.source == listing_data['source'],
                    Deal.source_id == listing_data.get('source_id')
                ).first()
                
                if existing_deal:
                    # Update existing deal
                    for key, value in listing_data.items():
                        if value is not None:
                            setattr(existing_deal, key, value)
                    existing_deal.updated_at = datetime.utcnow()
                else:
                    # Create new deal
                    deal = Deal(**listing_data)
                    db.add(deal)
                
                saved_count += 1
            except Exception as e:
                logger.error(f"Error saving listing: {e}")
                failed_count += 1
                continue
        
        db.commit()
        
        # Update job status
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.utcnow()
        job.total_listings_found = len(listings)
        job.listings_scraped = saved_count
        job.listings_failed = failed_count
        db.commit()
        
        logger.info(f"Scraping job {job_id} completed: {saved_count} saved, {failed_count} failed")
        
    except Exception as e:
        logger.error(f"Error in scraping task {job_id}: {e}", exc_info=True)
        
        # Update job status to failed
        if job:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            db.commit()
        
        raise
    
    finally:
        db.close()

