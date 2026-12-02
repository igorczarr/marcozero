import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/hsi_46_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Locate positions
pos_mod1 = text.find("MÓDULO 1 — TRANSCRIÇÃO INTEGRAL TRADUZIDA")
pos_mod2 = text.find("MÓDULO 2 — DEBRIEFING E ANÁLISE ESTRATÉGICA")
pos_mod3 = text.find("MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA")

print(f"pos_mod1: {pos_mod1}")
print(f"pos_mod2: {pos_mod2}")
print(f"pos_mod3: {pos_mod3}")

# Intro text
intro = text[:pos_mod1].strip()
print(f"Intro length: {len(intro)} chars")

# Modulo 1 text: from pos_mod1 to pos_mod2
# In between, there might be a separator like "33. smpl_HoF_cw_46.pdf" before Modulo 2
mod1_text = text[pos_mod1:pos_mod2].strip()
# If the end has "33. smpl_HoF_cw_46.pdf", let's check
if mod1_text.endswith("33. smpl_HoF_cw_46.pdf"):
    mod1_text = mod1_text[:-len("33. smpl_HoF_cw_46.pdf")].strip()

print(f"Modulo 1 length: {len(mod1_text)} chars")

# Modulo 2 text: from pos_mod2 to pos_mod3
mod2_text = text[pos_mod2:pos_mod3].strip()
print(f"Modulo 2 length: {len(mod2_text)} chars")

# Modulo 3 text: from pos_mod3 to end
mod3_text = text[pos_mod3:].strip()
# Remove user prompt tags if any at the end
if "</USER_REQUEST>" in mod3_text:
    mod3_text = mod3_text.replace("</USER_REQUEST>", "").strip()

print(f"Modulo 3 length: {len(mod3_text)} chars")

# Verify topics in Modulo 3 for derivatives
def extract_section(start_kw, end_kw):
    p1 = mod3_text.find(start_kw)
    if p1 == -1:
        return f"NOT FOUND: {start_kw}"
    if end_kw:
        p2 = mod3_text.find(end_kw, p1)
        if p2 == -1:
            return mod3_text[p1:].strip()
        return mod3_text[p1:p2].strip()
    return mod3_text[p1:].strip()

print("\nTesting section extraction for derivatives:")
t27 = extract_section("27. Cinco variações de gancho", "28. Linhas argumentativas")
print(f"Topic 27 length: {len(t27)} chars")

t29_31 = extract_section("29. Linha editorial", "32. Mecanismo de oferta")
print(f"Topic 29-31 length: {len(t29_31)} chars")

t32_34 = extract_section("32. Mecanismo de oferta", "35. Template completo de anúncio")
print(f"Topic 32-34 length: {len(t32_34)} chars")

t35_37 = extract_section("35. Template completo de anúncio", "38. Template de carrossel")
print(f"Topic 35-37 length: {len(t35_37)} chars")

t38 = extract_section("38. Template de carrossel", "39. Aplicação completa")
print(f"Topic 38 length: {len(t38)} chars")

t39_41 = extract_section("39. Aplicação completa", "42. Matriz de objeções")
print(f"Topic 39-41 length: {len(t39_41)} chars")

t42 = extract_section("42. Matriz de objeções", "43. Funil de aquisição")
print(f"Topic 42 length: {len(t42)} chars")

t43_47 = extract_section("43. Funil de aquisição", "48. O que devemos extrair")
print(f"Topic 43-47 length: {len(t43_47)} chars")
