import sys
sys.stdout.reconfigure(encoding='utf-8')
from modules.radar.feeds import build_profile
from modules.radar.scout import collect_scout

profile = build_profile('Marketing', 'marketing digital, branding, vendas')
r = collect_scout(profile, force=True)

print("=== TOTAL DE PILARES NA CENTRAL DE OPORTUNIDADES ===")
for p in r['pillars']:
    print(f"\n🏆 [{p['id'].upper()}] {p['label']} ({p['count']} itens)")
    for it in p['items'][:3]:
        dur = next((a['value'] for a in it['analytics'] if a['label'] == 'Duração'), 'N/A')
        views = next((a['value'] for a in it['analytics'] if a['label'] == 'Visualizações'), 'N/A')
        print(f"   -> [{it['format']}] {it['title']} (Dur: {dur} | Views: {views})")
