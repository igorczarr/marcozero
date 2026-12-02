import json

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    cat = json.load(f)

for idx, item in enumerate(cat):
    if "30. smpl_HoF_cw_42.pdf" in str(item) or "Carta #42" in item.get("title", ""):
        print(f"Index {idx}: id={item.get('id')}, title={item.get('title')}, keys={list(item.keys())[:10]}")
