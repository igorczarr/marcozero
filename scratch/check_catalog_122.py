import json

for p in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(p, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"{p}: total items = {len(data)}")
    item_122 = data[122]
    print(f"  Index 122: id={item_122.get('id')}, title={item_122.get('title')}, item_type={item_122.get('item_type')}, has_study={item_122.get('has_study')}")
