from playwright.sync_api import sync_playwright
import time

def test_ra():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Test Bing search for ReclameAqui links
        print("Navigating to Bing...")
        page.goto("https://www.bing.com/search?q=site:reclameaqui.com.br+\"agencia+de+marketing\"")
        time.sleep(3)
        
        links = []
        for a in page.locator("h2 a").all():
            href = a.get_attribute("href")
            if href and "reclameaqui.com.br" in href:
                links.append(href)
                
        print(f"Found {len(links)} ReclameAqui links on Bing.")
        
        if links:
            print(f"Testing first link: {links[0]}")
            page.goto(links[0])
            time.sleep(5)
            # Reclame Aqui complaint text is usually inside a <p> inside a div with class 'lzlu7c-17' or similar, but the main text is usually accessible via a generic text search or a common data-testid.
            # Usually the complaint is in a tag with data-testid="complaint-description"
            try:
                description = page.locator("[data-testid='complaint-description']").inner_text()
                print("Complaint Text Found:\n", description[:200], "...")
            except Exception as e:
                print("Could not find complaint text by data-testid. Error:", e)
                # Fallback to get some text from the page to see if we bypassed CF
                text = page.locator("body").inner_text()
                print("Page body start:\n", text[:200])
                
        browser.close()

if __name__ == "__main__":
    test_ra()
