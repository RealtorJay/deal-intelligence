# Deployment Guide

## Quick Deploy to Render (Recommended)

### Step 1: Push to GitHub

```bash
cd /Users/jordanmcclelland/deal-intelligence
git add .
git commit -m "Initial deployment ready"
# Create a new repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/deal-intelligence.git
git push -u origin main
```

### Step 2: Deploy on Render

1. Go to [render.com](https://render.com) and sign up/login
2. Create a new PostgreSQL database:
   - Name: `deal-intelligence-db`
   - Save the Internal Database URL
3. Create a new Redis instance:
   - Name: `deal-intelligence-redis`
   - Save the Internal Redis URL
4. Create a new Web Service for Backend:
   - Connect your GitHub repo
   - Name: `deal-intelligence-api`
   - Root Directory: `backend`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Add Environment Variables:
     - `DATABASE_URL`: (from PostgreSQL - use Internal Database URL)
     - `REDIS_URL`: (from Redis - use Internal Redis URL)
     - `SECRET_KEY`: (generate: `openssl rand -hex 32`)
     - `ALGORITHM`: `HS256`
     - `ACCESS_TOKEN_EXPIRE_MINUTES`: `30`
     - `CORS_ORIGINS`: `https://your-frontend-url.onrender.com,http://localhost:3000`
     - `ENVIRONMENT`: `production`
5. Create a new Static Site for Frontend:
   - Connect your GitHub repo
   - Name: `deal-intelligence-frontend`
   - Root Directory: `frontend`
   - Build Command: `npm install && npm run build`
   - Publish Directory: `dist`
   - Add Environment Variable:
     - `VITE_API_URL`: `https://deal-intelligence-api.onrender.com/api/v1`

### Step 3: Update CORS

After frontend is deployed, update the backend CORS_ORIGINS to include your frontend URL.

## Alternative: Railway Deployment

1. Go to [railway.app](https://railway.app)
2. New Project → Deploy from GitHub
3. Add PostgreSQL service
4. Add Redis service
5. Deploy backend with environment variables
6. Deploy frontend separately or use Vercel

## Local Testing Before Deployment

```bash
# Terminal 1: Start database services
docker-compose up -d

# Terminal 2: Start backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Terminal 3: Start frontend
cd frontend
npm install
npm run dev

# Terminal 4: Start Celery worker
cd backend
source venv/bin/activate
celery -A app.jobs.celery_app worker --loglevel=info
```

