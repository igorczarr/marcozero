with open('scratch/carta_25_clean.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total length: {len(text)}")

mod1_pos = text.find("MÓDULO 1")
# Notice there might be a subtitle or repeated MÓDULO 1
mod1_trans = text.find("Página 01 — Transcrição")
if mod1_trans == -1:
    mod1_trans = text.find("MÓDULO 1  |  PÁGINA ORIGINAL 01")

mod2_pos = text.find("MÓDULO 2")
mod3_pos = text.find("MÓDULO 3")

print(f"Módulo 1 pos: {mod1_pos}")
print(f"Módulo 1 trans: {mod1_trans}")
print(f"Módulo 2 pos: {mod2_pos}")
print(f"Módulo 3 pos: {mod3_pos}")

# Check specific markers
mod2_title = text.find("MÓDULO 2\n\nEstudo e debriefing estratégico")
if mod2_title == -1:
    mod2_title = text.find("MÓDULO 2\nEstudo e debriefing estratégico")
if mod2_title == -1:
    mod2_title = text.find("Estudo e debriefing estratégico")

mod3_title = text.find("MÓDULO 3\n\nExtração e aplicação prática")
if mod3_title == -1:
    mod3_title = text.find("MÓDULO 3\nExtração e aplicação prática")
if mod3_title == -1:
    mod3_title = text.find("Extração e aplicação prática")

print(f"Mod 2 title pos: {mod2_title}")
print(f"Mod 3 title pos: {mod3_title}")

print("\n--- SAMPLE BEFORE MÓDULO 1 ---")
print(text[:mod1_pos])

print("\n--- SAMPLE MÓDULO 1 ---")
print(text[mod1_pos:mod1_pos+300])

print("\n--- SAMPLE MÓDULO 2 ---")
print(text[mod2_title:mod2_title+300])

print("\n--- SAMPLE MÓDULO 3 ---")
print(text[mod3_title:mod3_title+300])
