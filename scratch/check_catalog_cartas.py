import json
import re

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"Total catalog items: {len(cat)}")

# Find all items where title or metadata mentions Carta or Letter
carta_items = {}
for i, it in enumerate(cat):
    title = it.get('title', '')
    desc = it.get('description', '')
    meta = it.get('metadata_json', {})
    if isinstance(meta, str):
        try: meta = json.loads(meta)
        except: meta = {}
        
    c_match = re.search(r'CARTA\s+(\d+)', title, re.IGNORECASE)
    if not c_match:
        c_match = re.search(r'CARTA\s+(\d+)', desc, re.IGNORECASE)
    if not c_match and meta:
        c_num = meta.get('letter_number')
        if c_num:
            c_match = True
            c_val = int(c_num)
    else:
        c_val = int(c_match.group(1)) if c_match else None
        
    if c_val is not None:
        if c_val not in carta_items:
            carta_items[c_val] = []
        carta_items[c_val].append((i, it.get('id'), it.get('item_type'), title))

print(f"Distinct Carta numbers found: {sorted(carta_items.keys())}")
for c_num in sorted(carta_items.keys()):
    items = carta_items[c_num]
    primary = [x for x in items if x[2] == 'letter' and not any(k in x[3].lower() for k in ['ganchos', 'carrossel', 'anúncio', 'arquitetura', 'linha editorial'])]
    print(f"Carta {c_num:2d}: {len(items)} items | Primary: {primary[0] if primary else 'None'}")
