import json

for path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(path)
    for idx, item in enumerate(data):
        title = item.get('title', '')
        if 'Wall Street' in title:
            print(f"  Index {idx}: {title} (source_file: {item.get('source_file')})")
