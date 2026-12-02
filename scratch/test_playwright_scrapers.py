import sys, os
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from modules.persona_engine.extractors.instagram_extractor import InstagramExtractor
from modules.persona_engine.extractors.tiktok_extractor import TikTokExtractor
from modules.persona_engine.extractors.x_extractor import XExtractor

def test_instagram():
    print("\n--- Testando Instagram Scraper ---")
    extractor = InstagramExtractor()
    comments = extractor.extract(keywords=["marketingdigital"], limit=10)
    for c in comments[:3]:
        print(f"[{c['author']}] {c['text'][:100]}...")
    print(f"Total: {len(comments)}")

def test_tiktok():
    print("\n--- Testando TikTok Scraper ---")
    extractor = TikTokExtractor()
    comments = extractor.extract(keywords=["marketing digital"], limit=10)
    for c in comments[:3]:
        print(f"[{c['author']}] {c['text'][:100]}...")
    print(f"Total: {len(comments)}")

def test_x():
    print("\n--- Testando X Scraper ---")
    extractor = XExtractor()
    comments = extractor.extract(keywords=["marketing digital"], limit=10)
    for c in comments[:3]:
        print(f"[{c['author']}] {c['text'][:100]}...")
    print(f"Total: {len(comments)}")

if __name__ == "__main__":
    print("Iniciando testes dos scrapers Playwright zero-cost...")
    test_tiktok()
    # test_x() # Opcional: remover comentario para testar login completo
    # test_instagram() # Opcional: remover comentario para testar login completo
