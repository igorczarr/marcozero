import os
import sys
import time
import json
import logging
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from database.connection import SessionLocal, init_db
from database.models import Tenant, AudienceIntel, TrackedProfile

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("WorkerEngagementScraper")

class EngagementScraper:
    def __init__(self):
        self.youtube_api_key = os.environ.get('YOUTUBE_API_KEY')
        self.apify_token = os.environ.get('APIFY_TOKEN')
        
        if self.youtube_api_key:
            self.youtube = build('youtube', 'v3', developerKey=self.youtube_api_key)
        else:
            self.youtube = None
            logger.warning("YOUTUBE_API_KEY not found in environment variables.")

    def process_all_tenants(self):
        db = SessionLocal()
        try:
            tenants = db.query(Tenant).all()
            
            logger.info(f"Processing {len(tenants)} tenants")
            for tenant in tenants:
                logger.info(f"Processing tenant: {tenant.name} (Niche: {tenant.niche})")
                
                if self.youtube:
                    self.scrape_youtube(db, tenant)
                
                if self.apify_token:
                    self.scrape_apify_instagram(db, tenant)
                    
        except Exception as e:
            logger.error(f"Error processing tenants: {e}", exc_info=True)
        finally:
            db.close()

    def scrape_youtube(self, db, tenant):
        niche = tenant.niche or tenant.name
        if not niche:
            logger.info(f"No niche defined for tenant {tenant.id}, skipping YouTube scrape.")
            return

        logger.info(f"Scraping YouTube for tenant: {tenant.name}, query: {niche}")
        
        published_after = (datetime.utcnow() - timedelta(days=30)).isoformat() + 'Z'
        
        try:
            search_response = self.youtube.search().list(
                q=niche,
                part='id,snippet',
                maxResults=20,
                order='viewCount',
                type='video',
                publishedAfter=published_after
            ).execute()

            video_ids = []
            for search_result in search_response.get('items', []):
                video_ids.append(search_result['id']['videoId'])

            if not video_ids:
                logger.info("No YouTube videos found.")
                return

            video_response = self.youtube.videos().list(
                id=','.join(video_ids),
                part='snippet,statistics'
            ).execute()

            for video in video_response.get('items', []):
                video_id = video['id']
                snippet = video['snippet']
                statistics = video['statistics']

                title = snippet.get('title', '')
                channel_title = snippet.get('channelTitle', '')
                description = snippet.get('description', '')[:500] 
                
                view_count = int(statistics.get('viewCount', 0))
                like_count = int(statistics.get('likeCount', 0))
                comment_count = int(statistics.get('commentCount', 0))

                # Calculate relevance score (engagement ratio)
                engagement = like_count + comment_count
                relevance_score = (engagement / view_count) * 100 if view_count > 0 else 0.0
                relevance_score = min(relevance_score, 100.0)

                existing = db.query(AudienceIntel).filter_by(
                    tenant_id=tenant.id,
                    source='youtube_api',
                    intel_type='youtube_viral',
                ).filter(AudienceIntel.raw_data.op("->>")("video_id") == video_id).first()

                if not existing:
                    raw_data = {
                        'video_id': video_id,
                        'title': title,
                        'channel_title': channel_title,
                        'view_count': view_count,
                        'like_count': like_count,
                        'comment_count': comment_count,
                        'description_snippet': description
                    }
                    
                    intel = AudienceIntel(
                        tenant_id=tenant.id,
                        intel_type='youtube_viral',
                        content_summary=f"Title: {title}\nChannel: {channel_title}\nViews: {view_count}\nLikes: {like_count}",
                        source='youtube_api',
                        relevance_score=relevance_score,
                        raw_data=raw_data
                    )
                    db.add(intel)
                    logger.info(f"Added YouTube intel for video {video_id}")
            
            db.commit()
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            db.rollback()
        except Exception as e:
            logger.error(f"Error scraping YouTube: {e}")
            db.rollback()

    def scrape_apify_instagram(self, db, tenant):
        logger.info(f"Scraping Instagram via Apify for tenant: {tenant.name}")
        tracked_profiles = db.query(TrackedProfile).filter_by(tenant_id=tenant.id, platform='instagram').all()
        
        if not tracked_profiles:
            logger.info(f"No tracked Instagram profiles for tenant {tenant.id}")
            return
            
        usernames = [profile.profile_url_or_handle for profile in tracked_profiles]
        
        url = f"https://api.apify.com/v2/acts/apify~instagram-post-scraper/runs?token={self.apify_token}"
        payload = {
            "username": usernames,
            "resultsLimit": 10
        }
        
        try:
            logger.info(f"Starting Apify run for {usernames}")
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            run_data = response.json()
            run_id = run_data['data']['id']
            default_dataset_id = run_data['data']['defaultDatasetId']
            
            # Wait for completion (simple polling)
            status_url = f"https://api.apify.com/v2/actor-runs/{run_id}?token={self.apify_token}"
            while True:
                status_res = requests.get(status_url)
                status_data = status_res.json()
                status = status_data['data']['status']
                
                if status in ['SUCCEEDED', 'FAILED', 'ABORTED', 'TIMED-OUT']:
                    break
                    
                logger.info(f"Apify run {run_id} status: {status}, waiting 10s...")
                time.sleep(10)
                
            if status != 'SUCCEEDED':
                logger.error(f"Apify run {run_id} finished with status {status}")
                return
                
            dataset_url = f"https://api.apify.com/v2/datasets/{default_dataset_id}/items?token={self.apify_token}"
            items_res = requests.get(dataset_url)
            items = items_res.json()
            
            for item in items:
                shortcode = item.get('shortCode')
                owner_username = item.get('ownerUsername')
                caption = item.get('caption', '')
                likes = item.get('likesCount', 0)
                comments = item.get('commentsCount', 0)
                
                relevance_score = 50.0
                
                existing = db.query(AudienceIntel).filter_by(
                    tenant_id=tenant.id,
                    source='apify_scraping',
                    intel_type='competitor_viral'
                ).filter(AudienceIntel.raw_data.op("->>")("shortcode") == shortcode).first()
                
                if not existing:
                    raw_data = {
                        'shortcode': shortcode,
                        'owner_username': owner_username,
                        'caption': caption,
                        'likes': likes,
                        'comments': comments,
                        'url': item.get('url')
                    }
                    
                    intel = AudienceIntel(
                        tenant_id=tenant.id,
                        intel_type='competitor_viral',
                        content_summary=f"IG Post by {owner_username}\nLikes: {likes}\nComments: {comments}",
                        source='apify_scraping',
                        relevance_score=relevance_score,
                        raw_data=raw_data
                    )
                    db.add(intel)
                    logger.info(f"Added IG intel for post {shortcode}")
                    
            db.commit()
            
        except Exception as e:
            logger.error(f"Error running Apify scrape: {e}")
            db.rollback()


if __name__ == "__main__":
    load_dotenv()
    init_db()
    
    scraper = EngagementScraper()
    scraper.process_all_tenants()
