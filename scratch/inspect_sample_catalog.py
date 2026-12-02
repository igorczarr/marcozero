import json
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print("--- ITEM 23 (Placeholder Carta #46) ---")
print(json.dumps(catalog[23], ensure_ascii=False, indent=2)[:1000])

print("\n--- RECENT UPDATED LETTER: Dale Carnegie (#40) or Biohio (#42) ---")
# find Dale Carnegie (ID 3422) or Biohio (ID 3424)
for i, item in enumerate(catalog):
    if item.get('id') == 3422 or 'Dale Carnegie' in str(item.get('title')):
        print(f"Catalog index {i}:")
        print(json.dumps(item, ensure_ascii=False, indent=2)[:1500])
        break
