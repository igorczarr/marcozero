# modules/persona_engine/extractors/reddit_extractor.py
import os
import sys
import time
import json
import re
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
import requests

from .base import BaseExtractor

logger = logging.getLogger("persona_engine.reddit")

DEFAULT_SUBREDDITS_BY_NICHE = {
    "marketing": ["marketing", "digitalmarketing", "entrepreneur", "smallbusiness", "copywriting", "PPC", "saas"],
    "vendas": ["sales", "entrepreneur", "smallbusiness", "growthhacking"],
    "financas": ["investimentos", "farialimabets", "financaspessoais", "CryptoCurrency", "stocks"],
    "tecnologia": ["brdev", "programacao", "startups", "webdev", "artificial"],
    "geral": ["brasil", "conversas", "desabafos", "pergunteaoreddit"]
}

class RedditExtractor(BaseExtractor):
    """
    Extrator de comentários do Reddit de alta eficiência.
    Pipeline Multi-Camadas:
      - Camada 1: Pullpush API pública com paginação temporal.
      - Camada 2: RSS Feeds oficiais do Reddit.
      - Camada 3: Ator Apify `trudax/reddit-scraper-lite` para extração em lote garantida.
    """
    platform = "reddit"

    def __init__(self, timeout: int = 15, max_retries: int = 3):
        super().__init__(timeout=timeout, max_retries=max_retries)
        self.session = requests.Session()
        self.apify_token = os.getenv("APIFY_TOKEN")

    def _get_subreddits_for_niche(self, niche: Optional[str], custom_targets: Optional[List[str]]) -> List[str]:
        """Resolve a lista de subreddits a serem minerados."""
        subs = []
        if custom_targets:
            for t in custom_targets:
                clean_t = t.replace("r/", "").replace("/", "").strip()
                if clean_t:
                    subs.append(clean_t)

        if not subs:
            niche_key = (niche or "").lower()
            found = False
            for k, val in DEFAULT_SUBREDDITS_BY_NICHE.items():
                if k in niche_key:
                    subs.extend(val)
                    found = True
                    break
            if not found:
                subs.extend(["marketing", "entrepreneur", "smallbusiness", "brasil", "copywriting"])

        return list(dict.fromkeys(subs))

    def _fetch_comments_via_pullpush(
        self,
        query: str,
        subreddit: Optional[str] = None,
        max_comments: int = 500
    ) -> List[Dict[str, Any]]:
        """Extrai comentários via Pullpush API."""
        comments = []
        before_timestamp = None
        base_url = "https://api.pullpush.io/reddit/search/comment/"
        headers = self.get_random_headers({"User-Agent": "OrionPersonaMiner/2.0"})

        attempts = 0
        while len(comments) < max_comments and attempts < 5:
            attempts += 1
            params = {
                "q": query,
                "size": min(100, max_comments - len(comments)),
                "sort": "desc"
            }
            if subreddit:
                params["subreddit"] = subreddit
            if before_timestamp:
                params["before"] = before_timestamp

            try:
                resp = self.session.get(base_url, params=params, headers=headers, timeout=self.timeout)
                if resp.status_code == 200:
                    data = resp.json().get("data", [])
                    if not data:
                        break

                    for item in data:
                        body = item.get("body", "")
                        if body and body != "[deleted]" and body != "[removed]" and self.is_valid_comment(body):
                            created_utc = item.get("created_utc")
                            dt = datetime.fromtimestamp(created_utc, tz=timezone.utc) if created_utc else None
                            
                            sub_name = item.get("subreddit", subreddit or "reddit")
                            permalink = item.get("permalink") or f"/r/{sub_name}/comments/{item.get('link_id', '')}"
                            
                            comments.append(self.normalize_comment(
                                external_id=item.get("id"),
                                author=item.get("author", "anonymous"),
                                text=body,
                                source_url=f"https://reddit.com{permalink}",
                                source_title=f"Reddit ({sub_name}) - {query}",
                                parent_topic=f"r/{sub_name} | {query}",
                                likes=item.get("score", 0),
                                original_created_at=dt,
                            ))

                    last_utc = data[-1].get("created_utc")
                    if last_utc and last_utc != before_timestamp:
                        before_timestamp = last_utc
                    else:
                        break

                    time.sleep(1.0)
                elif resp.status_code == 429:
                    time.sleep(2.0)
                else:
                    break
            except Exception as e:
                logger.debug(f"[Reddit Pullpush] Exceção na query '{query}': {e}")
                time.sleep(1.0)

        return comments

    def _fetch_comments_via_rss(self, subreddit: str, query: str) -> List[Dict[str, Any]]:
        """Extrai discussões via RSS oficial do Reddit."""
        comments = []
        rss_url = f"https://www.reddit.com/r/{subreddit}/search.rss?q={requests.utils.quote(query)}&restrict_sr=1&sort=relevance"
        headers = self.get_random_headers({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Orion/2.0"})

        try:
            import feedparser
            resp = self.session.get(rss_url, headers=headers, timeout=self.timeout)
            if resp.status_code == 200:
                feed = feedparser.parse(resp.text)
                for entry in feed.entries:
                    content_raw = entry.get("content", [{}])[0].get("value", "") or entry.get("summary", "")
                    clean_content = re.sub(r'<[^>]+>', ' ', content_raw)
                    clean_content = re.sub(r'\s+', ' ', clean_content).strip()

                    if self.is_valid_comment(clean_content):
                        author = getattr(entry, "author", "reddit_user")
                        comments.append(self.normalize_comment(
                            external_id=entry.get("id", entry.get("link", "")),
                            author=author,
                            text=clean_content,
                            source_url=entry.get("link"),
                            source_title=entry.get("title", f"Discussão r/{subreddit}"),
                            parent_topic=f"r/{subreddit} | {query}",
                            likes=5,
                        ))
        except Exception as e:
            logger.debug(f"[Reddit RSS] Erro ao extrair RSS de r/{subreddit}: {e}")

        return comments

    def _fetch_comments_via_apify(self, subreddits: List[str], keywords: List[str], limit: int = 1000) -> List[Dict[str, Any]]:
        """Fallback Apify `trudax/reddit-scraper-lite`."""
        if not self.apify_token:
            return []
        
        comments = []
        try:
            from apify_client import ApifyClient
            client = ApifyClient(self.apify_token)

            start_urls = [{"url": f"https://www.reddit.com/r/{sub}/"} for sub in subreddits[:3]]
            run_input = {
                "startUrls": start_urls,
                "searches": keywords[:3],
                "maxItems": min(limit, 500),
                "maxComments": min(limit, 1000),
            }
            print(f"[Reddit Apify] Executando extração para subreddits {subreddits[:3]} (meta: {limit})...")
            run = client.actor("trudax/reddit-scraper-lite").call(run_input=run_input, timeout_secs=180)

            if run and "defaultDatasetId" in run:
                for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                    body = item.get("body") or item.get("text") or item.get("title", "")
                    if self.is_valid_comment(body):
                        sub_name = item.get("subreddit") or subreddits[0]
                        comments.append(self.normalize_comment(
                            external_id=item.get("id"),
                            author=item.get("author", "anonymous"),
                            text=body,
                            source_url=item.get("url"),
                            source_title=item.get("title", f"Reddit r/{sub_name}"),
                            parent_topic=f"r/{sub_name}",
                            likes=item.get("score", 0),
                        ))
        except Exception as e:
            logger.error(f"[Reddit Apify] Erro no fallback Apify: {e}")

        return comments

    def extract(
        self,
        keywords: List[str],
        targets: Optional[List[str]] = None,
        limit: int = 4000,
        study_id: Optional[int] = None,
        tenant_id: Optional[int] = None,
        db: Optional[Session] = None,
    ) -> List[Dict[str, Any]]:
        """
        Executa extração em massa no Reddit.
        """
        all_comments: List[Dict[str, Any]] = []
        seen_ids = set()

        subreddits = self._get_subreddits_for_niche(keywords[0] if keywords else None, targets)
        search_terms = keywords if keywords else ["marketing", "vendas", "problema"]

        print(f"\n[Reddit] 🤖 Iniciando extração massiva (Meta: {limit} comentários)...")
        print(f"[Reddit] Subreddits-alvo: {', '.join(subreddits[:5])}")

        # 1. Pullpush API
        for kw in search_terms[:3]:
            if len(all_comments) >= limit:
                break
            pullpush_comms = self._fetch_comments_via_pullpush(query=kw, max_comments=min(200, limit - len(all_comments)))
            for c in pullpush_comms:
                cid = c.get("external_id")
                if cid and cid not in seen_ids:
                    seen_ids.add(cid)
                    all_comments.append(c)

        # 2. Feeds RSS
        if len(all_comments) < limit:
            for sub in subreddits[:4]:
                if len(all_comments) >= limit:
                    break
                for kw in search_terms[:2]:
                    rss_comms = self._fetch_comments_via_rss(subreddit=sub, query=kw)
                    for c in rss_comms:
                        cid = c.get("external_id")
                        if cid and cid not in seen_ids:
                            seen_ids.add(cid)
                            all_comments.append(c)

        # 3. Fallback Apify
        if len(all_comments) < (limit // 2) and self.apify_token:
            remaining = limit - len(all_comments)
            apify_comms = self._fetch_comments_via_apify(subreddits, search_terms, limit=remaining)
            for c in apify_comms:
                cid = c.get("external_id")
                if cid and cid not in seen_ids:
                    seen_ids.add(cid)
                    all_comments.append(c)

        # Salva no banco de dados
        if db and study_id and tenant_id and all_comments:
            self.save_comments_to_db(db, study_id, tenant_id, all_comments, batch_size=200)

        print(f"[Reddit] ✅ Concluído: {len(all_comments)} comentários extraídos.")
        return all_comments
