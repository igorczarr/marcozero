import time
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
import json

def test_tiktok_network():
    print("Iniciando depuração de rede do TikTok...")
    video_url = "https://www.tiktok.com/@vini.rubik/video/7513756003159100678"  # Video de teste
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, args=["--disable-blink-features=AutomationControlled"])
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        Stealth().apply_stealth_sync(page)

        def handle_response(response):
            try:
                # Logar qualquer request de api pra ver o que passa
                if "/api/" in response.url or "/graphql" in response.url or "comment" in response.url:
                    print(f"[REDE] Status: {response.status} | URL: {response.url[:120]}...")
                    if "comment" in response.url.lower():
                        try:
                            data = response.json()
                            print(f"       -> JSON interceptado com sucesso. Chaves: {list(data.keys())}")
                            if "comments" in data:
                                print(f"       -> Qtd comentarios encontrados no JSON: {len(data['comments'])}")
                        except Exception as e:
                            print(f"       -> Não foi possível parsear JSON: {e}")
            except Exception as e:
                pass

        page.on("response", handle_response)
        
        print(f"Navegando para {video_url}")
        page.goto(video_url, wait_until="domcontentloaded")
        
        print("Aguardando carregamento e forçando scroll...")
        for i in range(5):
            page.mouse.wheel(0, 1000)
            time.sleep(2)
            
        print("Tempo extra de espera...")
        time.sleep(5)
        browser.close()

if __name__ == "__main__":
    test_tiktok_network()
