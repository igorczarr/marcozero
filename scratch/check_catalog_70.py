import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

item70 = cat[-1]
print("ID:", item70.get('id'))
print("Title:", item70.get('title'))
print("full_text len:", len(item70.get('full_text') or ''))
print("module_3_deliverables keys:", list((item70.get('module_3_deliverables') or {}).keys()))
print("framework_stages len:", len(item70.get('framework_stages') or []))
print("hook_variations len:", len(item70.get('hook_variations') or []))
