import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print(f"Total catalog items: {len(items)}")

found = []
for i, it in enumerate(items):
    title = it.get('title', '')
    desc = it.get('description', '')
    text_to_search = f"{title} {desc}".lower()
    keywords = ['contrarian', 'sérgio oba', 'sergio oba', 'serious trader', 'essa tática simples', 'tática simples']
    if any(k in text_to_search for k in keywords):
        found.append((i, it.get('id'), title))

print(f"Found {len(found)} matching items:")
for idx, item_id, title in found:
    print(f"  Index {idx}: ID={item_id} | Title={title}")

# Also check max ID in catalog and in DB
max_id = max((it.get('id') or 0) for it in items)
print(f"Max ID in catalog: {max_id}")
