with open('scratch/carta_22_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total raw text length: {len(text)}")
print("\nFirst 300 chars:")
print(text[:300])
print("\nLast 300 chars:")
print(text[-300:])

# Check sections
mod1_idx = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
mod2_idx = text.find("MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO")
mod3_idx = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")

print(f"\nMódulo 1 pos: {mod1_idx}")
print(f"Módulo 2 pos: {mod2_idx}")
print(f"Módulo 3 pos: {mod3_idx}")
