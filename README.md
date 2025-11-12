# AI-Powered Deal Intelligence & Analysis System

Automated Deal Flow Pipeline that scrapes LoopNet, CoStar, and off-market sources, automatically scores deals based on investment criteria, and generates detailed pro formas in seconds.

## Architecture

- **Backend**: Python/FastAPI with PostgreSQL
- **Frontend**: TypeScript/React with Tailwind CSS
- **Scraping**: Selenium, BeautifulSoup4
- **AI/ML**: scikit-learn for deal scoring
- **Background Jobs**: Celery with Redis

## Setup

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database credentials
```

### Frontend Setup

```bash
cd frontend
npm install
```

### Database Setup

```bash
docker-compose up -d  # Starts PostgreSQL and Redis
```

### Running the Application

**Backend:**
```bash
cd backend
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm start
```

## Features

- Automated scraping from multiple sources (LoopNet, CoStar, off-market)
- AI-powered deal scoring based on investment criteria
- Automated pro forma generation
- Multiple export formats (PDF, Excel, CSV, JSON)
- Web dashboard for deal management

## License

MIT

