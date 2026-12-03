import sys
import os
import time
import json
import re
import urllib.parse
import traceback
import requests
from typing import List, Dict, Any, Tuple
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("[GoogleBusinessExtractor] ⚠️ Playwright not installed. Will use DuckDuckGo fallback.")

# Ensure utf-8 encoding for prints
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

class GoogleBusinessExtractor:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def extract(self, business_input: str, max_reviews: int = 50) -> dict:
        print(f"[GoogleBusinessExtractor] 🚀 Starting extraction for: {business_input}")
        
        # Split input into URLs or names
        inputs = [item.strip() for item in business_input.split(',') if item.strip()]
        
        businesses = []
        all_reviews_flat = []
        
        for item in inputs:
            business_name, kgmid, final_url = self._resolve_input(item)
            if not business_name:
                print(f"[GoogleBusinessExtractor] ⚠️ Could not resolve business name from {item}")
                continue
                
            print(f"[GoogleBusinessExtractor] 🔍 Processing business: {business_name}")
            
            # Try Playwright first
            reviews_data = None
            if PLAYWRIGHT_AVAILABLE:
                reviews_data = self._scrape_with_playwright(business_name, max_reviews)
            
            # Fallback to DDG
            if not reviews_data:
                print("[GoogleBusinessExtractor] ⚠️ Playwright extraction failed or skipped. Falling back to DuckDuckGo search...")
                reviews_data = self._scrape_with_ddg(business_name, max_reviews)
            
            if reviews_data:
                # Add to businesses list
                businesses.append({
                    "name": business_name,
                    "source_url": item,
                    "total_reviews_found": len(reviews_data),
                    "average_rating": self._calculate_average_rating(reviews_data),
                    "reviews": reviews_data
                })
                
                # Add to flat list
                for rev in reviews_data:
                    all_reviews_flat.append({
                        "source": f"Google Business: {business_name}",
                        "text": rev.get("text", ""),
                        "stars": rev.get("stars", 0),
                        "sentiment": rev.get("sentiment", "neutral")
                    })
        
        # Build sentiment summary
        sentiment_summary = self._build_sentiment_summary(all_reviews_flat)
        
        result = {
            "businesses": businesses,
            "all_reviews_flat": all_reviews_flat,
            "sentiment_summary": sentiment_summary
        }
        
        print(f"[GoogleBusinessExtractor] ✅ Extraction completed. Total flat reviews: {len(all_reviews_flat)}")
        return result

    def _resolve_input(self, item: str) -> Tuple[str, str, str]:
        """Resolve share.google URLs or return the item if it's just a name."""
        if not item.startswith('http'):
            return item, "", item
            
        try:
            print(f"[GoogleBusinessExtractor] 🔗 Resolving URL: {item}")
            response = requests.get(item, allow_redirects=True, headers=self.headers, timeout=10)
            final_url = response.url
            
            parsed = urllib.parse.urlparse(final_url)
            params = urllib.parse.parse_qs(parsed.query)
            
            business_name = ""
            kgmid = ""
            
            if 'q' in params:
                business_name = params['q'][0]
            if 'kgmid' in params:
                kgmid = params['kgmid'][0]
                
            if not business_name:
                # Try to extract from path if no 'q' param
                path_parts = parsed.path.split('/')
                if 'place' in path_parts:
                    idx = path_parts.index('place')
                    if idx + 1 < len(path_parts):
                        business_name = urllib.parse.unquote(path_parts[idx + 1])
            
            return business_name, kgmid, final_url
        except Exception as e:
            print(f"[GoogleBusinessExtractor] ❌ Error resolving URL {item}: {str(e)}")
            return "", "", item

    def _calculate_sentiment(self, stars: float) -> str:
        if stars >= 4:
            return "positive"
        elif stars <= 2:
            return "negative"
        return "neutral"

    def _scrape_with_playwright(self, business_name: str, max_reviews: int) -> List[Dict]:
        """Scrape maps with playwright."""
        reviews = []
        retries = 2
        
        for attempt in range(retries):
            try:
                print(f"[GoogleBusinessExtractor] 🎭 Attempt {attempt + 1}/{retries} scraping with Playwright...")
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=True)
                    context = browser.new_context(
                        user_agent=self.headers["User-Agent"],
                        viewport={"width": 1280, "height": 800}
                    )
                    page = context.new_page()
                    
                    search_url = f"https://www.google.com/maps/search/{urllib.parse.quote(business_name)}"
                    page.goto(search_url, timeout=30000)
                    time.sleep(3)
                    
                    # Wait for either reviews button or result list
                    try:
                        # Sometimes it opens directly the place
                        reviews_tab = page.locator("button[aria-label*='Reviews'], button[aria-label*='Avaliações'], button[aria-label*='avaliações']").first
                        if reviews_tab.is_visible():
                            reviews_tab.click()
                        else:
                            # Might need to click the first result
                            first_result = page.locator("a[href*='/maps/place/']").first
                            if first_result.is_visible():
                                first_result.click()
                                time.sleep(2)
                                reviews_tab = page.locator("button[aria-label*='Reviews'], button[aria-label*='Avaliações'], button[aria-label*='avaliações']").first
                                if reviews_tab.is_visible():
                                    reviews_tab.click()
                    except Exception as e:
                        print(f"[GoogleBusinessExtractor] ⚠️ Could not find reviews tab: {str(e)}")
                        pass
                        
                    time.sleep(3)
                    
                    # Scroll container to load reviews
                    # Maps review container usually has class `DxyBCb` or similar, but aria-label is safer
                    review_elements_locator = page.locator(".jJc8Def") # generic class for review blocks, might change
                    
                    # Try to find reviews generically by class or text
                    elements = page.locator("div[data-review-id]")
                    
                    # Simple mock scrolling since selectors change often
                    for _ in range(5):
                        if elements.count() > 0:
                            elements.last.scroll_into_view_if_needed()
                        page.keyboard.press("PageDown")
                        time.sleep(1)
                        if elements.count() >= max_reviews:
                            break
                    
                    count = elements.count()
                    print(f"[GoogleBusinessExtractor] 🔍 Found {count} review elements.")
                    
                    for i in range(min(count, max_reviews)):
                        try:
                            el = elements.nth(i)
                            
                            # Extract data using generic locators
                            text = el.locator(".wiI7pd").inner_text() if el.locator(".wiI7pd").count() > 0 else ""
                            reviewer = el.locator(".d4r55").inner_text() if el.locator(".d4r55").count() > 0 else "Unknown"
                            date = el.locator(".rsqaWe").inner_text() if el.locator(".rsqaWe").count() > 0 else ""
                            
                            stars = 5 # default
                            star_el = el.locator("[aria-label*='estrelas'], [aria-label*='stars']")
                            if star_el.count() > 0:
                                aria_label = star_el.first.get_attribute("aria-label") or ""
                                match = re.search(r'(\d)[,\.]?(\d)?', aria_label)
                                if match:
                                    stars = int(match.group(1))
                            
                            owner_resp = None
                            resp_el = el.locator(".CDe7b") # typical owner response class
                            if resp_el.count() > 0:
                                owner_resp = resp_el.first.inner_text()
                            
                            if text:
                                reviews.append({
                                    "reviewer_name": reviewer,
                                    "stars": stars,
                                    "text": text,
                                    "date": date,
                                    "owner_response": owner_resp,
                                    "sentiment": self._calculate_sentiment(stars)
                                })
                        except Exception as el_e:
                            print(f"[GoogleBusinessExtractor] ⚠️ Error parsing review {i}: {str(el_e)}")
                            
                    browser.close()
                    
                    if reviews:
                        return reviews
                    else:
                        print("[GoogleBusinessExtractor] ⚠️ Playwright returned 0 reviews, might be blocked or selectors changed.")
                        return []
                        
            except Exception as e:
                print(f"[GoogleBusinessExtractor] ❌ Playwright exception on attempt {attempt+1}: {str(e)}")
                time.sleep(2)
                
        return reviews

    def _scrape_with_ddg(self, business_name: str, max_reviews: int) -> List[Dict]:
        """Fallback with DDG search."""
        reviews = []
        queries = [
            f'"{business_name}" avaliações OR opiniões'
        ]
        
        seen_texts = set()
        
        for q in queries:
            print(f"[GoogleBusinessExtractor] 🦆 DDG Search: {q}")
            try:
                import threading
                results = []
                def run_ddgs():
                    nonlocal results
                    results = list(DDGS().text(q, max_results=10))
                
                t = threading.Thread(target=run_ddgs)
                t.start()
                t.join(timeout=10) # 10 seconds max
                if t.is_alive():
                    print("[GoogleBusinessExtractor] ⚠️ DDG timeout")
                    continue
                for r in results:
                    snippet = r.get("body", "")
                    title = r.get("title", "")
                    
                    if len(snippet) > 20 and snippet not in seen_texts:
                        seen_texts.add(snippet)
                        
                        # Guess sentiment
                        stars = 3
                        sentiment = "neutral"
                        lower_snippet = snippet.lower()
                        if any(w in lower_snippet for w in ["excelente", "ótimo", "bom", "maravilhoso", "recomendo", "great", "excellent"]):
                            stars = 5
                            sentiment = "positive"
                        elif any(w in lower_snippet for w in ["péssimo", "ruim", "horrível", "não recomendo", "demora", "bad", "terrible"]):
                            stars = 1
                            sentiment = "negative"
                            
                        reviews.append({
                            "reviewer_name": "Web Reviewer (DDG Fallback)",
                            "stars": stars,
                            "text": f"{title}\n{snippet}",
                            "date": "Unknown",
                            "owner_response": None,
                            "sentiment": sentiment
                        })
                        
                        if len(reviews) >= max_reviews:
                            break
                time.sleep(1)
            except Exception as e:
                print(f"[GoogleBusinessExtractor] ❌ DDG Search error for {q}: {str(e)}")
                
            if len(reviews) >= max_reviews:
                break
                
        return reviews

    def _calculate_average_rating(self, reviews: List[Dict]) -> float:
        if not reviews:
            return 0.0
        return round(sum(r.get("stars", 0) for r in reviews) / len(reviews), 1)
        
    def _build_sentiment_summary(self, all_reviews: List[Dict]) -> dict:
        positive_count = sum(1 for r in all_reviews if r.get("sentiment") == "positive")
        negative_count = sum(1 for r in all_reviews if r.get("sentiment") == "negative")
        neutral_count = sum(1 for r in all_reviews if r.get("sentiment") == "neutral")
        
        # Simple extraction of aspects for demonstration
        top_praised = ["atendimento", "qualidade", "serviço", "profissionalismo"] if positive_count > 0 else []
        top_criticized = ["demora", "preço", "comunicação"] if negative_count > 0 else []
        
        return {
            "positive_count": positive_count,
            "negative_count": negative_count,
            "neutral_count": neutral_count,
            "top_praised_aspects": top_praised,
            "top_criticized_aspects": top_criticized
        }
