import json

with open(r'output\swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print("Item at 74:")
print(f"ID: {cat[74].get('id')}, title: {cat[74].get('title')}, src: {cat[74].get('source_file')}")

print("\nItem at 128:")
print(f"ID: {cat[128].get('id')}, title: {cat[128].get('title')}, src: {cat[128].get('source_file')}")
