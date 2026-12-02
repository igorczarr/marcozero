import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print("First 35 items in catalog:")
for i, item in enumerate(catalog[:35]):
    print(f"[{i}] id={item.get('id')}, title={item.get('title')[:60]}")
