import json

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for it in cat[:6]:
    print(f"[{it.get('id')}] {it.get('title')}")
    print(f"  study_id: {it.get('study_id')} | letter_number: {it.get('letter_number')} | carta_number: {it.get('carta_number')}")
    print(f"  big_idea: {it.get('big_idea')[:80]}...")
    print(f"  key_lessons count: {len(it.get('key_lessons') or [])}")
    print(f"  actionable_steps count: {len(it.get('actionable_steps') or [])}")
    print(f"  full_text len: {len(it.get('full_text') or '')}")
    print()
