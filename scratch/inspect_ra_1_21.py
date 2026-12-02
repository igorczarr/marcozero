import json

with open('output/MASSIVE_dossie_bruto_design_socialmedia_b2b.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

ra = data.get('reclame_aqui_complaints', [])
for idx in range(0, 21):
    if idx < len(ra):
        item = ra[idx]
        print(f"[{idx+1}] {item.get('source')}")
        print(f"URL: {item.get('url')}")
        print(f"Text: {item.get('text')}")
        print("-" * 60)
