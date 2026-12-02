import os
import sys
from dotenv import load_dotenv
from googleapiclient.discovery import build

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)
load_dotenv(os.path.join(BASE_DIR, '.env'))

api_key = os.getenv("YOUTUBE_API_KEY")
print(f"API KEY: {api_key[:5]}...{api_key[-5:]}" if api_key else "No key found")

try:
    youtube = build('youtube', 'v3', developerKey=api_key)
    
    # search videos
    request = youtube.search().list(
        part="snippet",
        q="contratar social media",
        type="video",
        maxResults=5
    )
    response = request.execute()
    
    print("Videos Encontrados:")
    for item in response.get("items", []):
        video_id = item["id"]["videoId"]
        title = item["snippet"]["title"]
        print(f"- {title} (ID: {video_id})")
        
        # get comments
        try:
            comment_req = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=10,
                textFormat="plainText"
            )
            comment_res = comment_req.execute()
            count = len(comment_res.get('items', []))
            print(f"  -> {count} comentários encontrados")
        except Exception as e:
            print(f"  -> Erro ao buscar comentários: {e}")
            
except Exception as e:
    print(f"API Error: {e}")
