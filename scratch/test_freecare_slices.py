import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/freecare_raw.txt", "r", encoding="utf-8") as f:
    text = f.read()

m1_idx = text.find("MÓDULO 1")
m2_idx = text.find("MÓDULO 2")
m3_idx = text.find("MÓDULO 3")

body_text = text[:m2_idx].strip()
study_text = text[m2_idx:m3_idx].strip()
practical_text = text[m3_idx:].strip()

def find_sec(s):
    pos = text.find(s)
    if pos == -1:
        print(f"FAILED to find {s}")
    return pos

s10 = find_sec("10. Garantia incondicional")
s13 = find_sec("13. Fotografia e legenda")
s22 = find_sec("22. Cinco ganchos desenvolvidos")
s23 = find_sec("23. Nove linhas argumentativas")
s24 = find_sec("24. Linha editorial")
s25 = find_sec("25. Calendário editorial de quatro semanas")
s26 = find_sec("26. Arquitetura de oferta")
s27 = find_sec("27. Mecanismo de garantia")
s28 = find_sec("28. Template de anúncio longo")
s29 = find_sec("29. Template de anúncio curto")
s30 = find_sec("30. Template de carrossel")
s31 = find_sec("31. Direção de arte para o carrossel")
s32 = find_sec("32. Exemplo preenchido — aplicação para um estúdio de branding")
s33 = find_sec("33. Aplicação para uma clínica")
s34 = find_sec("34. Matriz de objeções")
s35 = find_sec("35. Funil de aquisição")
s36 = find_sec("36. Sequência de relacionamento")
s37 = find_sec("37. Testes A/B")
s38 = find_sec("38. Dez erros")
s39 = find_sec("39. Checklist de implementação")
s40 = find_sec("40. Ficha de estudo")

# 1. Ganchos (Section 22 to 23)
ganchos_body = text[s22:s23].strip()

# 2. Carrosséis (Section 30 to 32 + Section 32 Carrossel preenchido)
carrossel_b_idx = text.find("Carrossel preenchido", s32)
ex_branding_carrossel = text[carrossel_b_idx:s33].strip() if carrossel_b_idx != -1 else ""
carrossel_body = (
    text[s30:s32].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 12 Lâminas)\n\n" +
    ex_branding_carrossel
)

# 3. Anúncios (Section 28 to 30 + Section 32 Anúncio preenchido)
anuncio_b_idx = text.find("Anúncio", s32)
ex_branding_anuncio = text[anuncio_b_idx:carrossel_b_idx].strip() if anuncio_b_idx != -1 else ""
anuncio_body = (
    text[s28:s30].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Anúncio Longo)\n\n" +
    ex_branding_anuncio
)

# 4. Oferta (Histórico Section 10-12 + Section 26 & 27 + Section 33 & 34)
oferta_body = (
    "### Mecanismo Histórico de Oferta, Garantia e Ancoragem (AWAI #41)\n\n" +
    text[s10:s13].strip() +
    "\n\n---\n\n" +
    text[s26:s28].strip() +
    "\n\n---\n\n" +
    text[s33:s35].strip()
)

# 5. Linha Editorial (Section 24 & 25 + Section 35 to 40)
editorial_body = (
    text[s24:s26].strip() +
    "\n\n---\n\n### Funil de Aquisição, Sequência de Relacionamento e Testes A/B\n\n" +
    text[s35:s40].strip()
)

print(f"Body text len: {len(body_text)}")
print(f"Study text len: {len(study_text)}")
print(f"Practical text len: {len(practical_text)}")
print(f"Ganchos len: {len(ganchos_body)}")
print(f"Carrosséis len: {len(carrossel_body)}")
print(f"Anúncios len: {len(anuncio_body)}")
print(f"Oferta len: {len(oferta_body)}")
print(f"Linha Editorial len: {len(editorial_body)}")
