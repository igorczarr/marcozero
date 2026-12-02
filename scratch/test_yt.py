from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_POPULAR
import re
import json
from duckduckgo_search import DDGS

def test_yt():
    downloader = YoutubeCommentDownloader()
    
    # 1. Search DDG for youtube links
    print("Buscando vídeos no DDG...")
    res = DDGS().text('site:youtube.com "curso de marketing digital"', region='br-tz', max_results=10)
    video_ids = []
    for item in res:
        match = re.search(r'v=([a-zA-Z0-9_-]{11})', item.get('href', ''))
        if match:
            video_ids.append(match.group(1))
            
    print('Video IDs encontrados:', video_ids)
    
    if video_ids:
        vid = video_ids[0]
        print(f"Extraindo comentários do vídeo {vid}...")
        comments = downloader.get_comments(vid, sort_by=SORT_BY_POPULAR)
        
        count = 0
        for comment in comments:
            print("-", comment['text'].replace('\n', ' '))
            count += 1
            if count >= 5:
                break
                
if __name__ == '__main__':
    test_yt()
