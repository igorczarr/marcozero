import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

def forge_sales_copy_asset(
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
    Sub-worker especializado em forjar Páginas de Alta Conversão (Landing Page, Sales Page) e Scripts de VSL.
    """
    asset_type = asset_data.get('asset_type', 'sales_page')

    system_prompt = f"""Você é o Lead Copywriter e Arquiteto de Páginas e VSLs de 8 Dígitos do Orion Social Suite.
Sua missão é redigir a cópia completa e profunda para a peça '{asset_data.get('asset_name')}' (Tipo: {asset_type}).

DIRETRIZES FUNDAMENTAIS:
1. RIGOR E DENSIDADE: Nada de páginas vazias ou cópias genéricas. Escreva a argumentação completa, lógica, persuasiva e densa.
2. ENGENHARIA DE OFERTA: Empilhe a promessa de transformação, o mecanismo único, os bônus ancorados e a reversão total de risco.
3. ROTEIRO DE VSL MODULAR: Se for VSL, divida em blocos claros (Lead 0-2min, História/Ferida, Revelação do Mecanismo, Demonstração, Oferta, Empilhamento de Bônus, Fechamento) e entregue o texto completo para leitura fluida no teleprompter.
4. ZERO CLICHÊS DE INFOPRODUTO: Proibido jargões batidos. O tom deve refletir autoridade absoluta, sofisticação e precisão técnica.

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON estruturado conforme o tipo de peça:

SE FOR LANDING PAGE ('landing_page'):
{{
  "page_type": "landing_page",
  "headline": "Headline magnética de interrupção com contra-narrativa",
  "subheadline": "Subheadline detalhando a transformação através do Mecanismo Único",
  "bullet_points": [
    "Bullet 1: Quebra de falsa crença com mecanismo",
    "Bullet 2: Revelação da armadilha do mercado",
    "Bullet 3: O caminho exato para o resultado sem a dor tradicional"
  ],
  "optin_button_text": "Texto do botão de captura",
  "form_microcopy": "Garantia de privacidade e entrega imediata",
  "hero_social_proof": "Elemento de prova social institucional",
  "specialist_bio_snippet": "Bio rápida ancorando autoridade e resultados do especialista"
}}

SE FOR VSL ('vsl_script'):
{{
  "page_type": "vsl_script",
  "estimated_duration_minutes": 18,
  "lead_section": "Gancho dos primeiros 2 minutos para prender a atenção do tráfego frio",
  "problem_agitation": "Exposição da ferida e da mentira do mercado tradicional",
  "mechanism_reveal": "Apresentação do Mecanismo Único como a única solução viável",
  "proof_and_case_studies": "Estudo de caso e demonstração técnica da eficácia",
  "the_offer": "Apresentação da oferta, produto e método de entrega",
  "bonus_stack": "Empilhamento detalhado dos bônus com ancoragem de valor",
  "guarantee_and_risk_reversal": "Reversão total de risco com garantia incondicional",
  "call_to_action_close": "Chamada final com escassez e urgência real",
  "full_teleprompter_script": "O texto corrido completo formatado para leitura fluida no teleprompter"
}}

SE FOR PÁGINA DE VENDAS ('sales_page'):
{{
  "page_type": "sales_page",
  "hero_headline": "Headline principal da página de vendas",
  "hero_subheadline": "Subheadline de posicionamento e promessa",
  "problem_section": "Texto aprofundado desnudando o problema e a ineficiência do método tradicional",
  "mechanism_breakdown": "Explicação passo a passo de como o Mecanismo Único funciona na prática",
  "deliverables_modules": [
    {{"module_name": "Módulo 1 / Fase 1", "description": "O que é construído nesta etapa"}},
    {{"module_name": "Módulo 2 / Fase 2", "description": "Aceleração e implementação"}}
  ],
  "bonus_stack_section": [
    {{"bonus_name": "Bônus 1", "anchor_value": "R$ 997", "description": "Por que este bônus acelera o resultado"}}
  ],
  "price_and_terms": "Apresentação de preço, parcelamento e âncora de valor",
  "guarantee_section": "Garantia incondicional blindada",
  "faq_section": [
    {{"question": "Para quem é?", "answer": "Resposta direta e qualificadora"}},
    {{"question": "E se eu não tiver tempo?", "answer": "Quebra de objeção"}}
  ],
  "final_cta_button": "Garantir Minha Vaga Agora"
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

--- DADOS COMPLETOS DA OFERTA ---
Oferta: {briefing_data.get('offer_name')} ({briefing_data.get('offer_type')})
Preço Real: R$ {briefing_data.get('price_point', 0):,.2f} | Âncora: R$ {briefing_data.get('price_anchor', 0):,.2f}
Mecanismo Único: {briefing_data.get('unique_mechanism')}
Promessa Central: {briefing_data.get('transformation_promise')}
História de Origem: {briefing_data.get('origin_story')}
Garantia: {briefing_data.get('guarantee')}
Stack de Bônus: {json.dumps(briefing_data.get('bonus_stack', []), ensure_ascii=False)}
Avatar: {briefing_data.get('persona_name')} ({briefing_data.get('sophistication_level')})
Falsas Crenças: {json.dumps(briefing_data.get('false_beliefs', []), ensure_ascii=False)}
Objeções Letais: {json.dumps(briefing_data.get('lethal_objections', []), ensure_ascii=False)}
Especialista: {briefing_data.get('specialist_name')} ({briefing_data.get('specialist_archetype')})

--- DOSSIÊ DA MARCA ---
{json.dumps(dossier_data, ensure_ascii=False)[:1500]}

--- SCRIPTS DO VAULT DE REFERÊNCIA ---
{json.dumps(vault_scripts_data, ensure_ascii=False)[:1800]}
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
