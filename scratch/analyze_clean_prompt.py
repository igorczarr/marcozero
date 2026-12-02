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

print(f"Cleaned prompt text length: {len(text)} chars")

# Check sections in cleaned prompt
for sec in [
    "Nota de método",
    "19. A arquitetura central",
    "20. Análise profunda",
    "28. Cinco variações de gancho",
    "29. Dez linhas argumentativas",
    "30. Linha editorial",
    "31. Calendário editorial",
    "35. Template de anúncio longo",
    "38. Template de carrossel",
    "39. Exemplo preenchido para um estúdio de branding",
    "40. Exemplo preenchido para uma consultoria de comunicação profissional",
    "41. Matriz de objeções e respostas",
    "42. Sequência de relacionamento",
    "43. Sequência de acompanhamento",
    "44. Plano de teste e mensuração",
    "48. Síntese operacional",
    "49. Referência e limites documentais",
    "Arquivos consolidados"
]:
    pos = text.find(sec)
    print(f"Sec '{sec}': pos={pos}")
