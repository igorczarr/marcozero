import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for it in cat:
    if it.get('id') == 'db-3556':
        for k, v in it.items():
            if isinstance(v, str):
                print(f"{k}: str len={len(v)} preview={v[:60]}...")
            elif isinstance(v, (list, dict)):
                print(f"{k}: {type(v).__name__} len={len(v)}")
            else:
                print(f"{k}: {v}")
