with open('modules/central/plan_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

old_m = '''MILESTONES = [
    ("base_publicada", "Base publicada",
     ["fundacao.confirmar_pagina", "fundacao.acao_principal", "fundacao.whatsapp_cta", "fundacao.bio_clareza"]),
    ("oferta_organizada", "Oferta organizada",
     ["oferta.proposta_valor", "oferta.diferencial_demonstravel", "oferta.provas",
      "persona.mapear_objecoes", "copy.responder_objecoes", "copy.cta_revisao"]),
    ("jornada_testada", "Jornada testada", ["fundacao.teste_celular"]),
    ("ativacao_publicada", "Ativa\u00e7\u00e3o comercial",
     ["editorial.pautas_duvidas", "editorial.publicacao_com_cta", "ativacao.repescagem_contatos"]),
    ("medicao_ativa", "Medi\u00e7\u00e3o ativa", ["medicao.registrar_contatos", "medicao.conferir_eventos"]),
    ("primeiro_ciclo", "Primeiro ciclo de otimiza\u00e7\u00e3o", ["medicao.primeiro_ciclo"]),
]'''

new_m = '''MILESTONES = [
    ("imersao_arena", "Imersão & Arena Competitiva",
     ["m01.m1_1", "m01.m1_2", "m01.m1_3", "fundacao.confirmar_pagina", "fundacao.acao_principal", "fundacao.whatsapp_cta", "fundacao.bio_clareza"]),
    ("inteligencia_voz_publica", "Inteligência & Voz Pública (PVE)",
     ["m01.m1_4", "m01.m1_5", "m01.m1_6", "oferta.proposta_valor", "oferta.diferencial_demonstravel", "oferta.provas", "persona.mapear_objecoes", "copy.responder_objecoes", "copy.cta_revisao"]),
    ("publico_oferta_viabilidade", "Público, Oferta & Viabilidade",
     ["m01.m1_7", "m01.m1_8", "m01.m1_9", "fundacao.teste_celular", "editorial.pautas_duvidas", "editorial.publicacao_com_cta", "ativacao.repescagem_contatos"]),
    ("vantagem_dossie", "Vantagem Estratégica & Dossiê",
     ["m01.m1_10", "m01.m1_11", "m01.m1_12", "medicao.registrar_contatos", "medicao.conferir_eventos", "medicao.primeiro_ciclo"]),
]'''

assert old_m in text, "old_m not found in plan_engine.py"
text = text.replace(old_m, new_m)

with open('modules/central/plan_engine.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated MILESTONES in plan_engine.py successfully!")
