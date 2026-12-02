import json
import time
from playwright.sync_api import sync_playwright

# Test Playwright on specific RA complaint URLs
urls_to_test = [
    "https://www.reclameaqui.com.br/up-social-media/servico-nao-prestado_PIgKfTwyRDK3TaEY/", # example pattern if any
    "https://www.reclameaqui.com.br/empresa/up-social-media/lista-reclamacoes/",
    "https://www.reclameaqui.com.br/empresa/agenciagram/lista-reclamacoes/"
]

def fetch_ra_page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        # Go to a complaints list page
        url = "https://www.reclameaqui.com.br/empresa/up-social-media/lista-reclamacoes/"
        print(f"Navigating to {url}...")
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(3)
        
        # Get complaint cards/links
        cards = page.locator("a[href*='/reclamacao/']").all()
        print(f"Found {len(cards)} complaint links on page.")
        
        links = []
        for card in cards:
            href = card.get_attribute("href")
            if href:
                full_url = "https://www.reclameaqui.com.br" + href if href.startswith("/") else href
                links.append(full_url)
                
        print(f"Sample complaint links: {links[:5]}")
        
        # Visit first complaint link
        if links:
            print(f"Visiting complaint: {links[0]}")
            page.goto(links[0], wait_until="domcontentloaded")
            time.sleep(3)
            
            title = page.locator("h1").inner_text() if page.locator("h1").count() > 0 else ""
            print(f"Title: {title}")
            
            # ReclameAqui complaint body text
            content_el = page.locator("[data-testid='complaint-description']")
            if content_el.count() > 0:
                print("Complaint Content:\n", content_el.inner_text())
            else:
                print("Fallback text snippet:\n", page.locator("body").inner_text()[:400])

        browser.close()

if __name__ == "__main__":
    fetch_ra_page()
