from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Integer, DateTime, JSON, Enum, ForeignKey, Text, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import enum


class Base(DeclarativeBase):
    pass


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String)
    full_name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    is_superuser: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    scrape_jobs: Mapped[List["ScrapeJob"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class ScrapeJob(Base):
    __tablename__ = "scrape_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    # Job configuration
    subreddits: Mapped[List[str]] = mapped_column(JSON)
    time_filter: Mapped[str] = mapped_column(String, default="month")
    max_posts: Mapped[int] = mapped_column(Integer, default=100)
    min_upvotes: Mapped[int] = mapped_column(Integer, default=5)
    min_comments: Mapped[int] = mapped_column(Integer, default=3)

    # Job status
    status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.PENDING)
    progress: Mapped[int] = mapped_column(Integer, default=0)  # 0-100
    current_step: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Results summary
    total_products_found: Mapped[int] = mapped_column(Integer, default=0)
    total_threads_analyzed: Mapped[int] = mapped_column(Integer, default=0)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="scrape_jobs")
    results: Mapped[List["ProductInsight"]] = relationship(back_populates="job", cascade="all, delete-orphan")


class ProductInsight(Base):
    __tablename__ = "product_insights"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("scrape_jobs.id"))

    # Product info
    product_name: Mapped[str] = mapped_column(String, index=True)
    mentions_count: Mapped[int] = mapped_column(Integer)
    total_upvotes: Mapped[int] = mapped_column(Integer)
    subreddits: Mapped[List[str]] = mapped_column(JSON)

    # AI Analysis
    market_validation_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    pain_points_summary: Mapped[Optional[List[dict]]] = mapped_column(JSON, nullable=True)
    opportunity_areas: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    key_insights: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    target_segments: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)

    # Raw data
    raw_pain_points: Mapped[List[str]] = mapped_column(JSON)
    threads: Mapped[List[dict]] = mapped_column(JSON)  # Top threads with highlights

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    job: Mapped["ScrapeJob"] = relationship(back_populates="results")
