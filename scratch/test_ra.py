from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

def test_ra():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled'])
        page = browser.new_page()
        Stealth().apply_stealth_sync(page)
        
        print("Acessando Reclame Aqui...")
        page.goto('https://www.reclameaqui.com.br/busca/?q=curso', wait_until='networkidle', timeout=30000)
        
        print('Title:', page.title())
        
        try:
            links = page.eval_on_selector_all('a', 'els => els.map(e => e.href)')
            complaints = [l for l in links if '/reclamacao/' in l]
            print('Links found:', len(complaints))
            if complaints:
                print('Example:', complaints[0])
        except Exception as e:
            print("Erro ao extrair links:", e)
            
        browser.close()

if __name__ == '__main__':
    test_ra()
