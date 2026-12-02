import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(json.dumps(catalog[25], indent=2, ensure_ascii=False))
