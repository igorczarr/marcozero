import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open("scratch/biohio_raw.txt", "r", encoding="utf-8") as f:
    text = f.read()

m1_idx = text.find("MÓDULO 1")
m2_idx = text.find("MÓDULO 2")
m3_idx = text.find("MÓDULO 3")

print(f"Total length: {len(text)}")
print(f"Módulo 1 idx: {m1_idx}")
print(f"Módulo 2 idx: {m2_idx}")
print(f"Módulo 3 idx: {m3_idx}")

if m1_idx != -1 and m2_idx != -1 and m3_idx != -1:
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
    "17. Big Idea",
    "18. Cinco variações de gancho",
    "19. Nove linhas argumentativas",
    "20. Linha editorial",
    "21. Calendário editorial",
    "23. Arquitetura de oferta",
    "24. Template de anúncio longo",
    "25. Template de anúncio curto",
    "26. Template de carrossel",
    "27. Exemplo aplicado a um estúdio de branding",
    "28. Exemplo aplicado a uma consultoria de organização financeira",
    "29. Matriz de objeções",
    "30. Sequência de relacionamento",
    "31. Testes A/B",
    "32. Plano de implementação",
    "33. Checklist final",
    "34. Comparação com outras cartas",
    "35. Os principais aprendizados",
    "36. Conclusão",
    "FICHA DE ESTUDO"
]:
    pos = text.find(sec)
    print(f"  Sec '{sec}': pos={pos}")
