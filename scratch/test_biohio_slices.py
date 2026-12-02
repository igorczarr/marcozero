import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/biohio_raw.txt", "r", encoding="utf-8") as f:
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

s12 = find_sec("12. Garantia de 365 dias")
s13 = find_sec("13. Oferta composta e ancoragem de preço")
s14 = find_sec("14. CTA e mecanismos de resposta")
s18 = find_sec("18. Cinco variações de gancho")
s19 = find_sec("19. Nove linhas argumentativas")
s20 = find_sec("20. Linha editorial")
s21 = find_sec("21. Calendário editorial")
s23 = find_sec("23. Arquitetura de oferta inspirada na Biohio")
s24 = find_sec("24. Template de anúncio longo")
s25 = find_sec("25. Template de anúncio curto")
s26 = find_sec("26. Template de carrossel de 12 páginas")
s27 = find_sec("27. Exemplo aplicado a um estúdio de branding")
s28 = find_sec("28. Exemplo aplicado a uma consultoria de organização financeira")
s29 = find_sec("29. Matriz de objeções")
s30 = find_sec("30. Sequência de relacionamento após a captura")
s31 = find_sec("31. Testes A/B")
s32 = find_sec("32. Plano de implementação em 10 etapas")
s33 = find_sec("33. Checklist final")
s34 = find_sec("34. Comparação com outras cartas")

# Slices for derivatives
# 1. Ganchos: Section 18 to 19
ganchos_body = text[s18:s19].strip()

# 2. Carrosséis: Section 26 + Section 27 (Carrossel branding)
carrossel_b_idx = text.find("Carrossel preenchido", s27)
ex_branding_carrossel = text[carrossel_b_idx:s28].strip() if carrossel_b_idx != -1 else ""
carrossel_body = (
    text[s26:s27].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 12 Lâminas)\n\n" +
    ex_branding_carrossel
)

# 3. Anúncios: Section 24 + 25 + Section 27 (Anúncio branding)
anuncio_b_idx = text.find("Anúncio preenchido", s27)
ex_branding_anuncio = text[anuncio_b_idx:carrossel_b_idx].strip() if anuncio_b_idx != -1 else ""
anuncio_body = (
    text[s24:s26].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Anúncio Longo)\n\n" +
    ex_branding_anuncio
)

# 4. Oferta: Section 12 & 13 + Section 23 + Section 28 (Consultoria Financeira) + Section 29 (Matriz de Objeções)
oferta_body = (
    "### Mecanismo Histórico de Oferta e Garantia (AWAI #42)\n\n" +
    text[s12:s14].strip() +
    "\n\n---\n\n" +
    text[s23:s24].strip() +
    "\n\n---\n\n" +
    text[s28:s30].strip()
)

# 5. Linha Editorial: Section 20 + 21 + Section 30 + 31 + 32 + 33
editorial_body = (
    text[s20:s23].strip() +
    "\n\n---\n\n### Sequência de Relacionamento, Testes A/B e Implementação\n\n" +
    text[s30:s34].strip()
)

print(f"Body text len: {len(body_text)}")
print(f"Study text len: {len(study_text)}")
print(f"Practical text len: {len(practical_text)}")
print(f"Ganchos len: {len(ganchos_body)}")
print(f"Carrosséis len: {len(carrossel_body)}")
print(f"Anúncios len: {len(anuncio_body)}")
print(f"Oferta len: {len(oferta_body)}")
print(f"Linha Editorial len: {len(editorial_body)}")
