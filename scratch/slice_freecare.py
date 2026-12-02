import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/freecare_raw.txt", "r", encoding="utf-8") as f:
    text = f.read()

m1_idx = text.find("MÓDULO 1")
m2_idx = text.find("MÓDULO 2")
m3_idx = text.find("MÓDULO 3")

print(f"Total length: {len(text)}")
print(f"Módulo 1 idx: {m1_idx}")
print(f"Módulo 2 idx: {m2_idx}")
print(f"Módulo 3 idx: {m3_idx}")

preface = text[:m1_idx].strip()
m1_text = text[m1_idx:m2_idx].strip()
m2_text = text[m2_idx:m3_idx].strip()
m3_text = text[m3_idx:].strip()

print(f"Preface length: {len(preface)}")
print(f"Módulo 1 length: {len(m1_text)}")
print(f"Módulo 2 length: {len(m2_text)}")
print(f"Módulo 3 length: {len(m3_text)}")

# Check key sections in Módulo 3
for sec in [
    "21. Big Idea",
    "22. Cinco ganchos desenvolvidos",
    "23. Nove linhas argumentativas",
    "24. Linha editorial",
    "25. Calendário editorial de quatro semanas",
    "26. Arquitetura de oferta",
    "27. Mecanismo de garantia",
    "28. Template de anúncio longo",
    "29. Template de anúncio curto",
    "30. Template de carrossel",
    "31. Direção de arte para o carrossel",
    "32. Exemplo preenchido — aplicação para um estúdio de branding",
    "33. Aplicação para uma clínica",
    "34. Matriz de objeções",
    "35. Funil de aquisição",
    "36. Sequência de relacionamento",
    "37. Testes A/B",
    "38. Dez erros",
    "39. Checklist de implementação",
    "40. Ficha de estudo",
    "41. Comparação com as cartas anteriores",
    "42. Conclusão estratégica",
    "REFERÊNCIA DOCUMENTAL E LIMITES"
]:
    pos = text.find(sec)
    print(f"  Sec '{sec}': pos={pos}")
