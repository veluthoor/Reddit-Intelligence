# Reddit Insights SaaS

A full-stack SaaS application that analyzes Reddit to find software products people are paying for and identifies their pain points. Perfect for market research, product validation, and finding opportunities.

## Features

- 🔍 **Smart Reddit Scraping**: Automatically finds discussions about paid software
- 🤖 **AI-Powered Analysis**: Uses Claude AI to categorize and summarize pain points
- 📊 **Market Validation Scores**: Ranks opportunities based on engagement and frequency
- 🎯 **Thread Highlights**: Direct links to the most relevant Reddit discussions
- 📈 **Beautiful Dashboard**: Real-time progress tracking and results visualization
- 👥 **Multi-User Support**: Full authentication and user management
- ⚡ **Background Processing**: Celery-powered async job processing
- 🔄 **Real-time Updates**: WebSocket-based progress updates

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Primary database
- **Redis**: Job queue and caching
- **Celery**: Background task processing
- **SQLAlchemy**: ORM with async support
- **PRAW**: Reddit API wrapper
- **Anthropic Claude**: AI analysis

### Frontend
- **React 18**: UI framework
- **Vite**: Build tool
- **TailwindCSS**: Styling
- **React Query**: Data fetching
- **Zustand**: State management
- **React Router**: Navigation

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Reddit API credentials
- Anthropic API key (optional, for AI analysis)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd reddit_pain_point_saas
```

### 2. Get Reddit API Credentials

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Fill in:
   - **name**: Any name (e.g., "RedditInsights")
   - **App type**: Select "script"
   - **redirect uri**: http://localhost:8080
4. Copy your credentials:
   - **client_id**: String under "personal use script"
   - **client_secret**: The "secret" value

### 3. Configure Environment

```bash
# Backend
cd backend
cp .env.example .env
# Edit .env and add your Reddit and Anthropic API keys
```

### 4. Start with Docker

```bash
# From project root
docker-compose up -d
```

This will start:
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### 5. Access the Application

Open http://localhost:3000 and create an account!

## Manual Setup (Without Docker)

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

# Start PostgreSQL and Redis (install separately)

# Run migrations
alembic upgrade head

# Start backend
uvicorn app.main:app --reload

# Start Celery worker (in another terminal)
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

## Project Structure

```
reddit_pain_point_saas/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── models.py            # Database models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── auth.py              # Authentication
│   │   ├── database.py          # Database config
│   │   ├── tasks.py             # Celery tasks
│   │   ├── scraper_service.py   # Reddit scraping
│   │   └── ai_analyzer.py       # AI analysis (if separated)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── NewJobModal.jsx
│   │   │   └── JobCard.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── JobResults.jsx
│   │   │   └── Login.jsx
│   │   ├── lib/
│   │   │   └── api.js
│   │   ├── store/
│   │   │   └── authStore.js
│   │   └── App.jsx
│   ├── package.json
│   ├── Dockerfile
│   └── vite.config.js
├── docker-compose.yml
└── README.md
```

## How It Works

1. **User Input**: Enter subreddits to analyze (e.g., "saas, entrepreneur, startups")
2. **Scraping**: Background job scrapes Reddit for:
   - Posts mentioning payment/subscriptions
   - Pain points and complaints
   - Software product mentions
3. **AI Analysis**: Claude analyzes findings to:
   - Categorize pain points
   - Assess severity
   - Calculate market validation scores
   - Identify opportunities
4. **Results**: View organized insights with:
   - Products ranked by validation score
   - Pain points by severity
   - Direct links to Reddit threads

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user

### Jobs
- `POST /api/jobs` - Create new scrape job
- `GET /api/jobs` - List user's jobs
- `GET /api/jobs/{id}` - Get job details
- `GET /api/jobs/{id}/results` - Get job results
- `DELETE /api/jobs/{id}` - Delete job

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics

### WebSocket
- `WS /ws/jobs/{id}` - Real-time job progress updates

## Environment Variables

### Backend (.env)

```bash
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/reddit_insights

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# Reddit API
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USER_AGENT=RedditInsightsSaaS/1.0

# Anthropic AI (optional)
ANTHROPIC_API_KEY=your_anthropic_key

# App Settings
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:3000
```

## Customization

### Add More Subreddits

The app allows users to enter any subreddits. Recommended categories:
- **Business**: saas, entrepreneur, startups, smallbusiness
- **Tech**: webdev, programming, developers
- **Marketing**: marketing, digital_marketing, SEO
- **Productivity**: productivity, gtd, ADHD

### Adjust Filtering

In `backend/app/scraper_service.py`, customize:
- Pain point keywords
- Payment indicators
- Filtering thresholds

### Customize AI Prompts

In `backend/app/scraper_service.py` > `AIAnalyzerService`, modify the prompts to focus on specific insights.

## Deployment

### Production Checklist

1. **Security**:
   - Change `SECRET_KEY` to strong random string
   - Use environment variables, not hardcoded credentials
   - Enable HTTPS
   - Set up CORS properly

2. **Database**:
   - Use managed PostgreSQL (AWS RDS, DigitalOcean, etc.)
   - Set up backups

3. **Redis**:
   - Use managed Redis (AWS ElastiCache, Redis Cloud)

4. **Backend**:
   - Deploy to: Railway, Render, AWS, DigitalOcean
   - Use production WSGI server (already using Uvicorn)
   - Set up monitoring

5. **Frontend**:
   - Build: `npm run build`
   - Deploy to: Vercel, Netlify, Cloudflare Pages
   - Update API URL in environment

6. **Celery**:
   - Run as separate service
   - Consider using Flower for monitoring

### Docker Production

```bash
# Build and run in production mode
docker-compose -f docker-compose.prod.yml up -d
```

## Troubleshooting

### "No Reddit credentials" error
- Check `.env` file has correct Reddit API credentials
- Restart backend after adding credentials

### "Database connection failed"
- Ensure PostgreSQL is running
- Check `DATABASE_URL` is correct

### "Celery worker not processing"
- Check Redis is running
- Verify Celery worker is started
- Check logs: `docker-compose logs celery`

### "No results found"
- Try different subreddits
- Increase `max_posts` parameter
- Adjust time filter to longer period

## Roadmap

- [ ] Export results to CSV/PDF
- [ ] Email notifications when jobs complete
- [ ] Scheduled recurring analyses
- [ ] Team collaboration features
- [ ] Twitter/X integration
- [ ] Hacker News integration
- [ ] Saved filters and templates
- [ ] API access for integrations

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - feel free to use this project for commercial purposes.

## Support

For issues or questions:
- Open a GitHub issue
- Check the troubleshooting section
- Review API documentation at http://localhost:8000/docs

## Acknowledgments

- Reddit API (PRAW)
- Anthropic Claude AI
- FastAPI framework
- React ecosystem

---

Built with ❤️ for finding market opportunities
