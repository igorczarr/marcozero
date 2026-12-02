with open('scratch/carta_42_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

m1_idx = text.find('MÓDULO 1 — TRANSCRIÇÃO INTEGRAL')
m2_idx = text.find('MÓDULO 2 — DEBRIEFING ESTRATÉGICO')
m3_idx = text.find('MÓDULO 3 — GANCHOS, TEMPLATES E APLICAÇÃO')
if m3_idx == -1:
    m3_idx = text.find('MÓDULO 3 —')
fc_idx = text.find('Ficha de catalogação')
# Note: Ficha de catalogação appears in Header and at the end of Módulo 3. Let's find the last one:
last_fc_idx = text.rfind('Ficha de catalogação')

print("Módulo 1 idx:", m1_idx)
print("Módulo 2 idx:", m2_idx)
print("Módulo 3 idx:", m3_idx)
print("Last Ficha idx:", last_fc_idx)

header = text[:m1_idx].strip()
m1_text = text[m1_idx:m2_idx].strip()
m2_text = text[m2_idx:m3_idx].strip()
m3_text = text[m3_idx:].strip()

print(f"Header: {len(header)} chars")
print(f"Módulo 1: {len(m1_text)} chars")
print(f"Módulo 2: {len(m2_text)} chars")
print(f"Módulo 3: {len(m3_text)} chars")

print("\n--- Header preview ---")
print(header[:300])

print("\n--- Módulo 1 preview ---")
print(m1_text[:300])

print("\n--- Módulo 2 preview ---")
print(m2_text[:300])

print("\n--- Módulo 3 preview ---")
print(m3_text[:300])
