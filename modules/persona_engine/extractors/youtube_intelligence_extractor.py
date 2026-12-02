import os
from googleapiclient.discovery import build
from datetime import datetime

class YoutubeIntelligenceExtractor:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("YOUTUBE_API_KEY")
        if not self.api_key:
            raise ValueError("YOUTUBE_API_KEY é necessária para YoutubeIntelligenceExtractor.")
        self.youtube = build("youtube", "v3", developerKey=self.api_key)

    def extract(self, search_query: str, max_videos: int = 15):
        print(f"\n[YouTube Intelligence] Analisando inteligência de mercado para: '{search_query}'")
        extracted_data = {
            "top_headlines": [],
            "top_tags": {},
            "engagement_stats": []
        }
        
        try:
            # 1. Buscar os vídeos mais relevantes
            search_response = self.youtube.search().list(
                q=search_query,
                part="id,snippet",
                maxResults=max_videos,
                type="video",
                order="relevance"
            ).execute()

            video_ids = [item["id"]["videoId"] for item in search_response.get("items", [])]
            if not video_ids:
                return extracted_data

            # 2. Pegar detalhes dos vídeos para tags e estatísticas
            videos_response = self.youtube.videos().list(
                part="snippet,statistics",
                id=",".join(video_ids)
            ).execute()

            for item in videos_response.get("items", []):
                snippet = item.get("snippet", {})
                stats = item.get("statistics", {})
                title = snippet.get("title", "")
                tags = snippet.get("tags", [])
                
                views = int(stats.get("viewCount", 0))
                likes = int(stats.get("likeCount", 0))
                comments = int(stats.get("commentCount", 0))
                
                # Headlines
                extracted_data["top_headlines"].append(title)
                
                # Engagement
                extracted_data["engagement_stats"].append({
                    "title": title,
                    "views": views,
                    "likes": likes,
                    "comments": comments
                })
                
                # Tags
                for tag in tags:
                    tag_lower = tag.lower()
                    if tag_lower in extracted_data["top_tags"]:
                        extracted_data["top_tags"][tag_lower] += 1
                    else:
                        extracted_data["top_tags"][tag_lower] = 1

            # Ordenar tags por frequência
            sorted_tags = sorted(extracted_data["top_tags"].items(), key=lambda x: x[1], reverse=True)
            extracted_data["top_tags"] = [tag for tag, count in sorted_tags[:30]] # Top 30 tags
            
            print(f"[YouTube Intelligence] Concluído! Extraídos {len(extracted_data['top_headlines'])} vídeos.")
            return extracted_data

        except Exception as e:
            print(f"[Erro - YouTube Intelligence] {e}")
            return extracted_data
