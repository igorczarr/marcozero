import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

for idx, it in enumerate(catalog):
    t = it.get('title', '')
    src = it.get('source_file', '')
    if 'patrimônio de uma vida' in t.lower() or 'patrimonio de uma vida' in t.lower() or 'seu patrimônio' in t.lower() or 'seu patrimonio' in t.lower():
        print(f"Matched in catalog at index {idx}: ID={it.get('id')}, Title='{t}', Source='{src}'")
