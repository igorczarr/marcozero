import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

def forge_organic_social_asset(
    client: OpenAI,
    model_name: str,
    asset_data: dict,
    briefing_data: dict,
    blueprint_data: dict,
    dossier_data: dict,
    vault_scripts_data: list,
    taxonomy_prompt: str
) -> dict:
    """
    Sub-worker especializado em forjar Conteúdo Orgânico de Apoio à Campanha (Reels e Carrosséis de Autoridade).
    """
    system_prompt = f"""Você é o Estrategista Chefe de Conteúdo Orgânico e Viralidade Técnica do Orion Social Suite.
Sua missão é redigir a peça orgânica de autoridade '{asset_data.get('asset_name')}'.

DIRETRIZES DE CONTEÚDO ORGÂNICO:
1. AUTORIDADE INQUESTIONÁVEL: Conteúdo denso, que posiciona o especialista como o único que realmente domina o assunto no mercado.
2. ENGENHARIA DE RETENÇÃO: O gancho prende nos primeiros 3s, o desenvolvimento mantém a tensão cognitiva e o final entrega um insight memorável.
3. CARROSSÉIS ESTRUTURADOS: Se for carrossel, defina capa magnética, slides de conteúdo cirúrgico e slide final de salvamento/compartilhamento.
4. ZERO SUPERFICIALIDADE: Se prometer desvendar um método no gancho, explique a fundo no corpo.

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON com esta estrutura:
{{
  "format_type": "{asset_data.get('asset_type')}",
  "hook_headline": "Headline principal do gancho visual e falado",
  "hook_3s": "Primeiros 3 segundos falados para interrupção de scroll",
  "full_script_or_content": "Roteiro completo narrado (se Reel) ou conteúdo integral",
  "carousel_slides": [
    {{"slide": 1, "type": "capa", "content": "Título da Capa + Subtítulo"}},
    {{"slide": 2, "type": "problema", "content": "A falsa premissa que o mercado ensina"}},
    {{"slide": 3, "type": "insight", "content": "A lógica técnica proprietária"}},
    {{"slide": 4, "type": "conclusao", "content": "Como aplicar hoje"}},
    {{"slide": 5, "type": "cta", "content": "Chamada para salvar e seguir"}}
  ],
  "caption": "Legenda completa do post formatada com quebras de linha e chamada",
  "hashtags": ["#Tag1", "#Tag2", "#Tag3"],
  "cta": "Chamada para ação clara (ex: Comente 'FOSSO' para receber o diagnóstico)",
  "retention_cues": ["Instrução de edição 1", "Instrução de edição 2"]
}}"""

    user_prompt = f"""
--- INFORMAÇÕES DO ATIVO A FORJAR ---
Nome: {asset_data.get('asset_name')}
Tipo: {asset_data.get('asset_type')}
Etapa do Funil: {asset_data.get('funnel_stage')}
Nível de Consciência: {asset_data.get('awareness_level')}
Omni-Tags: {asset_data.get('intent_tags')}
Briefing de Copy Específico: {asset_data.get('copy_brief')}

--- BIG IDEA DA CAMPANHA ---
{json.dumps(blueprint_data.get('big_idea', {}), ensure_ascii=False)}

--- DADOS DO ESPECIALISTA & OFERTA ---
Especialista: {briefing_data.get('specialist_name')} ({briefing_data.get('specialist_archetype')})
Filosofia: {briefing_data.get('specialist_philosophy')}
Mecanismo Único: {briefing_data.get('unique_mechanism')}
Contra-Narrativa: {briefing_data.get('counter_narrative')}

--- DOSSIÊ DA MARCA ---
{json.dumps(dossier_data, ensure_ascii=False)[:1200]}

--- SCRIPTS DO VAULT DE REFERÊNCIA ---
{json.dumps(vault_scripts_data, ensure_ascii=False)[:1500]}
"""

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.6
    )

    return json.loads(response.choices[0].message.content)
