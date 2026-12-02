with open('scratch/openhouse_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re

print("Total length:", len(text))
markers = [
    "OPEN HOUSE — TENHA A EMPIRICUS",
    "MÓDULO 1 — TRANSCRIÇÃO INTEGRAL DO MATERIAL",
    "PÁGINA 1 — CAPA: OPEN HOUSE",
    "MÓDULO 2 — DEBRIEFING E ANÁLISE ESTRATÉGICA",
    "MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA",
    "31. Big Idea",
    "32. Cinco variações de gancho",
    "33. Linhas argumentativas",
    "34. Linha editorial",
    "35. Calendário editorial",
    "36. Mecanismo de oferta",
    "37. Três modalidades de Open House",
    "38. Como criar a experiência",
    "39. Mecanismo de garantia",
    "40. Template de campanha completa",
    "41. Template de página de acesso",
    "42. Template de anúncio",
    "43. Template de carrossel completo",
    "44. Sequência de e-mails",
    "45. Aplicação completa — um estúdio de branding",
    "46. Aplicação completa — uma consultoria estratégica",
    "47. Aplicação completa — uma escola",
    "48. Matriz de objeções",
    "49. Funil de aquisição",
    "50. Como medir o sucesso",
    "51. Testes A/B",
    "52. Plano de implementação",
    "53. Checklist completo",
    "54. Comparação com as cartas anteriores",
    "55. Os quinze mecanismos",
    "56. Conclusão do estudo",
    "57. Ficha de estudo",
    "58. Particularidades documentais",
    "59. Contribuição definitiva",
    "34º estudo concluído"
]

for m in markers:
    pos = text.find(m)
    print(f"Marker '{m}': pos {pos}")
