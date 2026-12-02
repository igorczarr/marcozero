import json
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Total catalog items: {len(catalog)}")

# Find items matching 3427 or Carta 46
for i, item in enumerate(catalog):
    if item.get('id') == 3427 or '46' in str(item.get('title')) or 'cw_46' in str(item.get('metadata_json')):
        print(f"Catalog index {i}: ID={item.get('id')}, title={item.get('title')}, type={item.get('item_type')}")
        print("Keys:", list(item.keys()))
        print("Metadata:", item.get('metadata_json'))
