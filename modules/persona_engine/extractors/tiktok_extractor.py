# modules/persona_engine/extractors/tiktok_extractor.py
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

logger = logging.getLogger("persona_engine.tiktok")

class TikTokExtractor(BaseExtractor):
    """
    Extrator de comentários do TikTok utilizando Playwright + Interceptação de Rede.
    Navega publicamente e escuta o endpoint `/api/comment/list/`.
    """
    platform = "tiktok"

    def __init__(self, timeout: int = 30, max_retries: int = 3):
        super().__init__(timeout=timeout, max_retries=max_retries)

    def _playwright_extract(self, keywords: List[str], targets: Optional[List[str]], limit: int) -> List[Dict[str, Any]]:
        from playwright.sync_api import sync_playwright
        from playwright_stealth import Stealth

        all_comments = []
        seen_ids = set()

        target_list = targets if targets else (keywords if keywords else ["marketingdigital"])
        
        target_urls = []
        for t in target_list:
            if "tiktok.com" in t:
                target_urls.append(t)
            else:
                target_urls.append(f"https://www.tiktok.com/search?q={t.replace(' ', '%20')}")

        if not target_urls:
            target_urls = ["https://www.tiktok.com/search?q=marketing%20digital"]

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
                    if "/api/comment/list/" in response.url:
                        if response.status == 200:
                            data = response.json()
                            comments_data = data.get("comments", [])
                            if comments_data:
                                for item in comments_data:
                                    text = item.get("text", "")
                                    if self.is_valid_comment(text):
                                        cid = str(item.get("cid", ""))
                                        if cid and cid not in seen_ids:
                                            created_at = None
                                            if item.get("create_time"):
                                                try:
                                                    created_at = datetime.fromtimestamp(item["create_time"], tz=timezone.utc)
                                                except Exception:
                                                    pass
                                            
                                            user_info = item.get("user", {})
                                            author = user_info.get("nickname") or user_info.get("unique_id") or "tiktok_user"
                                            
                                            all_comments.append(self.normalize_comment(
                                                external_id=cid,
                                                author=author,
                                                text=text,
                                                source_url=page.url,
                                                source_title="TikTok Video",
                                                parent_topic=target_list[0],
                                                likes=item.get("digg_count", 0),
                                                reply_count=item.get("reply_comment_total", 0),
                                                original_created_at=created_at,
                                            ))
                                            seen_ids.add(cid)
                except Exception as e:
                    pass

            page.on("response", handle_response)

            try:
                for target_url in target_urls:
                    if len(all_comments) >= limit:
                        break
                        
                    print(f"[TikTok Playwright] Navegando para {target_url}...")
                    page.goto(target_url, wait_until='domcontentloaded')
            
                    # --- BYPASS LOGIN & BIRTHDAY ---
                    try:
                        page.click('text=Skip', timeout=3000)
                        time.sleep(1)
                    except Exception:
                        pass
                        
                    try:
                        # Select Month
                        page.click('div[aria-label^="Month"]', timeout=2000)
                        time.sleep(0.5)
                        page.click('div[role="option"]:has-text("January")', timeout=2000)
                        time.sleep(0.5)
                        # Select Day
                        page.click('div[aria-label^="Day"]', timeout=2000)
                        time.sleep(0.5)
                        page.click('div[role="option"]:has-text("15")', timeout=2000)
                        time.sleep(0.5)
                        # Select Year
                        page.click('div[aria-label^="Year"]', timeout=2000)
                        time.sleep(0.5)
                        page.click('div[role="option"]:has-text("1995")', timeout=2000)
                        time.sleep(1)
                        
                        # Click Next
                        page.click('button[data-e2e="next-button"]', timeout=2000)
                        time.sleep(2)
                    except Exception as e:
                        print(f"[TikTok Playwright] Aviso: Bypass de data de nascimento falhou ou não foi necessário. ({e})")
                        pass
                    
                    time.sleep(2)
                    # ---------------------------------

                    if "/search" in target_url:
                        # Extrair links de videos
                        video_links = []
                        # scroll down a bit
                        for _ in range(3):
                            page.evaluate("window.scrollBy(0, 1000)")
                            time.sleep(1)
                            
                        elements = page.query_selector_all("a[href*='/video/']")
                        for el in elements:
                            href = el.get_attribute("href")
                            if href and "tiktok.com" not in href:
                                video_links.append(f"https://www.tiktok.com{href}")
                            elif href:
                                video_links.append(href)
                        
                        # Limitar a 10 videos por busca
                        for video_url in list(set(video_links))[:10]:
                            if len(all_comments) >= limit:
                                break
                            print(f"   -> Raspando vídeo {video_url}")
                            page.goto(video_url)
                            time.sleep(random.uniform(2.0, 4.0))
                            
                            # Scroll no painel de comentários do vídeo
                            try:
                                for _ in range(10): # scrolar 10x
                                    if len(all_comments) >= limit:
                                        break
                                    # O div de comentarios no tiktok web costuma ser especifico, mas podemos tentar rolar a janela toda ou dar tab focus
                                    page.mouse.wheel(0, 1000)
                                    time.sleep(random.uniform(1.0, 2.5))
                            except Exception:
                                pass
                    else:
                        print(f"   -> Raspando vídeo {target_url}")
                        try:
                            for _ in range(15):
                                if len(all_comments) >= limit:
                                    break
                                page.mouse.wheel(0, 1000)
                                time.sleep(random.uniform(1.0, 2.5))
                        except Exception:
                            pass

            except Exception as e:
                logger.error(f"[TikTok Playwright] Erro durante a navegação: {e}")
            finally:
                context.close()
                browser.close()

        return all_comments

    def extract(
        self,
        keywords: List[str],
        targets: Optional[List[str]] = None,
        limit: int = 2000,
        study_id: Optional[int] = None,
        tenant_id: Optional[int] = None,
        db: Optional[Session] = None,
    ) -> List[Dict[str, Any]]:
        """
        Executa extração em massa no TikTok via Playwright.
        """
        all_comments: List[Dict[str, Any]] = []

        print(f"\n[TikTok] 🎵 Iniciando extração massiva Playwright (Meta: {limit} comentários)...")

        all_comments = self._playwright_extract(keywords, targets, limit)

        if db and study_id and tenant_id and all_comments:
            self.save_comments_to_db(db, study_id, tenant_id, all_comments, batch_size=200)

        print(f"[TikTok] ✅ Concluído: {len(all_comments)} comentários extraídos.")
        return all_comments
