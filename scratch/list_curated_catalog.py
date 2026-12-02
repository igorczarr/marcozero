import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"Total curated items in catalog: {len(cat)}\n")

for i, it in enumerate(cat):
    sid = it.get('study_id')
    snum = it.get('study_number')
    lnum = it.get('letter_number')
    dbid = it.get('db_id')
    title = it.get('title')
    print(f"[{i:2d}] DB_ID:{str(dbid):<8} | Study_ID:{str(sid):<3} | Estudo:{str(snum):<3} | Carta:{str(lnum):<3} | {title}")
