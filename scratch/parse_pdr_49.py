import sys
import re

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/pdr_49_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Strip user request wrapper if present
if "</USER_REQUEST>" in text:
    text = text.replace("</USER_REQUEST>", "").strip()
if "<USER_REQUEST>" in text:
    pos_req = text.find("BOB BLY'S PHYSICIANS' DESK REFERENCE LETTER #49")
    if pos_req != -1:
        text = text[pos_req:].strip()

print(f"Total cleaned length: {len(text)} characters")

pos_mod1 = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL TRADUZIDA")
pos_mod2 = text.find("MÓDULO 2 — DEBRIEFING E ANÁLISE ESTRATÉGICA")
pos_mod3 = text.find("MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA")

print(f"pos_mod1: {pos_mod1}")
print(f"pos_mod2: {pos_mod2}")
print(f"pos_mod3: {pos_mod3}")

intro_text = text[:pos_mod1].strip()
mod1_text = text[pos_mod1:pos_mod2].strip()
if mod1_text.endswith("36. smpl_HoF_cw_49.pdf"):
    mod1_text = mod1_text[:-len("36. smpl_HoF_cw_49.pdf")].strip()

mod2_text = text[pos_mod2:pos_mod3].strip()
mod3_text = text[pos_mod3:].strip()

print(f"Intro length: {len(intro_text)} chars")
print(f"Módulo 1 length: {len(mod1_text)} chars")
print(f"Módulo 2 length: {len(mod2_text)} chars")
print(f"Módulo 3 length: {len(mod3_text)} chars")

# Check topics in Modulo 3
print("\n--- Topics in Modulo 3 ---")
topics = re.findall(r'(?:^|\n)(\d+\.\s+[^\n]+)', mod3_text)
for t in topics:
    print(t)
