import json

with open('scratch/carta_mapping.json', 'r', encoding='utf-8') as f:
    mapping = json.load(f)
print(json.dumps(mapping, indent=2, ensure_ascii=False))
