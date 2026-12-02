import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"Total catalog items: {len(cat)}")
for i, it in enumerate(cat):
    c_num = it.get('letter_number')
    st_num = it.get('study_number')
    author = it.get('author') or it.get('original_author')
    title = it.get('title')
    print(f"[{i:2d}] {title}")
