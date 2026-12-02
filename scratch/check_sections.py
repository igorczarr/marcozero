import re

with open(r'scratch\convite_sociedade_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_match = re.search(r'PARTE 1 — O CONVITE', text)
m2_match = re.search(r'MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO', text)
m3_match = re.search(r'MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA', text)
end_match = re.search(r'Carta 15 concluída', text)

print(f"M1 starts at: {m1_match.start() if m1_match else None}")
print(f"M2 starts at: {m2_match.start() if m2_match else None}")
print(f"M3 starts at: {m3_match.start() if m3_match else None}")
print(f"End summary starts at: {end_match.start() if end_match else None}")

# Inspect M2 headers
m2_text = text[m2_match.start():m3_match.start()]
m2_headers = re.findall(r'(\d+\.\s+[^\n]+)', m2_text)
print(f"\nM2 Headers count: {len(m2_headers)}")
for h in m2_headers:
    print("  ", h[:70])

# Inspect M3 headers
m3_text = text[m3_match.start():end_match.start() if end_match else len(text)]
m3_headers = re.findall(r'(\d+\.\s+[^\n]+)', m3_text)
print(f"\nM3 Headers count: {len(m3_headers)}")
for h in m3_headers:
    print("  ", h[:70])
