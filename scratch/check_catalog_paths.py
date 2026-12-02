import json
import os

paths = [
    'frontend/public/data/swipefile_catalog.json',
    'output/swipefile_catalog.json',
    'output/catalog.json'
]
for p in paths:
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"{p}: {len(data)} items")
    else:
        print(f"{p}: NOT FOUND")
