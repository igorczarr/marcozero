import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/phillips_45_raw.txt', 'r', encoding='utf-8') as f:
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

print("Topic 20:", len(extract_section("20. Cinco variações de gancho", "21. Linhas argumentativas")))
print("Topic 22-24:", len(extract_section("22. Linha editorial", "25. Mecanismo de oferta")))
print("Topic 25-27:", len(extract_section("25. Mecanismo de oferta", "28. Template completo de anúncio")))
print("Topic 28-30:", len(extract_section("28. Template completo de anúncio", "31. Template de carrossel completo")))
print("Topic 31:", len(extract_section("31. Template de carrossel completo", "32. Aplicação completa")))
print("Topic 32:", len(extract_section("32. Aplicação completa", "33. Carrossel preenchido")))
print("Topic 33:", len(extract_section("33. Carrossel preenchido", "34. Aplicação completa")))
print("Topic 34:", len(extract_section("34. Aplicação completa", "35. Matriz de objeções")))
print("Topic 35:", len(extract_section("35. Matriz de objeções", "36. Funil de aquisição")))
print("Topic 36-40:", len(extract_section("36. Funil de aquisição", "41. Comparação com as cartas anteriores")))
