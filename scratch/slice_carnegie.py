import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/carnegie_raw.txt", "r", encoding="utf-8") as f:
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
    "19. Big Idea",
    "20. Cinco ganchos estratégicos desenvolvidos",
    "21. Dez linhas argumentativas",
    "22. Linha editorial completa",
    "23. Calendário editorial de seis semanas",
    "24. Arquitetura da oferta original",
    "25. Garantia e redução de risco",
    "26. Template completo de anúncio longo",
    "27. Anúncio curto para Meta Ads",
    "28. Roteiro de anúncio em vídeo",
    "29. Template de carrossel com 12 slides",
    "30. Aplicação completa para um estúdio de branding",
    "31. Carrossel preenchido para um estúdio de branding",
    "32. Aplicação para uma consultoria empresarial",
    "33. Aplicação por segmento",
    "34. Matriz de objeções",
    "35. Funil de aquisição",
    "36. Sequência de relacionamento por e-mail",
    "37. Testes A/B e mensuração",
    "38. Plano de implementação em doze etapas",
    "39. Checklist final",
    "40. Os mecanismos que entram na biblioteca",
    "41. Comparação com outras cartas estudadas",
    "42. Ficha histórica",
    "43. Conclusão do estudo",
    "44. Referência documental e limites"
]:
    pos = text.find(sec)
    print(f"  Sec '{sec}': pos={pos}")
