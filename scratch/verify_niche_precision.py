import sys
sys.stdout.reconfigure(encoding="utf-8")
from modules.radar.feeds import build_profile
from modules.radar.scout import collect_scout

profile = build_profile("Marketing", "marketing digital, branding, posicionamento, vendas, instagram")
r = collect_scout(profile, force=True)

print("==================================================================")
print(f"SCOUT DIRECIONADO PARA O NICHO: {profile['niche'].upper()}")
print("==================================================================")

for p in r["pillars"]:
    print(f"\n📌 PILAR: {p['label'].upper()} ({p['count']} itens)")
    for i, it in enumerate(p["items"], 1):
        print(f"  {i}. [{it['format']}] {it['title']}")
        print(f"     Fonte: {it['source']['name']} | Aderência: {it['fit']}%")
        if it['analytics']:
            an_str = " | ".join(f"{a['label']}: {a['value']}" for a in it['analytics'])
            print(f"     Analytics: {an_str}")
