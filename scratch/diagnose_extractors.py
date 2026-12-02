"""
scratch/diagnose_extractors.py — Diagnosis script for all 5 platform extractors
"""
import sys, os, time, json
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from modules.persona_engine.extractors.youtube_extractor import YouTubeExtractor
from modules.persona_engine.extractors.reddit_extractor import RedditExtractor
from modules.persona_engine.extractors.instagram_extractor import InstagramExtractor
from modules.persona_engine.extractors.tiktok_extractor import TikTokExtractor
from modules.persona_engine.extractors.x_extractor import XExtractor

keywords = ["marketing digital", "vendas", "copywriting", "tráfego pago"]

print("="*60)
print("🔍 DIAGNÓSTICO DETALHADO DOS 5 EXTRATORES (BUSCA DE GARGALOS)")
print("="*60)

# 1. TEST YOUTUBE
print("\n--- [1/5] DIAGNÓSTICO YOUTUBE ---")
try:
    yt = YouTubeExtractor()
    yt_res = yt.extract(keywords=keywords[:2], limit=300)
    print(f"✅ YouTube extraiu: {len(yt_res)} comentários")
except Exception as e:
    print(f"❌ YouTube erro: {e}")

# 2. TEST REDDIT
print("\n--- [2/5] DIAGNÓSTICO REDDIT ---")
try:
    rd = RedditExtractor()
    rd_res = rd.extract(keywords=keywords, limit=200)
    print(f"✅ Reddit extraiu: {len(rd_res)} comentários")
except Exception as e:
    print(f"❌ Reddit erro: {e}")

# 3. TEST INSTAGRAM
print("\n--- [3/5] DIAGNÓSTICO INSTAGRAM ---")
try:
    ig = InstagramExtractor()
    ig_res = ig.extract(keywords=keywords[:2], targets=["#marketingdigital"], limit=100)
    print(f"✅ Instagram extraiu: {len(ig_res)} comentários")
except Exception as e:
    print(f"❌ Instagram erro: {e}")

# 4. TEST TIKTOK
print("\n--- [4/5] DIAGNÓSTICO TIKTOK ---")
try:
    tk = TikTokExtractor()
    tk_res = tk.extract(keywords=keywords[:2], limit=100)
    print(f"✅ TikTok extraiu: {len(tk_res)} comentários")
except Exception as e:
    print(f"❌ TikTok erro: {e}")

# 5. TEST X
print("\n--- [5/5] DIAGNÓSTICO X ---")
try:
    x_ext = XExtractor()
    x_res = x_ext.extract(keywords=keywords[:2], limit=100)
    print(f"✅ X extraiu: {len(x_res)} comentários")
except Exception as e:
    print(f"❌ X erro: {e}")

print("\n" + "="*60)
print("🏁 DIAGNÓSTICO CONCLUÍDO")
print("="*60)
