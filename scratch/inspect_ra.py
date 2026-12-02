import json

with open('output/MASSIVE_dossie_bruto_design_socialmedia_b2b.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

ra = data.get('reclame_aqui_complaints', [])
print(f"Total Reclame Aqui entries: {len(ra)}")
print("="*60)
for idx, item in enumerate(ra, 1):
    source = item.get("source")
    url = item.get("url")
    text = item.get("text")
    print(f"[{idx}] {source}")
    print(f"URL: {url}")
    print(f"Text: {text}")
    print("-" * 60)
