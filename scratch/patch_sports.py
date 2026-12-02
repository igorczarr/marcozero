with open("modules/radar/scout.py", "r", encoding="utf-8") as f:
    text = f.read()

target = '"treino de", "eliminatorias"'
replacement = '"treino de", "eliminatorias", "galo na veia", "torcida", "torcedores", "arena mrv", "estadio", "camisa de time"'

if target in text:
    text = text.replace(target, replacement)
    with open("modules/radar/scout.py", "w", encoding="utf-8") as f:
        f.write(text)
    print("Filtro esportivo reforçado com sucesso!")
else:
    print("target não encontrado")
