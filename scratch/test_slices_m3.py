import os
import json

with open("scratch/verbal_advantage_m3_user_prompt.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Strip outer tags
if "<USER_REQUEST>" in text:
    text = text.split("<USER_REQUEST>")[1]
if "</USER_REQUEST>" in text:
    text = text.split("</USER_REQUEST>")[0]

text = text.strip()
if text.startswith("Adicione isto:"):
    text = text[len("Adicione isto:"):].strip()

# Let's verify slices
def find_sec(s):
    pos = text.find(s)
    if pos == -1:
        print(f"FAILED to find {s}")
    return pos

s26 = find_sec("# 26. Mecanismo de oferta")
s27 = find_sec("# 27. Arquitetura de uma oferta atual")
s28 = find_sec("# 28. Cinco variações de gancho")
s29 = find_sec("# 29. Dez linhas argumentativas")
s30 = find_sec("# 30. Linha editorial")
s31 = find_sec("# 31. Calendário editorial")
s32 = find_sec("# 32. Arquitetura da oferta original")
s33 = find_sec("# 33. Garantia e redução de risco")
s34 = find_sec("# 34. Oferta composta")
s35 = find_sec("# 35. Template de anúncio longo")
s38 = find_sec("# 38. Template de carrossel com 12 páginas")
s39 = find_sec("# 39. Exemplo preenchido para um estúdio de branding")
s40 = find_sec("# 40. Exemplo preenchido para uma consultoria de comunicação profissional")
s41 = find_sec("# 41. Matriz de objeções e respostas")
s42 = find_sec("# 42. Sequência de relacionamento após a solicitação de material")
s44 = find_sec("# 44. Plano de teste e mensuração")
s45 = find_sec("# 45. Adaptação por modelo de negócio")
s47 = find_sec("# 47. Checklist de implementação completa")
s49 = find_sec("# 49. Referência e limites documentais")

print(f"Total practical implementation length: {len(text)}")

# Ganchos: Section 28 to 29
ganchos_body = text[s28:s29].strip()
print(f"Ganchos len: {len(ganchos_body)}")

# Carrosséis: Section 38 template + 39.9 carrossel branding
s39_9 = text.find("## 39.9. Carrossel preenchido")
carrossel_body = text[s38:s39].strip() + "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 10 Lâminas)\n\n" + text[s39_9:s40].strip()
print(f"Carrossel len: {len(carrossel_body)}")

# Anúncios: Section 35 to 38 + 39.7 + 40
s39_7 = text.find("## 39.7. Anúncio preenchido")
anuncio_body = (
    text[s35:s38].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B\n\n" + text[s39_7:s39_9].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Consultoria de Comunicação Profissional\n\n" + text[s40:s41].strip()
)
print(f"Anúncios len: {len(anuncio_body)}")

# Oferta: Section 26 to 28 + Section 32 to 35 + Section 41 (Objeções)
oferta_body = (
    text[s26:s28].strip() +
    "\n\n---\n\n" + text[s32:s35].strip() +
    "\n\n---\n\n" + text[s41:s42].strip()
)
print(f"Oferta len: {len(oferta_body)}")

# Linha Editorial: Section 29 to 32 + Section 42 to 45 + Section 47 & 48
s48 = find_sec("# 48. Síntese operacional")
editorial_body = (
    text[s29:s32].strip() +
    "\n\n---\n\n### Sequência de Relacionamento, Acompanhamento Comercial e Mensuração\n\n" + text[s42:s45].strip() +
    "\n\n---\n\n" + text[s47:s49].strip()
)
print(f"Linha Editorial len: {len(editorial_body)}")
