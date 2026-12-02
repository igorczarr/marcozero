# modules/taxonomy.py

"""
Dicionario de Taxonomia do Orion Social Suite (Omni-Tagging)
Este dicionario define as 30 tags fundamentais usadas para o espelhamento de intencoes
entre o Especialista (Tenant), as Cartas (SwipeAssets), os Scripts e as Pecas Finais.
O sistema deve buscar correspondencia rigorosa.
"""

OMNI_TAGS = {
    # 1. INTENCOES MACRO (Para onde o conteudo aponta)
    "MACRO_AUTHORITY": "Autoridade Institucional (Posicionamento Premium e Respeito)",
    "MACRO_DIRECT_SALES": "Venda Direta (Conversao agressiva, ROI, Faturamento)",
    "MACRO_EMOTIONAL_CONNECTION": "Conexao Emocional (Construcao de Comunidade, Fãs)",
    "MACRO_BRAND_AWARENESS": "Reconhecimento de Marca (Viralizacao, Alcance de Topo de Funil)",
    "MACRO_LEAD_GEN": "Captacao de Leads (Iscas digitais, Webinars, Lista)",
    "MACRO_RETENTION": "Retencao de Clientes (Fidelizacao, LTV, Sucesso do Cliente)",
    
    # 2. GATILHOS PSICOLOGICOS DOMINANTES (O motor emocional da peca)
    "PSY_SOCIAL_PROOF": "Prova Social (Resultados de terceiros, Depoimentos)",
    "PSY_SCARCITY": "Escassez (Recursos limitados, Vagas acabando)",
    "PSY_URGENCY": "Urgencia (Tempo limitado, Oportunidade passando)",
    "PSY_RECIPROCITY": "Reciprocidade (Entrega massiva de valor gratuito)",
    "PSY_ANTICIPATION": "Antecipacao (Construcao de hype para um evento/produto futuro)",
    "PSY_COMMON_ENEMY": "Inimigo Comum (Polarizacao contra um vilao do mercado)",
    "PSY_EXCLUSIVITY": "Exclusividade (Status, Pertencimento a um grupo seleto)",
    
    # 3. ARQUITETURA DE CONTEUDO (A estrutura narrativa)
    "ARC_STORYTELLING": "Storytelling Profundo (Jornada do heroi, Superacao)",
    "ARC_OBJECTION_KILLER": "Quebra de Objecao (Desconstrucao logica de barreiras de compra)",
    "ARC_TECHNICAL_EDUCATION": "Educacional Tecnico (Professor, Deep Dive, Maestria de Habilidade)",
    "ARC_ANTI_HERO": "Anti-Heroi / Rebeldia (Contra-cultura do nicho, Quebra de padroes)",
    "ARC_BEHIND_SCENES": "Bastidores / Vulnerabilidade (Transparencia, Erros, Humanizacao)",
    "ARC_CASE_STUDY": "Estudo de Caso (Analise cirurgica de um resultado atingido)",
    "ARC_MANIFESTO": "Manifesto / Visao de Mundo (Defesa de crencas e valores inegociaveis)",
    
    # 4. NIVEIS DE CONSCIENCIA DE SCHWARTZ (Momento do funil)
    "FUNNEL_UNAWARE": "Inconsciente do Problema (Agitacao de Sintomas)",
    "FUNNEL_PROBLEM_AWARE": "Consciente do Problema (Apresentacao de Metodo)",
    "FUNNEL_SOLUTION_AWARE": "Consciente da Solucao (Diferenciacao de Mercado)",
    "FUNNEL_PRODUCT_AWARE": "Consciente do Produto (Apresentacao de Oferta/Condicoes)",
    "FUNNEL_MOST_AWARE": "Totalmente Consciente (Fechamento/Chamada Final)",
    
    # 5. TOM E VIBE (A roupagem da comunicacao)
    "TONE_ACADEMIC": "Academico / Cientifico (Fatos, Dados, Artigos, Metodologia rigorosa)",
    "TONE_AGGRESSIVE": "Agressivo / Hard-Sell (Direto ao ponto, Pressao, Oferta irrecusavel)",
    "TONE_INSPIRATIONAL": "Inspiracional / Motivacional (Esperanca, Fe, Superacao de limites)",
    "TONE_POLARIZING": "Irreverente / Polemico (Deboche, Sarcasmo, Conflito deliberado)",
    "TONE_SOPHISTICATED": "Sofisticado / Premium (Elegancia, Minimalismo, Alto padrao)"
}

def get_all_tag_keys():
    """Retorna a lista de todas as 30 tags em formato de array puro."""
    return list(OMNI_TAGS.keys())

def get_taxonomy_prompt():
    """Retorna uma string formatada para alimentar a IA (GPT-4) com as tags permitidas."""
    prompt = "TAXONOMIA ESTRITA DE TAGS (Você deve escolher EXCLUSIVAMENTE desta lista):\n\n"
    for k, v in OMNI_TAGS.items():
        prompt += f"- {k}: {v}\n"
    return prompt
