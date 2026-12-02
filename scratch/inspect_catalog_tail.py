import json

with open(r'output\swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Total catalog length: {len(catalog)}")
print("Last 5 items:")
for item in catalog[-5:]:
    print(f"ID: {item.get('id')} | Type: {item.get('item_type')} | Title: {item.get('title')}")
    print(f"  Parent: {item.get('parent_item_id')}")
