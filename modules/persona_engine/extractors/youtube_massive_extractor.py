import os
import sys
import time
from collections import Counter
from typing import List, Dict, Any

sys.stdout.reconfigure(encoding='utf-8')

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

class YoutubeMassiveExtractorV3:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('YOUTUBE_API_KEY')
        if not self.api_key:
            print("[YouTube V3] ❌ Erro: YOUTUBE_API_KEY não encontrada.")
            self.youtube = None
        else:
            try:
                self.youtube = build('youtube', 'v3', developerKey=self.api_key)
            except Exception as e:
                print(f"[YouTube V3] ❌ Erro ao inicializar cliente do YouTube: {e}")
                self.youtube = None

    def _search_videos(self, keyword: str, order: str, max_results: int, language: str, market: str) -> List[str]:
        if not self.youtube: return []
        print(f"[YouTube V3] 🔍 Buscando top {max_results} ({order}) para '{keyword}'...")
        video_ids = []
        try:
            request = self.youtube.search().list(
                part="id",
                q=keyword,
                type="video",
                order=order,
                maxResults=min(max_results, 50),
                relevanceLanguage=language,
                regionCode=market
            )
            response = request.execute()
            time.sleep(0.5)
            
            for item in response.get("items", []):
                if item["id"]["kind"] == "youtube#video":
                    video_ids.append(item["id"]["videoId"])
        except HttpError as e:
            print(f"[YouTube V3] ❌ Erro na busca ({order}): {e}")
        except Exception as e:
            print(f"[YouTube V3] ❌ Erro inesperado na busca ({order}): {e}")
            
        return video_ids

    def _get_videos_details(self, video_ids: List[str]) -> Dict[str, Any]:
        if not self.youtube or not video_ids: return {}
        
        print(f"[YouTube V3] 🔍 Obtendo detalhes de {len(video_ids)} vídeos em lote...")
        details = {}
        
        for i in range(0, len(video_ids), 50):
            batch_ids = video_ids[i:i+50]
            try:
                request = self.youtube.videos().list(
                    part="snippet,statistics",
                    id=",".join(batch_ids)
                )
                response = request.execute()
                time.sleep(0.5)
                
                for item in response.get("items", []):
                    vid = item["id"]
                    snippet = item.get("snippet", {})
                    stats = item.get("statistics", {})
                    
                    details[vid] = {
                        "video_id": vid,
                        "title": snippet.get("title", ""),
                        "tags": snippet.get("tags", []),
                        "description": snippet.get("description", ""),
                        "channel_title": snippet.get("channelTitle", ""),
                        "published_at": snippet.get("publishedAt", ""),
                        "view_count": int(stats.get("viewCount", 0) or 0),
                        "like_count": int(stats.get("likeCount", 0) or 0),
                        "comment_count": int(stats.get("commentCount", 0) or 0)
                    }
            except HttpError as e:
                print(f"[YouTube V3] ❌ Erro ao obter detalhes dos vídeos: {e}")
            except Exception as e:
                print(f"[YouTube V3] ❌ Erro inesperado ao obter detalhes: {e}")
                
        return details

    def _get_comments(self, video_id: str, max_comments: int) -> List[Dict[str, Any]]:
        if not self.youtube: return []
        
        comments = []
        try:
            request = self.youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=min(max_comments, 100),
                order="relevance",
                textFormat="plainText"
            )
            response = request.execute()
            time.sleep(0.5)
            
            for item in response.get("items", []):
                snippet = item["snippet"]["topLevelComment"]["snippet"]
                comments.append({
                    "text": snippet.get("textDisplay", ""),
                    "like_count": int(snippet.get("likeCount", 0) or 0),
                    "author": snippet.get("authorDisplayName", ""),
                    "published_at": snippet.get("publishedAt", ""),
                    "reply_count": int(item["snippet"].get("totalReplyCount", 0) or 0)
                })
        except HttpError as e:
            error_content = str(e).lower()
            if e.resp.status in (403, 400) and ("disabled" in error_content or "forbidden" in error_content or "commentsdisabled" in error_content):
                print(f"[YouTube V3] ⚠️ Comentários desativados para o vídeo {video_id}.")
            else:
                print(f"[YouTube V3] ❌ Erro ao buscar comentários do vídeo {video_id}: {e}")
        except Exception as e:
            print(f"[YouTube V3] ❌ Erro inesperado ao buscar comentários: {e}")
            
        return comments

    def extract(self, keyword: str, language: str = 'pt', market: str = 'BR', max_videos_per_order: int = 30, max_comments_per_video: int = 50) -> dict:
        if not self.youtube:
            return {"error": "YouTube API client not initialized"}
            
        print(f"[YouTube V3] 🚀 Iniciando extração para a palavra-chave: '{keyword}'")
        
        view_ids = self._search_videos(keyword, "viewCount", max_videos_per_order, language, market)
        relevance_ids = self._search_videos(keyword, "relevance", max_videos_per_order, language, market)
        
        all_ids = list(set(view_ids + relevance_ids))
        
        videos_details = self._get_videos_details(all_ids)
        
        all_tags = []
        all_headlines = []
        all_comments_flat = []
        
        def process_video_list(vid_list: List[str], label: str) -> List[Dict[str, Any]]:
            processed_list = []
            for count, vid in enumerate(vid_list, 1):
                if vid not in videos_details: continue
                
                print(f"[YouTube V3] 🔄 ({label}) Processando comentários para vídeo {count}/{len(vid_list)}: {vid}")
                video_data = videos_details[vid].copy()
                
                comments = self._get_comments(vid, max_comments_per_video)
                video_data["comments"] = comments
                
                processed_list.append(video_data)
                
                # Update aggregations
                if video_data.get("tags"):
                    all_tags.extend(video_data["tags"])
                all_headlines.append({"title": video_data["title"], "view_count": video_data["view_count"]})
                
                for c in comments:
                    flat_comment = c.copy()
                    flat_comment["video_id"] = vid
                    flat_comment["source_video_title"] = video_data["title"]
                    flat_comment["source_video_tags"] = video_data.get("tags", [])
                    flat_comment["source_video_views"] = video_data["view_count"]
                    all_comments_flat.append(flat_comment)
                    
            return processed_list

        print(f"[YouTube V3] 🔍 Processando lista de mais vistos...")
        most_viewed_processed = process_video_list(view_ids, "Vistos")
        
        print(f"[YouTube V3] 🔍 Processando lista de mais relevantes...")
        most_relevant_processed = process_video_list(relevance_ids, "Relevantes")
        
        # Calculate top tags
        tag_counts = Counter(all_tags)
        top_tags = [{"tag": tag, "frequency": freq} for tag, freq in tag_counts.most_common(50)]
        
        # Calculate top headlines
        unique_headlines = {h["title"]: h["view_count"] for h in all_headlines}
        sorted_headlines = sorted(unique_headlines.items(), key=lambda x: x[1], reverse=True)
        top_headlines = [title for title, _ in sorted_headlines]
        
        result = {
            "keyword": keyword,
            "language": language,
            "market": market,
            "most_viewed": most_viewed_processed,
            "most_relevant": most_relevant_processed,
            "top_tags": top_tags,
            "top_headlines": top_headlines,
            "all_comments": all_comments_flat,
            "comments": all_comments_flat,
        }
        
        print(f"[YouTube V3] ✅ Extração concluída para '{keyword}'! ({len(most_viewed_processed)} vistos, {len(most_relevant_processed)} relevantes)")
        return result

    def extract_multi(self, keywords: List[str], language: str = 'pt', market: str = 'BR') -> dict:
        print(f"[YouTube V3] 🚀 Iniciando extração múltipla para {len(keywords)} palavras-chave.")
        
        combined_result = {
            "keywords": keywords,
            "language": language,
            "market": market,
            "most_viewed": [],
            "most_relevant": [],
            "top_tags": [],
            "top_headlines": [],
            "all_comments": []
        }
        
        all_tags = []
        all_headlines_dict = {}
        
        for kw in keywords:
            res = self.extract(kw, language, market)
            if "error" in res: continue
            
            combined_result["most_viewed"].extend(res["most_viewed"])
            combined_result["most_relevant"].extend(res["most_relevant"])
            combined_result["all_comments"].extend(res["all_comments"])
            
            for tag_obj in res["top_tags"]:
                all_tags.extend([tag_obj["tag"]] * tag_obj["frequency"])
                
        # Recompute top tags globally
        tag_counts = Counter(all_tags)
        combined_result["top_tags"] = [{"tag": tag, "frequency": freq} for tag, freq in tag_counts.most_common(50)]
        
        # Recompute top headlines globally
        for video in combined_result["most_viewed"] + combined_result["most_relevant"]:
            all_headlines_dict[video["title"]] = video["view_count"]
            
        sorted_headlines = sorted(all_headlines_dict.items(), key=lambda x: x[1], reverse=True)
        combined_result["top_headlines"] = [title for title, _ in sorted_headlines]
        
        print(f"[YouTube V3] ✅ Extração múltipla concluída!")
        return combined_result
