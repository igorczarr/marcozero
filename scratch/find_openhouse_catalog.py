import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

for i, it in enumerate(items):
    title = it.get('title', '')
    if 'Open House' in title or it.get('id') == 3522:
        print(f"Match at index {i}: id={it.get('id')}, title={title[:60]}, source_file={it.get('metadata', {}).get('source_file')}")
