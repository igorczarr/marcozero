with open("modules/radar/scout.py", "r", encoding="utf-8") as f:
    code = f.read()

old_tmpl = '''        "template": {
            "Reel": "Manifesto 35s · texto grande na tela, cortes a cada 2–3s, legenda queimada",
            "Carrossel": "Tese em 7 telas · capa-afirmação, 1 ideia por tela, tela final com chamado",
            "Story": "Sequência 5 stories · enquete → revelação do dado → tese → caixa de perguntas",
            "Feed": "Declaração única · imagem tipográfica + legenda longa em 4 blocos",
        }[fmt],'''

new_tmpl = '''        "template": (
            "Tese em 7 telas · capa-afirmação, 1 ideia por tela, tela final com chamado" if "carrossel" in fmt.lower() else
            "Sequência 5 stories · enquete → revelação do dado → tese → caixa de perguntas" if "story" in fmt.lower() else
            "Declaração única · imagem tipográfica + legenda longa em 4 blocos" if ("feed" in fmt.lower() or "post" in fmt.lower()) else
            "Manifesto 35s · texto grande na tela, cortes a cada 2–3s, legenda queimada"
        ),'''

if old_tmpl in code:
    code = code.replace(old_tmpl, new_tmpl)
    with open("modules/radar/scout.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("Template flexível aplicado em scout.py!")
else:
    print("old_tmpl não encontrado, verificando...")
