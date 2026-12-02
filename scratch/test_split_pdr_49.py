import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/pdr_49_raw.txt', 'r', encoding='utf-8') as f:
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

print("Topic 22:", len(extract_section("22. Cinco variações de gancho", "23. Linhas argumentativas")))
print("Topic 23-26:", len(extract_section("23. Linhas argumentativas", "27. Mecanismo de oferta")))
print("Topic 27-28:", len(extract_section("27. Mecanismo de oferta", "29. Template completo de Snap Pack")))
print("Topic 29-30:", len(extract_section("29. Template completo de Snap Pack", "31. Aplicação completa")))
print("Topic 31-32:", len(extract_section("31. Aplicação completa", "33. Aplicação por segmento")))
print("Topic 33-34:", len(extract_section("33. Aplicação por segmento", "35. Funil de aquisição")))
print("Topic 35-36:", len(extract_section("35. Funil de aquisição", "37. Template completo de anúncio")))
print("Topic 37-38:", len(extract_section("37. Template completo de anúncio", "39. Template de carrossel completo")))
print("Topic 39:", len(extract_section("39. Template de carrossel completo", "40. Testes A/B")))
print("Topic 40-42:", len(extract_section("40. Testes A/B", "43. Comparação com as cartas anteriores")))
