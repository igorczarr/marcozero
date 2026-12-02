import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for it in cat[:2]:
    print(f"ID: {it.get('id')}")
    print(f"Keys: {list(it.keys())}")
    print(f"study_text len: {len(it.get('study_text') or '')}")
    print(f"practical_implementation len: {len(it.get('practical_implementation') or '')}")
    print(f"body_text len: {len(it.get('body_text') or '')}")
    print(f"module3_deliverables: {bool(it.get('module3_deliverables'))}")
    print()
