import time
from typing import List, Dict

try:
    from playwright.sync_api import sync_playwright
    from playwright_stealth import Stealth
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    sync_playwright = None
    Stealth = None
    PLAYWRIGHT_AVAILABLE = False

class AmazonReviewsExtractor:
    """
    Extrator de reviews da Amazon focado em extrair objeções (1 a 3 estrelas).
    Usa Playwright Stealth para simular um navegador real.
    """
    def __init__(self):
        self.base_url = "https://www.amazon.com.br"
        
    def _get_top_products(self, page, keyword: str, limit: int = 3) -> List[str]:
        """Busca a palavra-chave e retorna os ASINs dos produtos do topo."""
        search_url = f"{self.base_url}/s?k={keyword.replace(' ', '+')}"
        print(f"[Amazon] Acessando busca: {search_url}")
        
        page.goto(search_url, wait_until='domcontentloaded')
        time.sleep(3) # Pausa humana
        
        # Extrair ASINs (Amazon Standard Identification Number) dos primeiros resultados
        asins = page.eval_on_selector_all(
            'div[data-asin]',
            '''els => els
                .map(e => e.getAttribute('data-asin'))
                .filter(asin => asin && asin.trim().length > 0)
            '''
        )
        return asins[:limit]

    def _get_bad_reviews(self, page, asin: str, max_reviews: int = 10) -> List[Dict]:
        """Acessa a página de reviews de um produto filtrando por notas baixas/críticas."""
        # URL direta para a página de todas as avaliações, ordenadas por mais recentes, filtradas por críticas
        reviews_url = f"{self.base_url}/product-reviews/{asin}/ref=cm_cr_arp_d_viewopt_sr?ie=UTF8&reviewerType=all_reviews&filterByStar=critical&pageNumber=1&sortBy=recent"
        print(f"[Amazon] Acessando reviews críticos do produto {asin}...")
        
        page.goto(reviews_url, wait_until='domcontentloaded')
        time.sleep(4)
        
        reviews = []
        try:
            # Seletores comuns da Amazon para blocos de review
            review_elements = page.query_selector_all('div[data-hook="review"]')
            
            for el in review_elements[:max_reviews]:
                try:
                    title_el = el.query_selector('a[data-hook="review-title"] span')
                    text_el = el.query_selector('span[data-hook="review-body"] span')
                    rating_el = el.query_selector('i[data-hook="review-star-rating"] span')
                    
                    title = title_el.inner_text().strip() if title_el else ""
                    text = text_el.inner_text().strip() if text_el else ""
                    rating = rating_el.inner_text().strip() if rating_el else ""
                    
                    if text:
                        reviews.append({
                            "asin": asin,
                            "rating": rating,
                            "title": title,
                            "text": text
                        })
                except Exception as e:
                    print(f"[Amazon] Erro ao processar um bloco de review: {e}")
                    
        except Exception as e:
            print(f"[Amazon] Erro ao carregar reviews do {asin}: {e}")
            
        return reviews

    def extract(self, keyword: str, products_limit: int = 3, reviews_per_product: int = 10) -> Dict[str, List[Dict]]:
        """Orquestra a busca e extração de objeções na Amazon."""
        results = {"keyword": keyword, "objections": []}
        if not PLAYWRIGHT_AVAILABLE:
            return results
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled'])
            page = browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            Stealth().apply_stealth_sync(page)
            
            # 1. Encontrar top ASINs
            asins = self._get_top_products(page, keyword, limit=products_limit)
            print(f"[Amazon] Encontrados {len(asins)} produtos: {asins}")
            
            # 2. Extrair reviews críticos de cada ASIN
            for asin in asins:
                bad_reviews = self._get_bad_reviews(page, asin, max_reviews=reviews_per_product)
                results["objections"].extend(bad_reviews)
                
            browser.close()
            
        return results

if __name__ == "__main__":
    import json
    extractor = AmazonReviewsExtractor()
    # "marketing digital" is broad, maybe we look for a book
    res = extractor.extract("livro marketing digital", products_limit=2, reviews_per_product=5)
    print(json.dumps(res, indent=4, ensure_ascii=False))
