# modules/persona_engine/extractors/instagram_extractor.py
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

logger = logging.getLogger("persona_engine.instagram")

class InstagramExtractor(BaseExtractor):
    """
    Extrator de comentários do Instagram utilizando Playwright + Stealth.
    Faz login com conta burner, navega furtivamente e intercepta GraphQL.
    """
    platform = "instagram"

    def __init__(self, timeout: int = 30, max_retries: int = 3):
        super().__init__(timeout=timeout, max_retries=max_retries)
        self.ig_user = os.getenv("IG_USERNAME")
        self.ig_pass = os.getenv("IG_PASSWORD")

    def _playwright_extract(self, keywords: List[str], targets: Optional[List[str]], limit: int) -> List[Dict[str, Any]]:
        from playwright.sync_api import sync_playwright
        from playwright_stealth import Stealth

        all_comments = []
        seen_ids = set()

        if not self.ig_user or not self.ig_pass:
            logger.error("[Instagram] Credenciais burner não configuradas no .env (IG_USERNAME/IG_PASSWORD).")
            return []

        target_list = targets if targets else (keywords if keywords else ["marketingdigital"])
        
        # Converte targets (pode ser URL, @usuario ou #hashtag)
        target_urls = []
        for t in target_list:
            if t.startswith("http"):
                target_urls.append(t)
            elif t.startswith("@"):
                target_urls.append(f"https://www.instagram.com/{t.replace('@', '').strip()}/")
            else:
                target_urls.append(f"https://www.instagram.com/explore/tags/{t.replace('#', '').strip()}/")

        if not target_urls:
            target_urls = ["https://www.instagram.com/explore/tags/marketingdigital/"]

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
            context = browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
            )
            page = context.new_page()
            Stealth().apply_stealth_sync(page)

            def handle_response(response):
                try:
                    if "/api/v1/media/" in response.url and "/comments/" in response.url:
                        if response.status == 200:
                            data = response.json()
                            comments_data = data.get("comments", [])
                            for node in comments_data:
                                text = node.get("text", "")
                                if self.is_valid_comment(text):
                                    cid = str(node.get("pk", ""))
                                    if cid and cid not in seen_ids:
                                        created_at = None
                                        if node.get("created_at"):
                                            try:
                                                created_at = datetime.fromtimestamp(node["created_at"], tz=timezone.utc)
                                            except Exception:
                                                pass
                                        
                                        all_comments.append(self.normalize_comment(
                                            external_id=cid,
                                            author=node.get("user", {}).get("username", "ig_user"),
                                            text=text,
                                            source_url=page.url,
                                            source_title="Instagram Comment",
                                            parent_topic=target_list[0],
                                            likes=node.get("comment_like_count", 0),
                                            original_created_at=created_at,
                                        ))
                                        seen_ids.add(cid)
                    elif "/graphql/query" in response.url or "/graphql/" in response.url:
                        if response.status == 200:
                            data = response.json()
                            edges = data.get("data", {}).get("shortcode_media", {}).get("edge_media_to_parent_comment", {}).get("edges", [])
                            for edge in edges:
                                node = edge.get("node", {})
                                text = node.get("text", "")
                                if self.is_valid_comment(text):
                                    cid = str(node.get("id", ""))
                                    if cid and cid not in seen_ids:
                                        created_at = None
                                        if node.get("created_at"):
                                            try:
                                                created_at = datetime.fromtimestamp(node["created_at"], tz=timezone.utc)
                                            except Exception:
                                                pass
                                        
                                        all_comments.append(self.normalize_comment(
                                            external_id=cid,
                                            author=node.get("owner", {}).get("username", "ig_user"),
                                            text=text,
                                            source_url=page.url,
                                            source_title="Instagram Comment",
                                            parent_topic=target_list[0],
                                            likes=node.get("edge_liked_by", {}).get("count", 0),
                                            original_created_at=created_at,
                                        ))
                                        seen_ids.add(cid)
                except Exception as e:
                    pass

            page.on("response", handle_response)

            try:
                print(f"[Instagram Playwright] Realizando login furtivo como {self.ig_user}...")
                page.goto("https://www.instagram.com/accounts/login/")
                page.wait_for_selector("input[name='username']", timeout=15000)
                
                time.sleep(random.uniform(1.0, 3.0))
                page.fill("input[name='username']", self.ig_user)
                time.sleep(random.uniform(0.5, 1.5))
                page.fill("input[name='password']", self.ig_pass)
                time.sleep(random.uniform(0.5, 1.5))
                page.click("button[type='submit']")
                
                try:
                    page.wait_for_selector("svg[aria-label='Home'], svg[aria-label='Página inicial']", timeout=15000)
                    print("[Instagram Playwright] Login bem sucedido.")
                except Exception:
                    print("[Instagram Playwright] Possível bloqueio ou lentidão. Tentando continuar...")

                time.sleep(random.uniform(2.0, 4.0))

                for target_url in target_urls:
                    if len(all_comments) >= limit:
                        break
                        
                    print(f"[Instagram Playwright] Navegando para {target_url}...")
                    page.goto(target_url)
                    time.sleep(random.uniform(3.0, 5.0))

                    if "/explore/tags/" in target_url or "/explore/" in target_url or target_url.endswith("/"):
                        post_links = []
                        elements = page.query_selector_all("a[href^='/p/'], a[href^='/reel/']")
                        for el in elements:
                            href = el.get_attribute("href")
                            if href:
                                post_links.append(f"https://www.instagram.com{href}")
                        
                        for post_url in list(set(post_links))[:10]:
                            if len(all_comments) >= limit:
                                break
                            print(f"   -> Raspando post {post_url}")
                            page.goto(post_url)
                            time.sleep(random.uniform(2.0, 4.0))
                            
                            try:
                                for _ in range(5):
                                    if len(all_comments) >= limit:
                                        break
                                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                                    time.sleep(random.uniform(1.0, 2.5))
                                    load_more_svgs = page.query_selector_all("svg[aria-label='Carregar mais comentários'], svg[aria-label='Load more comments']")
                                    if load_more_svgs:
                                        load_more_svgs[-1].click(force=True)
                                        time.sleep(random.uniform(1.0, 3.0))
                                    else:
                                        break
                            except Exception:
                                pass
                    else:
                        print(f"   -> Raspando post {target_url}")
                        try:
                            for _ in range(10):
                                if len(all_comments) >= limit:
                                    break
                                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                                time.sleep(random.uniform(1.0, 2.5))
                                load_more_svgs = page.query_selector_all("svg[aria-label='Carregar mais comentários'], svg[aria-label='Load more comments']")
                                if load_more_svgs:
                                    load_more_svgs[-1].click(force=True)
                                    time.sleep(random.uniform(1.0, 3.0))
                                else:
                                    break
                        except Exception:
                            pass

            except Exception as e:
                logger.error(f"[Instagram Playwright] Erro durante a navegação: {e}")
            finally:
                context.close()
                browser.close()

        return all_comments

    def extract(
        self,
        keywords: List[str],
        targets: Optional[List[str]] = None,
        limit: int = 3000,
        study_id: Optional[int] = None,
        tenant_id: Optional[int] = None,
        db: Optional[Session] = None,
    ) -> List[Dict[str, Any]]:
        """
        Executa extração no Instagram utilizando Playwright local zero-cost.
        """
        all_comments: List[Dict[str, Any]] = []
        print(f"\n[Instagram] 📸 Iniciando extração massiva Playwright (Meta: {limit} comentários)...")
        all_comments = self._playwright_extract(keywords, targets, limit)
        if db and study_id and tenant_id and all_comments:
            self.save_comments_to_db(db, study_id, tenant_id, all_comments, batch_size=300)
        print(f"[Instagram] ✅ Concluído: {len(all_comments)} comentários extraídos.")
        return all_comments
