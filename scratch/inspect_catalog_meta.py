import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for i, it in enumerate(cat):
    print(f"[{i:2d}] id={it.get('id')} | study={it.get('study_number')} | letter={it.get('letter_number')} | co={it.get('company')} | title={it.get('title')}")
