from celery import Celery
from celery.result import AsyncResult
import asyncio
import os
from app.scraper_service import RedditScraperService, AIAnalyzerService
from app.database import get_db_sync
from app.models import ScrapeJob, ProductInsight, JobStatus
from datetime import datetime

# Initialize Celery
celery_app = Celery(
    'tasks',
    broker=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('REDIS_URL', 'redis://localhost:6379/0')
)

celery_app.conf.update(
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    task_soft_time_limit=3300,
)


@celery_app.task(bind=True, name='app.tasks.scrape_reddit')
def scrape_reddit_task(self, job_id: int):
    """Celery task to scrape Reddit and analyze results."""

    db = next(get_db_sync())

    try:
        # Get job
        job = db.query(ScrapeJob).filter(ScrapeJob.id == job_id).first()
        if not job:
            return {"error": "Job not found"}

        # Update job status
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.utcnow()
        job.current_step = "Initializing scraper"
        job.progress = 5
        db.commit()

        # Progress callback
        def update_progress(message: str, progress: int = None):
            job.current_step = message
            if progress:
                job.progress = progress
            db.commit()
            # Also update Celery task state
            self.update_state(state='PROGRESS', meta={'current': message, 'progress': job.progress})

        # Run scraping
        update_progress("Starting Reddit scraper", 10)
        scraper = RedditScraperService()

        results = asyncio.run(scraper.scrape_multiple_subreddits(
            subreddits=job.subreddits,
            time_filter=job.time_filter,
            max_posts=job.max_posts,
            min_upvotes=job.min_upvotes,
            min_comments=job.min_comments,
            progress_callback=lambda msg: update_progress(msg, min(job.progress + 5, 60))
        ))

        if not results:
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.utcnow()
            job.progress = 100
            job.current_step = "No results found"
            db.commit()
            return {"message": "No results found"}

        update_progress(f"Found {len(results)} products. Starting AI analysis...", 65)

        # AI Analysis
        analyzer = AIAnalyzerService()
        products_analyzed = 0
        total_products = min(len(results), 20)  # Analyze top 20

        for software, data in list(results.items())[:20]:
            try:
                analysis = asyncio.run(analyzer.analyze_product(software, data))

                # Save to database
                insight = ProductInsight(
                    job_id=job.id,
                    product_name=software,
                    mentions_count=data['mentions'],
                    total_upvotes=data['total_upvotes'],
                    subreddits=data['subreddits'],
                    market_validation_score=analysis.get('market_validation_score'),
                    pain_points_summary=analysis.get('top_pain_points'),
                    opportunity_areas=analysis.get('opportunity_areas'),
                    key_insights=analysis.get('key_insights'),
                    target_segments=analysis.get('target_segments'),
                    raw_pain_points=data['pain_points'][:50],
                    threads=data['threads'][:10]
                )
                db.add(insight)

                products_analyzed += 1
                progress = 65 + int((products_analyzed / total_products) * 30)
                update_progress(f"Analyzed {software} ({products_analyzed}/{total_products})", progress)

            except Exception as e:
                print(f"Error analyzing {software}: {e}")
                continue

        # Update job
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.utcnow()
        job.progress = 100
        job.current_step = "Analysis complete"
        job.total_products_found = len(results)
        job.total_threads_analyzed = sum(len(d['threads']) for d in results.values())
        db.commit()

        return {
            "job_id": job_id,
            "products_found": len(results),
            "products_analyzed": products_analyzed
        }

    except Exception as e:
        # Handle errors
        job = db.query(ScrapeJob).filter(ScrapeJob.id == job_id).first()
        if job:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            db.commit()

        raise

    finally:
        db.close()


def get_task_status(task_id: str):
    """Get status of a Celery task."""
    result = AsyncResult(task_id, app=celery_app)
    return {
        'task_id': task_id,
        'status': result.state,
        'result': result.result if result.ready() else None,
        'info': result.info
    }
