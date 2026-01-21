# 🚀 Quick Start Guide

## The application is 100% complete and ready to run!

### What You Need

1. **Reddit API Credentials** (5 minutes to get)
2. **Anthropic API Key** (optional, for AI analysis)
3. **Docker installed** (easiest way to run)

---

## Option 1: Run with Docker (Recommended - 5 minutes)

### Step 1: Get Reddit API Credentials

1. Go to: https://www.reddit.com/prefs/apps
2. Click **"Create App"** or **"Create Another App"**
3. Fill in:
   - **name**: `RedditInsights` (or any name)
   - **App type**: Select **"script"**
   - **redirect uri**: `http://localhost:8080`
4. Click **"Create app"**
5. Copy these values:
   - **client_id**: The string under "personal use script"
   - **client_secret**: The "secret" value

### Step 2: Configure Environment

```bash
cd backend
cp .env.example .env
# Edit .env and add your credentials:
# REDDIT_CLIENT_ID=your_client_id_here
# REDDIT_CLIENT_SECRET=your_client_secret_here
# ANTHROPIC_API_KEY=your_key_here (optional)
```

### Step 3: Start Everything

```bash
# From project root
docker-compose up -d
```

### Step 4: Open the App

Go to: **http://localhost:3000**

1. Click "Sign up" and create an account
2. Enter subreddits (e.g., "saas, entrepreneur, startups")
3. Click "Start Analysis"
4. Watch real-time progress
5. View results with pain points and threads!

---

## Option 2: Run Manually (For Development)

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL
- Redis

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your credentials

# Run database migrations
alembic upgrade head

# Start backend (Terminal 1)
uvicorn app.main:app --reload

# Start Celery worker (Terminal 2)
celery -A app.tasks worker --loglevel=info
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Open: **http://localhost:3000**

---

## Push to GitHub

```bash
# Create a new repository on GitHub: https://github.com/new

# Then run:
git remote add origin https://github.com/YOUR_USERNAME/reddit-insights-saas.git
git push -u origin main
```

---

## What You Can Do

### 1. Find Software Pain Points
- Enter any subreddits (saas, entrepreneur, programming, etc.)
- System automatically finds discussions about paid software
- Extracts complaints and frustrations

### 2. AI Analysis
- Claude AI categorizes pain points
- Assigns severity levels (High/Medium/Low)
- Calculates market validation scores (1-10)
- Identifies opportunity areas

### 3. Thread Highlights
- Direct links to most relevant Reddit threads
- Filter by product
- See engagement metrics (upvotes, comments)

### 4. Track Multiple Jobs
- Dashboard shows all your analyses
- Real-time progress updates
- Historical results

---

## Troubleshooting

### "Module not found" errors
```bash
# Backend
pip install -r requirements.txt

# Frontend
npm install
```

### "Database connection failed"
```bash
# Make sure PostgreSQL is running
docker-compose up -d postgres

# Or install PostgreSQL locally
```

### "Redis connection failed"
```bash
# Make sure Redis is running
docker-compose up -d redis

# Or install Redis locally
```

### "No results found"
- Try different subreddits
- Increase max_posts in settings
- Change time range to "year" for more data

---

## API Endpoints

Once running, view API docs at:
- **http://localhost:8000/docs** (Swagger UI)
- **http://localhost:8000/redoc** (ReDoc)

---

## Deploy to Production

### Recommended Platforms

**Backend + Database + Redis:**
- **Railway** (easiest): https://railway.app
- **Render**: https://render.com
- **Fly.io**: https://fly.io

**Frontend:**
- **Vercel** (easiest): https://vercel.com
- **Netlify**: https://netlify.com

### Deployment Steps

1. Push to GitHub (see above)
2. Connect Railway to your GitHub repo
3. Deploy backend + PostgreSQL + Redis on Railway
4. Deploy frontend to Vercel
5. Update frontend .env with production API URL

**Total cost**: $0-20/month (all have free tiers)

---

## Next Steps

1. ✅ **Run the app locally**
2. ✅ **Create your first analysis**
3. ✅ **View the results**
4. 📤 **Push to GitHub**
5. 🚀 **Deploy to production**

---

## Support

- 📖 See [README.md](README.md) for detailed docs
- 🐛 Check [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for troubleshooting
- 📊 Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for technical details

---

## You're all set! 🎉

The application is **100% complete** and ready to use. Just add your API keys and start discovering market opportunities!
