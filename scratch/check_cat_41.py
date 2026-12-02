import json

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    cat = json.load(f)

for idx, item in enumerate(cat):
    if item.get("id") == 3423 or item.get("title") == "AWAI Hall of Fame Carta #41":
        print(f"Index {idx}: id={item.get('id')}, title={item.get('title')}, source_file={item.get('source_file')}")
