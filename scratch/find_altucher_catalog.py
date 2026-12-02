import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

for i, it in enumerate(items):
    title = it.get('title', '')
    source = it.get('metadata', {}).get('source_file') if it.get('metadata') else it.get('source_file')
    if it.get('id') == 3521 or 'Altucher' in title or (source and 'Altucher' in source):
        print(f"Match at index {i}: id={it.get('id')}, title={title[:60]}, source_file={source}")
