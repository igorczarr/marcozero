import json
import os

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print("Type of cat:", type(cat))
print("Len of cat:", len(cat))
if len(cat) > 0:
    print("Keys of item 0:", cat[0].keys())
    print("Item 0 title:", cat[0].get('title'))
    print("Item -1 title:", cat[-1].get('title'), "id:", cat[-1].get('id'))
