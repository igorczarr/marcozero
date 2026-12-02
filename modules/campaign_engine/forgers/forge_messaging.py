import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)

def forge_messaging_asset(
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
    Sub-worker especializado em forjar Mensagens Diretas e Scripts de WhatsApp (SDRs e automações de fechamento).
    """
    system_prompt = f"""Você é o Copy Chief e Especialista em Vendas Conversacionais e Fechamento via WhatsApp de 8 Dígitos.
Sua missão é redigir o roteiro conversacional completo para a peça '{asset_data.get('asset_name')}'.

DIRETRIZES DE MENSAGENS CONVERSACIONAIS:
1. NATURALIDADE E PESSOALIDADE: Nada de robôs corporativos chatos. O texto deve parecer uma mensagem digitada no calor do momento por um consultor sênior.
2. ESTRUTURA DE ÁUDIO & TEXTO: Forneça mensagens curtas de texto e também tópicos para o vendedor/SDR mandar em áudio de 30-45 segundos.
3. QUEBRA DE OBJEÇÃO DIRETA: Aborde as principais travas (tempo, dinheiro, momento, suporte).
4. RESPEITO AO ARQUÉTIPO: Mantenha a autoridade sem parecer desesperado para vender.

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON com esta estrutura:
{{
  "flow_name": "Nome do fluxo conversacional (ex: Recuperação de Aplicação / Abandono)",
  "messages_timeline": [
    {{
      "step": 1,
      "trigger_timing": "0 min / Imediato",
      "format": "texto",
      "message_text": "Fala [Nome], tudo bem? Vi que você acabou de solicitar o diagnóstico...",
      "goal": "Iniciar conversa sem parecer venda forçada"
    }},
    {{
      "step": 2,
      "trigger_timing": "+4 horas se não respondeu",
      "format": "audio_talking_points",
      "audio_script": "Roteiro exato de fala para áudio de 35 segundos humanizando o contato",
      "goal": "Conexão de autoridade e escuta ativa"
    }},
    {{
      "step": 3,
      "trigger_timing": "+24 horas",
      "format": "texto",
      "message_text": "Mensagem com prova social rápida e pergunta aberta qualificadora",
      "goal": "Reengajamento"
    }}
  ],
  "objection_matrix": [
    {{"objection": "Achei o valor alto", "response_script": "Script direto ancorando o ROI e custo de inércia"}},
    {{"objection": "Preciso falar com meu sócio/cônjuge", "response_script": "Script fornecendo material de apoio para a conversa"}},
    {{"objection": "Não tenho tempo agora", "response_script": "Script demonstrando que o método economiza tempo"}}
  ],
  "direct_checkout_link_message": "Mensagem final polida enviando o link de fechamento com bônus especial"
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

--- DADOS DA OFERTA & OBJEÇÕES ---
Oferta: {briefing_data.get('offer_name')} | Preço: R$ {briefing_data.get('price_point', 0):,.2f}
Mecanismo: {briefing_data.get('unique_mechanism')}
Promessa: {briefing_data.get('transformation_promise')}
Avatar: {briefing_data.get('persona_name')}
Objeções Letais: {json.dumps(briefing_data.get('lethal_objections', []), ensure_ascii=False)}
Garantia e Bônus: {briefing_data.get('guarantee')} | {json.dumps(briefing_data.get('bonus_stack', []), ensure_ascii=False)}

--- DOSSIÊ DA MARCA ---
{json.dumps(dossier_data, ensure_ascii=False)[:1200]}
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
