from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from app.models import JobStatus


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# Scrape Job Schemas
class ScrapeJobCreate(BaseModel):
    subreddits: List[str] = Field(min_length=1, max_length=10)
    time_filter: str = Field(default="month", pattern="^(hour|day|week|month|year|all)$")
    max_posts: int = Field(default=100, ge=10, le=500)
    min_upvotes: int = Field(default=5, ge=0)
    min_comments: int = Field(default=3, ge=0)

    @field_validator('subreddits')
    @classmethod
    def validate_subreddits(cls, v):
        # Clean and validate subreddit names
        cleaned = []
        for sub in v:
            # Remove r/ prefix if present
            sub = sub.strip().replace('r/', '')
            if not sub:
                continue
            # Basic validation
            if not sub.replace('_', '').isalnum():
                raise ValueError(f'Invalid subreddit name: {sub}')
            cleaned.append(sub)

        if not cleaned:
            raise ValueError('At least one valid subreddit required')

        return cleaned


class ScrapeJobResponse(BaseModel):
    id: int
    subreddits: List[str]
    time_filter: str
    max_posts: int
    status: JobStatus
    progress: int
    current_step: Optional[str]
    error_message: Optional[str]
    total_products_found: int
    total_threads_analyzed: int
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class JobProgress(BaseModel):
    job_id: int
    status: JobStatus
    progress: int
    current_step: Optional[str]
    message: str


# Product Insight Schemas
class PainPoint(BaseModel):
    category: str
    description: str
    severity: str
    frequency: Optional[str] = None


class ThreadHighlight(BaseModel):
    title: str
    url: str
    score: int
    num_comments: int
    subreddit: str
    excerpt: Optional[str] = None
    relevance_score: Optional[float] = None


class ProductInsightResponse(BaseModel):
    id: int
    product_name: str
    mentions_count: int
    total_upvotes: int
    subreddits: List[str]
    market_validation_score: Optional[float]
    pain_points_summary: Optional[List[PainPoint]]
    opportunity_areas: Optional[List[str]]
    key_insights: Optional[List[str]]
    target_segments: Optional[List[str]]
    threads: List[ThreadHighlight]
    created_at: datetime

    class Config:
        from_attributes = True


class JobResultsResponse(BaseModel):
    job: ScrapeJobResponse
    insights: List[ProductInsightResponse]
    summary: dict


# Dashboard Stats
class DashboardStats(BaseModel):
    total_jobs: int
    completed_jobs: int
    total_products_found: int
    total_threads_analyzed: int
    recent_jobs: List[ScrapeJobResponse]
