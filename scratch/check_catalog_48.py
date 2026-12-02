import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Catalog length: {len(catalog)}")
for i, item in enumerate(catalog):
    if item.get('id') == 3428:
        print(f"Found id 3428 at index {i}:")
        print(f"  Title: {item.get('title')}")
        print(f"  Author: {item.get('author')}")
        print(f"  Source: {item.get('source_file')}")
        print(f"  Type: {item.get('item_type')}")
        break
