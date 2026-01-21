import asyncio
import praw
from typing import List, Dict, Set
import re
from collections import defaultdict
from anthropic import Anthropic
import os


class RedditScraperService:
    """Async Reddit scraper service for SaaS."""

    def __init__(self):
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "RedditInsightsSaaS/1.0")
        )

        self.pain_keywords = [
            "hate", "frustrated", "annoying", "pain point", "wish",
            "looking for", "alternative to", "better than", "problems with",
            "issues with", "broken", "buggy", "slow", "expensive",
            "overpriced", "costs too much"
        ]

        self.payment_keywords = [
            "paying for", "subscription", "monthly fee", "costs",
            "expensive", "$", "price", "paid"
        ]

    def extract_software_names(self, text: str) -> Set[str]:
        """Extract potential software product names."""
        patterns = [
            r'\b([A-Z][a-z]+(?:[A-Z][a-z]+)*)\b',
            r'\b([A-Z]{2,})\b',
            r'\b([\w]+\.(?:io|com|app|ai))\b',
        ]

        software_names = set()
        for pattern in patterns:
            matches = re.findall(pattern, text)
            software_names.update(matches)

        common_words = {'The', 'This', 'That', 'There', 'They', 'API', 'UI', 'UX', 'CEO', 'CTO', 'Reddit', 'Google'}
        return software_names - common_words

    def contains_payment_indicator(self, text: str) -> bool:
        """Check if text indicates payment."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.payment_keywords)

    def contains_pain_point(self, text: str) -> bool:
        """Check if text contains pain points."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.pain_keywords)

    def extract_pain_points(self, text: str, software_name: str) -> List[str]:
        """Extract specific pain points."""
        pain_points = []
        sentences = re.split(r'[.!?]\s+', text)

        for sentence in sentences:
            if software_name.lower() in sentence.lower() and self.contains_pain_point(sentence):
                pain_points.append(sentence.strip())

        return pain_points

    async def scrape_subreddit(
        self,
        subreddit_name: str,
        time_filter: str,
        max_posts: int,
        min_upvotes: int,
        min_comments: int,
        progress_callback=None
    ) -> Dict:
        """Scrape a subreddit (runs in thread pool)."""

        def _scrape():
            results = defaultdict(lambda: {
                'mentions': 0,
                'pain_points': [],
                'threads': [],
                'total_upvotes': 0,
                'subreddits': set()
            })

            try:
                subreddit = self.reddit.subreddit(subreddit_name)

                search_queries = [
                    "paying for software",
                    "software worth it",
                    "alternative to",
                    "frustrated with"
                ]

                posts_processed = 0

                # Search with queries
                for query in search_queries:
                    try:
                        for submission in subreddit.search(query, time_filter=time_filter, limit=max_posts // len(search_queries)):
                            self._process_submission(submission, subreddit_name, min_upvotes, min_comments, results)
                            posts_processed += 1

                            if progress_callback and posts_processed % 5 == 0:
                                progress_callback(f"r/{subreddit_name}: {posts_processed} posts")

                    except Exception as e:
                        print(f"Search error in r/{subreddit_name}: {e}")

                # Also check top posts
                try:
                    for submission in subreddit.top(time_filter=time_filter, limit=max_posts // 2):
                        self._process_submission(submission, subreddit_name, min_upvotes, min_comments, results)
                        posts_processed += 1

                except Exception as e:
                    print(f"Top posts error in r/{subreddit_name}: {e}")

            except Exception as e:
                print(f"Error scraping r/{subreddit_name}: {e}")
                return {}

            # Convert sets to lists
            processed = {}
            for software, data in results.items():
                processed[software] = {
                    'mentions': data['mentions'],
                    'pain_points': data['pain_points'],
                    'threads': data['threads'],
                    'total_upvotes': data['total_upvotes'],
                    'subreddits': list(data['subreddits'])
                }

            return processed

        # Run in thread pool since PRAW is synchronous
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _scrape)

    def _process_submission(self, submission, subreddit_name, min_upvotes, min_comments, results):
        """Process a single submission."""
        if submission.score < min_upvotes or submission.num_comments < min_comments:
            return

        full_text = f"{submission.title} {submission.selftext}"

        if not self.contains_payment_indicator(full_text):
            return

        if not self.contains_pain_point(full_text):
            return

        software_names = self.extract_software_names(full_text)

        # Get comments
        try:
            submission.comments.replace_more(limit=3)
            comments_text = " ".join([
                comment.body for comment in submission.comments.list()[:15]
                if hasattr(comment, 'body')
            ])
            software_names.update(self.extract_software_names(comments_text))
            full_text += " " + comments_text
        except:
            pass

        # Record findings
        for software in software_names:
            pain_points = self.extract_pain_points(full_text, software)

            if pain_points:
                results[software]['mentions'] += 1
                results[software]['pain_points'].extend(pain_points)
                results[software]['threads'].append({
                    'title': submission.title,
                    'url': f"https://reddit.com{submission.permalink}",
                    'score': submission.score,
                    'num_comments': submission.num_comments,
                    'subreddit': subreddit_name
                })
                results[software]['total_upvotes'] += submission.score
                results[software]['subreddits'].add(subreddit_name)

    async def scrape_multiple_subreddits(
        self,
        subreddits: List[str],
        time_filter: str,
        max_posts: int,
        min_upvotes: int,
        min_comments: int,
        progress_callback=None
    ) -> Dict:
        """Scrape multiple subreddits concurrently."""

        results = {}

        for i, subreddit in enumerate(subreddits):
            if progress_callback:
                progress_callback(f"Scraping r/{subreddit} ({i+1}/{len(subreddits)})")

            subreddit_results = await self.scrape_subreddit(
                subreddit, time_filter, max_posts, min_upvotes, min_comments, progress_callback
            )

            # Merge results
            for software, data in subreddit_results.items():
                if software not in results:
                    results[software] = {
                        'mentions': 0,
                        'pain_points': [],
                        'threads': [],
                        'total_upvotes': 0,
                        'subreddits': []
                    }

                results[software]['mentions'] += data['mentions']
                results[software]['pain_points'].extend(data['pain_points'])
                results[software]['threads'].extend(data['threads'])
                results[software]['total_upvotes'] += data['total_upvotes']
                results[software]['subreddits'].extend(data['subreddits'])

        # Deduplicate subreddits
        for software in results:
            results[software]['subreddits'] = list(set(results[software]['subreddits']))

        # Sort by mentions
        results = dict(sorted(results.items(), key=lambda x: x[1]['mentions'], reverse=True))

        return results


class AIAnalyzerService:
    """AI analysis service using Claude."""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client = Anthropic(api_key=api_key) if api_key else None
        self.model = "claude-3-5-sonnet-20241022"

    async def analyze_product(self, software: str, data: Dict) -> Dict:
        """Analyze pain points for a product."""
        if not self.client:
            return self._basic_analysis(software, data)

        pain_points_text = "\n".join([f"- {point}" for point in data['pain_points'][:30]])
        threads_context = "\n".join([
            f"Thread: {thread['title']} (Score: {thread['score']})"
            for thread in data['threads'][:8]
        ])

        prompt = f"""Analyze Reddit discussions about {software}:

PAIN POINTS:
{pain_points_text}

THREADS:
{threads_context}

STATS: {data['mentions']} mentions, {data['total_upvotes']} upvotes, subreddits: {', '.join(data['subreddits'])}

Provide JSON:
{{
  "top_pain_points": [
    {{"category": "...", "description": "...", "severity": "High|Medium|Low", "frequency": "..."}}
  ],
  "opportunity_areas": ["..."],
  "market_validation_score": 0-10,
  "key_insights": ["..."],
  "target_segments": ["..."]
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                messages=[{"role": "user", "content": prompt}]
            )

            response_text = message.content[0].text
            import json
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                return json.loads(response_text[json_start:json_end])

            return self._basic_analysis(software, data)

        except Exception as e:
            print(f"AI analysis error for {software}: {e}")
            return self._basic_analysis(software, data)

    def _basic_analysis(self, software: str, data: Dict) -> Dict:
        """Fallback basic analysis."""
        return {
            "top_pain_points": [
                {
                    "category": "General Issues",
                    "description": f"Users reported {data['mentions']} pain points",
                    "severity": "Medium" if data['mentions'] > 5 else "Low",
                    "frequency": f"{data['mentions']} mentions"
                }
            ],
            "opportunity_areas": [f"Build alternative to {software}"],
            "market_validation_score": min(10, data['mentions']),
            "key_insights": [
                f"{data['mentions']} mentions across {len(data['subreddits'])} subreddits",
                f"Total engagement: {data['total_upvotes']} upvotes"
            ],
            "target_segments": data['subreddits']
        }
