from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.api.routes import deals, scraping, scoring, proforma, investment_criteria, auth

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Deal Intelligence API",
    description="Automated Deal Flow Pipeline with AI-powered scoring and pro forma generation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=settings.api_v1_prefix, tags=["auth"])
app.include_router(deals.router, prefix=settings.api_v1_prefix, tags=["deals"])
app.include_router(scraping.router, prefix=settings.api_v1_prefix, tags=["scraping"])
app.include_router(scoring.router, prefix=settings.api_v1_prefix, tags=["scoring"])
app.include_router(proforma.router, prefix=settings.api_v1_prefix, tags=["proforma"])
app.include_router(investment_criteria.router, prefix=settings.api_v1_prefix, tags=["investment-criteria"])


@app.get("/")
async def root():
    return {
        "message": "AI Deal Intelligence API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

