import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for i in range(6):
    it = cat[i]
    m3 = it.get('module_3_deliverables') or {}
    print(f"[{i}] {it.get('id')} - {it.get('title')}")
    print(f"    m3 keys: {list(m3.keys())}")
    print(f"    hook_variations: {len(it.get('hook_variations') or [])}")
    print(f"    framework_stages: {len(it.get('framework_stages') or [])}")
