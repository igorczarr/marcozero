import json

with open('scratch/audit_studies.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total audited studies: {len(data)}\n")

issues = []
clean = []

for item in data:
    s_id = item['study_id']
    title = item['study_title']
    li_title = item['item_title']
    s_len = item['study_len']
    p_len = item['practical_len']
    b_len = item['body_len']
    m1 = item['m1_marker']
    m2 = item['m2_marker']
    m3 = item['m3_marker']
    
    reasons = []
    if b_len < 3000:
        reasons.append(f"Módulo 1 / Body text muito curto ({b_len} chars)")
    if not m1:
        reasons.append("Não contém marcador explícito 'MÓDULO 1'")
    if s_len < 2000:
        reasons.append(f"Módulo 2 / Study text muito curto ({s_len} chars)")
    if not m2:
        reasons.append("Não contém marcador explícito 'MÓDULO 2'")
    if p_len < 2000:
        reasons.append(f"Módulo 3 / Practical muito curto ({p_len} chars)")
    if not m3:
        reasons.append("Não contém marcador explícito 'MÓDULO 3'")
        
    if reasons:
        issues.append({
            "study_id": s_id,
            "item_id": item['item_id'],
            "study_title": title,
            "item_title": li_title,
            "body_len": b_len,
            "study_len": s_len,
            "practical_len": p_len,
            "reasons": reasons
        })
    else:
        clean.append(item)

print(f"Studies conforming to standard (all 3 markers and substantial lengths): {len(clean)}")
print(f"Studies with deviations/potential issues: {len(issues)}\n")

print("=== DEVIATIONS FOUND ===")
for iss in issues:
    print(f"\n[Study ID {iss['study_id']} / Item ID {iss['item_id']}]")
    print(f"  Title: {iss['study_title']}")
    print(f"  Item Title: {iss['item_title']}")
    print(f"  Lengths: M1={iss['body_len']} chars | M2={iss['study_len']} chars | M3={iss['practical_len']} chars")
    print(f"  Issues:")
    for r in iss['reasons']:
        print(f"    - {r}")
