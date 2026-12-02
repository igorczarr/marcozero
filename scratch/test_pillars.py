from modules.radar.feeds import build_profile
from modules.radar.scout import collect_scout

r = collect_scout(build_profile('consultoria financeira', None), force=True)
print("=== STATUS DOS 5 PILARES DA CENTRAL ===")
for p in r["pillars"]:
    print(f"[{p['id'].upper()}] {p['label']}: {p['count']} itens")
    if p["items"]:
        first = p["items"][0]
        print(f"   -> Top 1: {first['title'][:70]}... ({first['source']['name']})")
