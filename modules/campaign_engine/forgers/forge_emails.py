import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

def forge_email_asset(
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
    Sub-worker especializado em forjar Sequências de E-mail de Alta Abertura e Clique.
    Aplica arquitetura narrativa clássica: Assunto Magnético -> Gancho de Tensão -> Revelação do Mecanismo -> CTA -> P.S.
    """
    system_prompt = f"""Você é o Copy Chief especializado em Email Marketing Direto de 8 Dígitos do Orion Social Suite.
Sua missão é redigir o e-mail persuasivo completo para a peça '{asset_data.get('asset_name')}'.

DIRETRIZES DE REDAÇÃO DE EMAIL:
1. TAXA DE ABERTURA BRUTAL: Forneça 3 linhas de assunto com ângulos psicológicos distintos (Curiosidade em minúsculas, Ataque à Dor Central, Tese Contrarian).
2. FLUIDEZ DE LEITURA: Parágrafos curtos (1 a 3 linhas), ritmo dinâmico, estilo de conversa de alto nível entre dois profissionais maduros.
3. SEM CLICHÊS DE VENDEDOR DE CURSO: Sem frases batidas ("Tenho uma novidade imperdível", "Abra agora"). Vá direto ao ponto com valor e provocação intelectual.
4. TENSÃO E RESOLUÇÃO: Apresente um dilema real, desconstrua a lógica falha e introduza o Mecanismo Único como solução natural.
5. P.S. ESTRATÉGICO: Use o P.S. (Postscript) para quebrar a objeção mais letal ou criar urgência/escassez genuína.

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON com esta estrutura:
{{
  "subject_lines": [
    {{"type": "curiosity", "text": "assunto em minúsculas focado em curiosidade pura"}},
    {{"type": "pain_driven", "text": "assunto focado na dor/frustração não dita da persona"}},
    {{"type": "contrarian", "text": "assunto quebrando uma verdade sagrada do mercado"}}
  ],
  "preview_text": "Texto de pré-visualização da caixa de entrada (máx 90 caracteres)",
  "salutation": "Fala, [Primeiro Nome] / Olá, [Primeiro Nome],",
  "body_markdown": "Texto corrido persuasivo completo em markdown com quebras de linha e ênfases (*itálico*, **negrito**)",
  "body_html": "<p>Versão HTML limpa e formatada do e-mail com parágrafos bem espaçados</p>",
  "cta_text": "Texto do link / botão de clique (ex: 'Acessar a Apresentação do Mecanismo')",
  "cta_url_placeholder": "{{campaign_link}}",
  "postscript": "P.S.: Texto de pós-escrito quebrando objeção ou reforçando prazo/bônus."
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

--- DADOS DA OFERTA & PERSONA ---
Oferta: {briefing_data.get('offer_name')} | Preço: R$ {briefing_data.get('price_point', 0):,.2f}
Mecanismo Único: {briefing_data.get('unique_mechanism')}
Promessa Central: {briefing_data.get('transformation_promise')}
Avatar: {briefing_data.get('persona_name')} ({briefing_data.get('sophistication_level')})
Dores & Tentativas Frustradas: {briefing_data.get('failed_attempts')}
Objeções Letais: {json.dumps(briefing_data.get('lethal_objections', []), ensure_ascii=False)}
Bônus e Garantia: {json.dumps(briefing_data.get('bonus_stack', []), ensure_ascii=False)} | {briefing_data.get('guarantee')}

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
