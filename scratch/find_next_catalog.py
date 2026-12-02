import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

idx = -1
for i, item in enumerate(items):
    if item.get('id') == 3524:
        idx = i
        break

print(f"Found 3524 at index: {idx}")
for offset in range(max(0, idx - 2), min(len(items), idx + 8)):
    it = items[offset]
    meta = it.get('metadata') or {}
    source = meta.get('source_file', '')
    print(f"Index {offset}: ID {it.get('id')} - {it.get('title')[:60]} | Source: {source}")
