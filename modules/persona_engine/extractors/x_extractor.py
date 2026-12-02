# modules/persona_engine/extractors/x_extractor.py
import os
import sys
import time
import json
import re
import random
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from .base import BaseExtractor

logger = logging.getLogger("persona_engine.x")

class XExtractor(BaseExtractor):
    """
    Extrator de discussões do X (Twitter) utilizando Playwright + Stealth.
    Faz login com conta burner, pesquisa termos e intercepta respostas GraphQL.
    """
    platform = "x"

    def __init__(self, timeout: int = 30, max_retries: int = 3):
        super().__init__(timeout=timeout, max_retries=max_retries)
        self.x_user = os.getenv("X_USERNAME")
        self.x_pass = os.getenv("X_PASSWORD")

    def _playwright_extract(self, keywords: List[str], targets: Optional[List[str]], limit: int) -> List[Dict[str, Any]]:
        from playwright.sync_api import sync_playwright
        from playwright_stealth import Stealth

        all_comments = []
        seen_ids = set()

        if not self.x_user or not self.x_pass:
            logger.error("[X/Twitter] Credenciais burner não configuradas no .env (X_USERNAME/X_PASSWORD).")
            return []

        target_list = targets if targets else (keywords if keywords else ["marketing digital"])
        
        target_urls = []
        for t in target_list:
            if t.startswith("http"):
                target_urls.append(t)
            else:
                target_urls.append(f"https://x.com/search?q={t.replace(' ', '%20')}&src=typed_query&f=live")

        if not target_urls:
            target_urls = ["https://x.com/search?q=marketing%20digital&src=typed_query&f=live"]

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
            context = browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
            )
            page = context.new_page()
            Stealth().apply_stealth_sync(page)

            def extract_tweet_from_result(result, target_topic):
                try:
                    tweet = result.get("core", {}).get("user_results", {}).get("result", {}).get("legacy", {})
                    author = tweet.get("screen_name", "x_user")
                    
                    legacy = result.get("legacy", {})
                    text = legacy.get("full_text", "")
                    
                    if not text or not self.is_valid_comment(text):
                        return
                    
                    cid = legacy.get("id_str", "")
                    if cid and cid not in seen_ids:
                        created_at = None
                        if legacy.get("created_at"):
                            try:
                                # formato: "Thu Apr 06 15:28:43 +0000 2017"
                                created_at = datetime.strptime(legacy["created_at"], "%a %b %d %H:%M:%S %z %Y")
                            except Exception:
                                pass
                        
                        all_comments.append(self.normalize_comment(
                            external_id=cid,
                            author=author,
                            text=text,
                            source_url=f"https://x.com/{author}/status/{cid}",
                            source_title="X Tweet/Reply",
                            parent_topic=target_topic,
                            likes=legacy.get("favorite_count", 0),
                            reply_count=legacy.get("reply_count", 0),
                            original_created_at=created_at,
                        ))
                        seen_ids.add(cid)
                except Exception:
                    pass

            def handle_response(response):
                try:
                    if "/graphql/" in response.url and ("SearchTimeline" in response.url or "TweetDetail" in response.url):
                        if response.status == 200:
                            data = response.json()
                            
                            # Recursively search for "tweet_results" -> "result"
                            def find_tweets(obj):
                                if isinstance(obj, dict):
                                    if "tweet_results" in obj and "result" in obj["tweet_results"]:
                                        extract_tweet_from_result(obj["tweet_results"]["result"], target_list[0])
                                    for k, v in obj.items():
                                        find_tweets(v)
                                elif isinstance(obj, list):
                                    for item in obj:
                                        find_tweets(item)

                            find_tweets(data)
                except Exception as e:
                    pass

            page.on("response", handle_response)

            try:
                # Login no X
                print(f"[X Playwright] Realizando login furtivo como {self.x_user}...")
                page.goto("https://x.com/i/flow/login")
                
                # Preencher username
                page.wait_for_selector("input[autocomplete='username']", timeout=15000)
                time.sleep(random.uniform(1.0, 2.0))
                page.fill("input[autocomplete='username']", self.x_user)
                page.keyboard.press("Enter")
                
                # Preencher password
                page.wait_for_selector("input[name='password']", timeout=10000)
                time.sleep(random.uniform(1.0, 2.0))
                page.fill("input[name='password']", self.x_pass)
                page.keyboard.press("Enter")
                
                try:
                    page.wait_for_selector("a[aria-label='Home'], a[aria-label='Página Inicial']", timeout=15000)
                    print("[X Playwright] Login bem sucedido.")
                except Exception:
                    print("[X Playwright] Possível bloqueio ou lentidão. Tentando continuar...")

                time.sleep(random.uniform(2.0, 4.0))

                for target_url in target_urls:
                    if len(all_comments) >= limit:
                        break
                        
                    print(f"[X Playwright] Navegando para {target_url}...")
                    page.goto(target_url)
                    time.sleep(random.uniform(3.0, 5.0))

                    if "/search" in target_url:
                        try:
                            for _ in range(20): # scrolar varias paginas
                                if len(all_comments) >= limit:
                                    break
                                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                                time.sleep(random.uniform(1.5, 3.0))
                        except Exception:
                            pass
                    else:
                        # É uma thread publica especifica
                        try:
                            for _ in range(15):
                                if len(all_comments) >= limit:
                                    break
                                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                                time.sleep(random.uniform(1.5, 3.0))
                        except Exception:
                            pass

            except Exception as e:
                logger.error(f"[X Playwright] Erro durante a navegação: {e}")
            finally:
                context.close()
                browser.close()

        return all_comments

    def extract(
        self,
        keywords: List[str],
        targets: Optional[List[str]] = None,
        limit: int = 1000,
        study_id: Optional[int] = None,
        tenant_id: Optional[int] = None,
        db: Optional[Session] = None,
    ) -> List[Dict[str, Any]]:
        """
        Executa extração em massa no X via Playwright.
        """
        all_comments: List[Dict[str, Any]] = []

        print(f"\n[X/Twitter] 🐦 Iniciando extração massiva Playwright (Meta: {limit} comentários)...")

        all_comments = self._playwright_extract(keywords, targets, limit)

        if db and study_id and tenant_id and all_comments:
            self.save_comments_to_db(db, study_id, tenant_id, all_comments, batch_size=200)

        print(f"[X/Twitter] ✅ Concluído: {len(all_comments)} comentários extraídos.")
        return all_comments
