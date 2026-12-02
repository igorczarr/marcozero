with open('scratch/carta_22_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Length: {len(text)}")

mod1_pos = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL")
mod2_pos = text.find("MÓDULO 2 — ESTUDO E DEBRIEFING ESTRATÉGICO")
mod3_pos = text.find("MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO PRÁTICA")

print(f"Módulo 1 pos: {mod1_pos}")
print(f"Módulo 2 pos: {mod2_pos}")
print(f"Módulo 3 pos: {mod3_pos}")

print("\n--- SAMPLE BEFORE MÓDULO 1 ---")
print(text[:mod1_pos])

print("\n--- SAMPLE MÓDULO 1 START ---")
print(text[mod1_pos:mod1_pos+300])

print("\n--- SAMPLE MÓDULO 2 START ---")
print(text[mod2_pos:mod2_pos+300])

print("\n--- SAMPLE MÓDULO 3 START ---")
print(text[mod3_pos:mod3_pos+300])
