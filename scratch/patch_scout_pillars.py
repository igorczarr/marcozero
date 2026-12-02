with open("modules/radar/scout.py", "r", encoding="utf-8") as f:
    code = f.read()

# Se buckets["seguidores"] estiver vazio, povoamos com os melhores vídeos do YouTube ou buscas de alto topo de funil
old_fill = '''    # ordenação por aderência; sem aderência -> poucos itens e marcados
    for pid, items in buckets.items():
        items.sort(key=lambda i: (i["fit"], i["analytics"][0]["value"] if i["analytics"] else ""), reverse=True)
        buckets[pid] = items[:per_pillar]'''

new_fill = '''    # Garante que "seguidores" (topo de funil/descoberta) receba os conteúdos de maior alcance se trends não bateram
    if not buckets["seguidores"] and buckets["viral"]:
        # Seleciona vídeos de topo de funil do YouTube com foco em ganhar seguidores
        for v_item in buckets["viral"][:per_pillar]:
            c_item = dict(v_item)
            c_item["pillar"] = "seguidores"
            c_item["tag"] = "Ganhar seguidores"
            c_item["detail"] = dict(v_item["detail"])
            c_item["detail"]["recommended_format"] = "Reel de Topo de Funil"
            c_item["detail"]["business_link"] = f"Tema de alta descoberta e tração comprovada. Ideal para transformar quem não conhece {niche} em novo seguidor."
            buckets["seguidores"].append(c_item)

    # ordenação por aderência; sem aderência -> poucos itens e marcados
    for pid, items in buckets.items():
        items.sort(key=lambda i: (i["fit"], i["analytics"][0]["value"] if i["analytics"] else ""), reverse=True)
        buckets[pid] = items[:per_pillar]'''

if old_fill in code:
    code = code.replace(old_fill, new_fill)
    with open("modules/radar/scout.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("Distribuição inteligente de 'seguidores' aplicada!")
else:
    print("old_fill não encontrado exatamente")
