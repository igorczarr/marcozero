# modules/persona_engine/extractors/youtube_extractor.py
import os
import sys
import time
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
import requests

from .base import BaseExtractor

logger = logging.getLogger("persona_engine.youtube")

class YouTubeExtractor(BaseExtractor):
    """
    Extrator de alta performance para o YouTube.
    Capaz de extrair 10.000+ comentários profundos por estudo.
    Método Primário: YouTube Data API v3 (oficial, rápido, com replies).
    Método Secundário: Scraping via YouTube InnerTube API pública.
    """
    platform = "youtube"

    def __init__(self, api_key: Optional[str] = None, timeout: int = 15, max_retries: int = 3):
        super().__init__(timeout=timeout, max_retries=max_retries)
        self.api_key = api_key or os.getenv("YOUTUBE_API_KEY")

    def _get_youtube_service(self):
        """Inicializa o cliente oficial da API do YouTube se a chave estiver presente."""
        if not self.api_key:
            return None
        try:
            from googleapiclient.discovery import build
            return build("youtube", "v3", developerKey=self.api_key, cache_discovery=False)
        except Exception as e:
            logger.warning(f"[YouTube] Falha ao inicializar Google Client: {e}")
            return None

    def _search_videos_api(self, youtube, query: str, max_videos: int = 50) -> List[Dict[str, str]]:
        """Busca vídeos virais e relevantes no nicho via API oficial."""
        videos = []
        try:
            # 1. Busca por relevância
            request = youtube.search().list(
                q=query,
                part="id,snippet",
                type="video",
                maxResults=min(max_videos, 50),
                relevanceLanguage="pt",
            )
            response = request.execute()
            for item in response.get("items", []):
                vid_id = item.get("id", {}).get("videoId")
                if vid_id:
                    videos.append({
                        "video_id": vid_id,
                        "title": item.get("snippet", {}).get("title", ""),
                        "channel": item.get("snippet", {}).get("channelTitle", ""),
                    })

            # 2. Busca por contagem de views se precisar de mais
            if len(videos) < max_videos:
                req_views = youtube.search().list(
                    q=query,
                    part="id,snippet",
                    type="video",
                    order="viewCount",
                    maxResults=min(max_videos - len(videos), 50),
                    relevanceLanguage="pt",
                )
                res_views = req_views.execute()
                seen_ids = {v["video_id"] for v in videos}
                for item in res_views.get("items", []):
                    vid_id = item.get("id", {}).get("videoId")
                    if vid_id and vid_id not in seen_ids:
                        videos.append({
                            "video_id": vid_id,
                            "title": item.get("snippet", {}).get("title", ""),
                            "channel": item.get("snippet", {}).get("channelTitle", ""),
                        })
        except Exception as e:
            logger.error(f"[YouTube API] Erro na busca de vídeos para query '{query}': {e}")
        return videos

    def _fetch_comments_from_video_api(
        self,
        youtube,
        video_id: str,
        video_title: str,
        keyword: str,
        max_comments: int = 500
    ) -> List[Dict[str, Any]]:
        """Extrai threads de comentários e replies de um vídeo específico via API v3."""
        collected = []
        next_page_token = None
        video_url = f"https://www.youtube.com/watch?v={video_id}"

        while len(collected) < max_comments:
            try:
                kwargs = {
                    "part": "snippet,replies",
                    "videoId": video_id,
                    "maxResults": min(100, max_comments - len(collected)),
                    "textFormat": "plainText",
                }
                if next_page_token:
                    kwargs["pageToken"] = next_page_token

                response = youtube.commentThreads().list(**kwargs).execute()
                items = response.get("items", [])
                if not items:
                    break

                for item in items:
                    top_snip = item.get("snippet", {}).get("topLevelComment", {}).get("snippet", {})
                    top_text = top_snip.get("textDisplay") or top_snip.get("textOriginal", "")
                    
                    if self.is_valid_comment(top_text):
                        pub_date = None
                        if top_snip.get("publishedAt"):
                            try:
                                pub_date = datetime.fromisoformat(top_snip["publishedAt"].replace("Z", "+00:00"))
                            except Exception:
                                pass

                        collected.append(self.normalize_comment(
                            external_id=item.get("id", ""),
                            author=top_snip.get("authorDisplayName"),
                            text=top_text,
                            source_url=video_url,
                            source_title=video_title,
                            parent_topic=keyword,
                            likes=top_snip.get("likeCount", 0),
                            reply_count=item.get("snippet", {}).get("totalReplyCount", 0),
                            original_created_at=pub_date,
                        ))

                    # Processa replies se existirem no thread
                    replies = item.get("replies", {}).get("comments", [])
                    for rep in replies:
                        rep_snip = rep.get("snippet", {})
                        rep_text = rep_snip.get("textDisplay") or rep_snip.get("textOriginal", "")
                        if self.is_valid_comment(rep_text):
                            rep_date = None
                            if rep_snip.get("publishedAt"):
                                try:
                                    rep_date = datetime.fromisoformat(rep_snip["publishedAt"].replace("Z", "+00:00"))
                                except Exception:
                                    pass

                            collected.append(self.normalize_comment(
                                external_id=rep.get("id", ""),
                                author=rep_snip.get("authorDisplayName"),
                                text=rep_text,
                                source_url=video_url,
                                source_title=video_title,
                                parent_topic=keyword,
                                likes=rep_snip.get("likeCount", 0),
                                reply_count=0,
                                original_created_at=rep_date,
                            ))

                next_page_token = response.get("nextPageToken")
                if not next_page_token:
                    break

                time.sleep(0.05)
            except Exception as e:
                logger.warning(f"[YouTube API] Fim de comentários ou erro no vídeo {video_id}: {e}")
                break

        return collected

    def _scrape_innertube_comments(
        self,
        video_id: str,
        video_title: str,
        keyword: str,
        max_comments: int = 300
    ) -> List[Dict[str, Any]]:
        """Fallback Zero-Cost via InnerTube."""
        collected = []
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        
        try:
            headers = self.get_random_headers({"Referer": "https://www.youtube.com/"})
            resp = requests.get(video_url, headers=headers, timeout=self.timeout)
            if resp.status_code != 200:
                return []

            html = resp.text
            key_match = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html)
            if not key_match:
                return []
            
            innertube_key = key_match.group(1)
            token_match = re.search(r'"continuationCommand":{"token":"([^"]+)"', html)
            if not token_match:
                return []

            continuation_token = token_match.group(1)
            api_endpoint = f"https://www.youtube.com/youtubei/v1/next?key={innertube_key}"

            while continuation_token and len(collected) < max_comments:
                payload = {
                    "context": {
                        "client": {
                            "clientName": "WEB",
                            "clientVersion": "2.20240501.00.00",
                            "hl": "pt-BR",
                            "gl": "BR"
                        }
                    },
                    "continuation": continuation_token
                }
                
                post_resp = requests.post(api_endpoint, json=payload, headers=headers, timeout=self.timeout)
                if post_resp.status_code != 200:
                    break

                data = post_resp.json()
                continuation_token = None

                mutations = data.get("frameworkUpdates", {}).get("entityBatchUpdate", {}).get("mutations", [])
                for mut in mutations:
                    payload_data = mut.get("payload", {}).get("commentEntityPayload", {})
                    if payload_data:
                        content = payload_data.get("properties", {}).get("content", {}).get("content", "")
                        author = payload_data.get("author", {}).get("displayName", "")
                        like_count = payload_data.get("toolbar", {}).get("likeCountNotliked", "0")
                        
                        try:
                            likes_num = int(re.sub(r'\D', '', like_count)) if like_count else 0
                        except Exception:
                            likes_num = 0

                        if self.is_valid_comment(content):
                            collected.append(self.normalize_comment(
                                external_id=mut.get("entityKey", ""),
                                author=author,
                                text=content,
                                source_url=video_url,
                                source_title=video_title,
                                parent_topic=keyword,
                                likes=likes_num,
                            ))

                endpoints = data.get("onResponseReceivedEndpoints", [])
                for ep in endpoints:
                    cmd = ep.get("appendContinuationItemsAction", {}) or ep.get("reloadContinuationItemsCommand", {})
                    for cont_item in cmd.get("continuationItems", []):
                        next_token = cont_item.get("continuationItemRenderer", {}).get("continuationEndpoint", {}).get("continuationCommand", {}).get("token")
                        if next_token:
                            continuation_token = next_token

                time.sleep(0.2)
        except Exception as e:
            logger.debug(f"[YouTube InnerTube] Exceção na extração do vídeo {video_id}: {e}")

        return collected

    def extract(
        self,
        keywords: List[str],
        targets: Optional[List[str]] = None,
        limit: int = 10000,
        study_id: Optional[int] = None,
        tenant_id: Optional[int] = None,
        db: Optional[Session] = None,
    ) -> List[Dict[str, Any]]:
        """
        Executa extração massiva no YouTube buscando em dezenas de vídeos do nicho.
        """
        all_comments: List[Dict[str, Any]] = []
        seen_ids = set()
        
        youtube = self._get_youtube_service()
        use_api = youtube is not None
        
        print(f"\n[YouTube] 🎬 Iniciando extração massiva (Meta: {limit} comentários)...")
        print(f"[YouTube] Modo: {'API Oficial v3' if use_api else 'InnerTube Scraper (Zero Quota)'}")

        custom_video_ids = []
        if targets:
            for t in targets:
                if "watch?v=" in t:
                    vid = t.split("watch?v=")[1].split("&")[0]
                    custom_video_ids.append({"video_id": vid, "title": "Custom Video", "channel": ""})
                elif "youtu.be/" in t:
                    vid = t.split("youtu.be/")[1].split("?")[0]
                    custom_video_ids.append({"video_id": vid, "title": "Custom Video", "channel": ""})

        search_terms = keywords if keywords else ["marketing digital", "vendas online", "copywriting"]
        videos_to_scrape = list(custom_video_ids)

        if use_api:
            # Expande a busca de vídeos para atingir metas altas (10k+)
            for kw in search_terms:
                if len(videos_to_scrape) >= 100:
                    break
                found = self._search_videos_api(youtube, query=kw, max_videos=30)
                for f in found:
                    if f["video_id"] not in {v["video_id"] for v in videos_to_scrape}:
                        f["keyword"] = kw
                        videos_to_scrape.append(f)

        if not videos_to_scrape:
            for kw in search_terms:
                try:
                    search_url = f"https://www.youtube.com/results?search_query={requests.utils.quote(kw)}&sp=CAM%253D"
                    headers = self.get_random_headers()
                    s_resp = requests.get(search_url, headers=headers, timeout=self.timeout)
                    if s_resp.status_code == 200:
                        vids = re.findall(r'/watch\?v=([a-zA-Z0-9_-]{11})', s_resp.text)
                        for vid in set(vids):
                            if vid not in {v["video_id"] for v in videos_to_scrape}:
                                videos_to_scrape.append({
                                    "video_id": vid,
                                    "title": f"YouTube Video ({kw})",
                                    "channel": "",
                                    "keyword": kw
                                })
                except Exception as e:
                    logger.warning(f"[YouTube Scraper] Erro ao buscar vídeos para {kw}: {e}")

        print(f"[YouTube] 📹 {len(videos_to_scrape)} vídeos mapeados para mineração.")
        comments_per_video = max(150, limit // max(1, len(videos_to_scrape)))

        for idx, video in enumerate(videos_to_scrape, 1):
            if len(all_comments) >= limit:
                break

            vid_id = video["video_id"]
            vid_title = video.get("title", f"Video {vid_id}")
            kw = video.get("keyword", keywords[0] if keywords else "general")

            vid_comments = []
            if use_api:
                vid_comments = self._fetch_comments_from_video_api(
                    youtube, vid_id, vid_title, kw, max_comments=comments_per_video
                )
            
            if not vid_comments:
                vid_comments = self._scrape_innertube_comments(
                    vid_id, vid_title, kw, max_comments=comments_per_video
                )

            added = 0
            for c in vid_comments:
                c_id = c.get("external_id")
                if c_id and c_id not in seen_ids:
                    seen_ids.add(c_id)
                    all_comments.append(c)
                    added += 1
                elif not c_id:
                    all_comments.append(c)
                    added += 1

                if len(all_comments) >= limit:
                    break

            if idx % 5 == 0 or len(all_comments) >= limit:
                print(f"  [{idx}/{len(videos_to_scrape)}] Vídeos processados. Total acumulado: {len(all_comments)}/{limit}")

            if db and study_id and tenant_id and added > 0:
                self.save_comments_to_db(db, study_id, tenant_id, vid_comments, batch_size=200)

        print(f"[YouTube] ✅ Concluído: {len(all_comments)} comentários extraídos.")
        return all_comments
