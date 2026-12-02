from playwright.sync_api import sync_playwright

def test_trustpilot():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print("Acessando Trustpilot...")
        page.goto('https://br.trustpilot.com/search?query=curso+marketing+digital', wait_until='domcontentloaded')
        
        links = page.eval_on_selector_all('a', 'els => els.map(e => e.href).filter(l => l.includes("/review/"))')
        # Limpar duplicatas
        links = list(set(links))
        
        print('Business links found:', len(links))
        
        if links:
            print('Testing one business:', links[0])
            page.goto(links[0], wait_until='domcontentloaded')
            page.wait_for_timeout(2000)
            
            reviews = page.eval_on_selector_all('p[data-service-review-text-typography="true"]', 'els => els.map(e => e.innerText)')
            print('Reviews found:', len(reviews))
            for r in reviews[:2]:
                print('-', r)
                
        browser.close()

if __name__ == '__main__':
    test_trustpilot()
