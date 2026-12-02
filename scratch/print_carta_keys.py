import json

with open('scratch/carta_mapping.json', 'r', encoding='utf-8') as f:
    mapping = json.load(f)

for k, v in mapping.items():
    print(f"Key {k:2s}: item_id={v.get('item_id')} | study_id={v.get('study_id')} | carta_num={v.get('carta_num')} | estudo_num={v.get('estudo_num')} | item_title={v.get('item_title')}")
