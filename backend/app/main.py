from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from datetime import timedelta
from typing import List
import os
import asyncio

from app.database import get_db, engine
from app.models import Base, User, ScrapeJob, ProductInsight, JobStatus
from app.schemas import (
    UserCreate, UserResponse, Token, UserLogin,
    ScrapeJobCreate, ScrapeJobResponse, JobResultsResponse,
    ProductInsightResponse, DashboardStats
)
from app.auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
)
from app.tasks import scrape_reddit_task
import json

# Create app
app = FastAPI(
    title="Reddit Insights SaaS",
    description="Find software pain points from Reddit",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, job_id: int):
        await websocket.accept()
        if job_id not in self.active_connections:
            self.active_connections[job_id] = []
        self.active_connections[job_id].append(websocket)

    def disconnect(self, websocket: WebSocket, job_id: int):
        if job_id in self.active_connections:
            self.active_connections[job_id].remove(websocket)

    async def broadcast_job_update(self, job_id: int, message: dict):
        if job_id in self.active_connections:
            for connection in self.active_connections[job_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass


manager = ConnectionManager()


# Startup event
@app.on_event("startup")
async def startup():
    """Create database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# Health check
@app.get("/")
async def root():
    return {"status": "healthy", "service": "Reddit Insights SaaS"}


# Auth endpoints
@app.post("/api/auth/register", response_model=UserResponse)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user."""
    # Check if user exists
    result = await db.execute(select(User).where(User.email == user.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create user
    db_user = User(
        email=user.email,
        hashed_password=get_password_hash(user.password),
        full_name=user.full_name
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    return db_user


@app.post("/api/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """Login and get access token."""
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user info."""
    return current_user


# Dashboard endpoints
@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get dashboard statistics."""
    # Total jobs
    total_jobs_result = await db.execute(
        select(func.count(ScrapeJob.id)).where(ScrapeJob.user_id == current_user.id)
    )
    total_jobs = total_jobs_result.scalar()

    # Completed jobs
    completed_jobs_result = await db.execute(
        select(func.count(ScrapeJob.id)).where(
            ScrapeJob.user_id == current_user.id,
            ScrapeJob.status == JobStatus.COMPLETED
        )
    )
    completed_jobs = completed_jobs_result.scalar()

    # Total products found
    products_result = await db.execute(
        select(func.sum(ScrapeJob.total_products_found)).where(ScrapeJob.user_id == current_user.id)
    )
    total_products = products_result.scalar() or 0

    # Total threads analyzed
    threads_result = await db.execute(
        select(func.sum(ScrapeJob.total_threads_analyzed)).where(ScrapeJob.user_id == current_user.id)
    )
    total_threads = threads_result.scalar() or 0

    # Recent jobs
    recent_result = await db.execute(
        select(ScrapeJob)
        .where(ScrapeJob.user_id == current_user.id)
        .order_by(desc(ScrapeJob.created_at))
        .limit(5)
    )
    recent_jobs = recent_result.scalars().all()

    return DashboardStats(
        total_jobs=total_jobs,
        completed_jobs=completed_jobs,
        total_products_found=total_products,
        total_threads_analyzed=total_threads,
        recent_jobs=recent_jobs
    )


# Scrape job endpoints
@app.post("/api/jobs", response_model=ScrapeJobResponse, status_code=status.HTTP_201_CREATED)
async def create_scrape_job(
    job: ScrapeJobCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new scrape job."""
    db_job = ScrapeJob(
        user_id=current_user.id,
        subreddits=job.subreddits,
        time_filter=job.time_filter,
        max_posts=job.max_posts,
        min_upvotes=job.min_upvotes,
        min_comments=job.min_comments,
        status=JobStatus.PENDING
    )

    db.add(db_job)
    await db.commit()
    await db.refresh(db_job)

    # Start background task
    scrape_reddit_task.delay(db_job.id)

    return db_job


@app.get("/api/jobs", response_model=List[ScrapeJobResponse])
async def list_jobs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """List all jobs for current user."""
    result = await db.execute(
        select(ScrapeJob)
        .where(ScrapeJob.user_id == current_user.id)
        .order_by(desc(ScrapeJob.created_at))
        .offset(skip)
        .limit(limit)
    )
    jobs = result.scalars().all()
    return jobs


@app.get("/api/jobs/{job_id}", response_model=ScrapeJobResponse)
async def get_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific job."""
    result = await db.execute(
        select(ScrapeJob).where(
            ScrapeJob.id == job_id,
            ScrapeJob.user_id == current_user.id
        )
    )
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return job


@app.get("/api/jobs/{job_id}/results", response_model=JobResultsResponse)
async def get_job_results(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get job results with insights."""
    # Get job
    job_result = await db.execute(
        select(ScrapeJob).where(
            ScrapeJob.id == job_id,
            ScrapeJob.user_id == current_user.id
        )
    )
    job = job_result.scalar_one_or_none()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job not completed yet")

    # Get insights
    insights_result = await db.execute(
        select(ProductInsight)
        .where(ProductInsight.job_id == job_id)
        .order_by(desc(ProductInsight.market_validation_score))
    )
    insights = insights_result.scalars().all()

    # Generate summary
    summary = {
        "total_products": len(insights),
        "high_opportunity_products": sum(1 for i in insights if i.market_validation_score and i.market_validation_score >= 7),
        "total_pain_points": sum(len(i.raw_pain_points) for i in insights),
        "subreddits_analyzed": job.subreddits,
        "time_range": job.time_filter
    }

    return JobResultsResponse(
        job=job,
        insights=insights,
        summary=summary
    )


@app.delete("/api/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a job."""
    result = await db.execute(
        select(ScrapeJob).where(
            ScrapeJob.id == job_id,
            ScrapeJob.user_id == current_user.id
        )
    )
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    await db.delete(job)
    await db.commit()


# WebSocket for real-time updates
@app.websocket("/ws/jobs/{job_id}")
async def websocket_job_updates(
    websocket: WebSocket,
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    """WebSocket endpoint for real-time job updates."""
    await manager.connect(websocket, job_id)

    try:
        while True:
            # Fetch current job status
            result = await db.execute(
                select(ScrapeJob).where(ScrapeJob.id == job_id)
            )
            job = result.scalar_one_or_none()

            if job:
                await websocket.send_json({
                    "job_id": job.id,
                    "status": job.status.value,
                    "progress": job.progress,
                    "current_step": job.current_step
                })

            # Wait a bit before next update
            await asyncio.sleep(2)

            # Stop if job is done
            if job and job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
                break

    except WebSocketDisconnect:
        manager.disconnect(websocket, job_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket, job_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
