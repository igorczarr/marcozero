import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/carnegie_raw.txt", "r", encoding="utf-8") as f:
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

s20 = find_sec("20. Cinco ganchos estratégicos desenvolvidos")
s21 = find_sec("21. Dez linhas argumentativas")
s22 = find_sec("22. Linha editorial completa")
s23 = find_sec("23. Calendário editorial de seis semanas")
s24 = find_sec("24. Arquitetura da oferta original")
s25 = find_sec("25. Garantia e redução de risco")
s26 = find_sec("26. Template completo de anúncio longo")
s27 = find_sec("27. Anúncio curto para Meta Ads")
s28 = find_sec("28. Roteiro de anúncio em vídeo")
s29 = find_sec("29. Template de carrossel com 12 slides")
s30 = find_sec("30. Aplicação completa para um estúdio de branding")
s31 = find_sec("31. Carrossel preenchido para um estúdio de branding")
s32 = find_sec("32. Aplicação para uma consultoria empresarial")
s33 = find_sec("33. Aplicação por segmento")
s34 = find_sec("34. Matriz de objeções")
s35 = find_sec("35. Funil de aquisição")
s36 = find_sec("36. Sequência de relacionamento por e-mail")
s37 = find_sec("37. Testes A/B e mensuração")
s38 = find_sec("38. Plano de implementação em doze etapas")
s39 = find_sec("39. Checklist final")
s40 = find_sec("40. Os mecanismos que entram na biblioteca")

# 1. Ganchos (Section 20 to 21)
ganchos_body = text[s20:s21].strip()

# 2. Carrosséis (Section 29 + Section 31)
carrossel_body = (
    text[s29:s30].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 10 Lâminas)\n\n" +
    text[s31:s32].strip()
)

# 3. Anúncios (Section 26 to 29 + Section 30 + Section 32)
anuncio_body = (
    text[s26:s29].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B\n\n" +
    text[s30:s31].strip() +
    "\n\n---\n\n### Exemplo Prático Aplicado: Consultoria Empresarial\n\n" +
    text[s32:s33].strip()
)

# 4. Oferta (Section 24 & 25 + Section 33 & 34)
oferta_body = (
    text[s24:s26].strip() +
    "\n\n---\n\n### Aplicação por Segmento & Matriz de Objeções (Mecanismo Carnegie)\n\n" +
    text[s33:s35].strip()
)

# 5. Linha Editorial (Section 22 & 23 + Section 35 to 40)
editorial_body = (
    text[s22:s24].strip() +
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
