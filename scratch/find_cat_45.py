import json
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for idx, item in enumerate(cat):
    if item.get('id') == 3426 or 'cw_45' in str(item.get('source_file')) or 'Carta #45' in str(item.get('title')):
        print(f"Catalog index: {idx}")
        print(f"ID: {item.get('id')}")
        print(f"Title: {item.get('title')}")
        print(f"Source file: {item.get('source_file')}")
        break
