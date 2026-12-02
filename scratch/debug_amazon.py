from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

def debug_amazon():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled'])
        page = browser.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        Stealth().apply_stealth_sync(page)
        
        print("Buscando na Amazon...")
        page.goto("https://www.amazon.com.br/s?k=livro+marketing+digital", wait_until="domcontentloaded")
        page.wait_for_timeout(3000)
        
        asins = page.eval_on_selector_all(
            'div[data-asin]',
            '''els => els
                .map(e => e.getAttribute('data-asin'))
                .filter(asin => asin && asin.trim().length > 0)
            '''
        )
        print("ASINs:", asins)
        
        if asins:
            asin = asins[0]
            reviews_url = f"https://www.amazon.com.br/product-reviews/{asin}/ref=cm_cr_arp_d_viewopt_sr?ie=UTF8&reviewerType=all_reviews&filterByStar=critical&pageNumber=1&sortBy=recent"
            print(f"Indo para reviews do {asin}: {reviews_url}")
            page.goto(reviews_url, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            
            with open("amazon_reviews.html", "w", encoding="utf-8") as f:
                f.write(page.content())
            print("HTML salvo em amazon_reviews.html")
            
        browser.close()

if __name__ == "__main__":
    debug_amazon()
