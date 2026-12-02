import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print("Index 130 current catalog object:")
print(f"ID: {items[130].get('id')}")
print(f"Title: {items[130].get('title')}")
print(f"Source file: {items[130].get('source_file')}")
print(f"Item type: {items[130].get('item_type')}")
