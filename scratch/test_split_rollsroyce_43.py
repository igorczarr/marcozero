import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/rollsroyce_43_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

pos_mod3 = text.find("MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA")
mod3_text = text[pos_mod3:]

def extract_section(start_kw, end_kw=None):
    p1 = mod3_text.find(start_kw)
    if p1 == -1:
        return f"NOT FOUND: {start_kw}"
    if end_kw:
        p2 = mod3_text.find(end_kw, p1)
        if p2 == -1:
            return f"END NOT FOUND: {end_kw}"
        return mod3_text[p1:p2].strip()
    return mod3_text[p1:].strip()

print("Topic 25:", len(extract_section("25. Cinco variações de gancho", "26. Linhas argumentativas")))
print("Topic 26-29:", len(extract_section("26. Linhas argumentativas", "30. Mecanismo de oferta")))
print("Topic 30-31:", len(extract_section("30. Mecanismo de oferta", "32. Template completo de anúncio")))
print("Topic 32-33:", len(extract_section("32. Template completo de anúncio", "34. Template de carrossel completo")))
print("Topic 34:", len(extract_section("34. Template de carrossel completo", "35. Aplicação completa")))
print("Topic 35:", len(extract_section("35. Aplicação completa", "36. Aplicação completa")))
print("Topic 36:", len(extract_section("36. Aplicação completa", "37. Como adaptar a estrutura")))
print("Topic 37-38:", len(extract_section("37. Como adaptar a estrutura", "39. Biblioteca de evidências")))
print("Topic 39:", len(extract_section("39. Biblioteca de evidências", "40. Testes A/B")))
print("Topic 40-42:", len(extract_section("40. Testes A/B", "43. O que devemos extrair")))
