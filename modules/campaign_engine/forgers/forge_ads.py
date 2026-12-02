import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

def forge_ad_asset(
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
    Sub-worker especializado em forjar Anúncios de Alta Conversão (Vídeo, Carrossel, Imagem e Remarketing).
    Aplica as 6 Regras de Ouro: Ganchos de retenção nos primeiros 3s, zero clichês, e cumprimento da promessa.
    """
    system_prompt = f"""Você é o Copy Chief e Diretor de Criação especializado em Tráfego Pago de Alta Conversão do Orion Social Suite.
Sua missão é redigir o anúncio perfeito para a peça '{asset_data.get('asset_name')}', com foco absoluto em retenção, interrupção de padrão e conversão qualificada.

AS 6 REGRAS DE OURO INVIOLÁVEIS:
1. ZERO CLICHÊS DE GURU: Banido termos vazios ("mude de vida", "fature 6 dígitos", "segredo revelado", "arraste para cima"). O tom é maduro, técnico, contrarian e cirúrgico.
2. GANCHO DE 3 SEGUNDOS: O primeiro segundo deve quebrar o scroll visualmente e conceitualmente atacando a inércia da persona ou o Inimigo Comum.
3. CUMPRIMENTO DA PROMESSA: O corpo do anúncio precisa entregar a lógica da promessa antes do CTA, sem ser uma isca vazia.
4. ALINHAMENTO COM A BIG IDEA: A tese central da campanha deve ser o pilar do argumento.
5. VOZ DO ESPECIALISTA: Respeite o arquétipo e vocabulário do Brand Dossier.
6. FORMATO NATIVO: Se for vídeo, forneça roteiro cena a cena e instruções visuais. Se for carrossel, detalhe cada slide com gancho e conteúdo denso.

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON com esta estrutura:
{{
  "headline_display": "Headline curta de impacto para overlay na tela / criativo",
  "hook_3s": "Gancho principal falado/mostrado nos primeiros 3 segundos para quebra de padrão",
  "hook_variants": [
    "Variação 1 (Ataque ao Inimigo Comum): ...",
    "Variação 2 (Dado / Estatística Provocativa): ...",
    "Variação 3 (Desconstrução de Crença Limitante): ..."
  ],
  "video_script": "Roteiro narrativo completo com fala fluida e direta do especialista (se aplicável)",
  "visual_cues": [
    "Cena 1 (0-3s): Instrução de câmera e elemento visual de impacto",
    "Cena 2 (3-15s): Demonstração visual ou corte para dados/gráficos",
    "Cena 3 (15-45s): Foco no especialista e transição de autoridade",
    "Cena 4 (45-60s): Call to action visual com overlay"
  ],
  "carousel_slides": [
    {{"slide_number": 1, "title": "Capa do Carrossel", "body": "Texto provocativo"}},
    {{"slide_number": 2, "title": "O Erro Comum", "body": "Desconstrução lógica"}},
    {{"slide_number": 3, "title": "A Nova Lógica", "body": "Apresentação do mecanismo"}},
    {{"slide_number": 4, "title": "Próximo Passo", "body": "CTA de conversão"}}
  ],
  "caption": "Texto completo da legenda do anúncio formatado com quebras de linha e chamada para ação",
  "cta_button": "Texto exato do botão de ação (ex: 'Baixar Diagnóstico', 'Acessar Protocolo')",
  "target_retention_time": "Tempo ideal estimado (ex: 60-90 segundos)"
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
Oferta: {briefing_data.get('offer_name')} | Mecanismo: {briefing_data.get('unique_mechanism')}
Promessa: {briefing_data.get('transformation_promise')}
Avatar: {briefing_data.get('persona_name')} ({briefing_data.get('sophistication_level')})
Monólogo Interior: {briefing_data.get('internal_dialogue')}
Falsas Crenças: {json.dumps(briefing_data.get('false_beliefs', []), ensure_ascii=False)}
Inimigo Comum / Narrativa de Mercado: {briefing_data.get('market_narrative')}

--- DOSSIÊ DA MARCA (TOM & REGRAS) ---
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
