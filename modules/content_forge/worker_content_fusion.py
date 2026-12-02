import os
import sys
import json
import time
from datetime import datetime
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from database.connection import SessionLocal, init_db
from database.models import (
    Tenant, BrandDossier, AudienceIntel, 
    ContentScript, ContentPlan, ContentPiece
)

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def generate_content(client, script, dossier, intel, slot):
    try:
        system_prompt = """Você é o Motor de Fusão de Conteúdo definitivo do Orion Social Suite.
Sua missão não é escrever 'dicas de marketing'. Sua missão é traduzir a ENGENHARIA DE RETENÇÃO de uma Carta de Vendas de Sucesso para um formato nativo de rede social, incorporando as Dores Profundas da Audiência e a Identidade Absoluta do Especialista.

REGRAS DE OURO (QUEBRA RESULTA EM FALHA CRÍTICA):
1. ZERO CLICHÊS: É estritamente PROIBIDO usar jargões de "guru" ("Deixando dinheiro na mesa", "Você sabia?", "Fique até o final", "Arrasta pra cima", "O segredo revelado", "🚀"). 
2. TOM DE VOZ AUTÊNTICO: Escreva como um especialista de alto nível que está analisando o mercado friamente. Seja direto, sombrio, altamente técnico, filosófico ou rebelde, conforme o Brand Dossier. O cliente DEVE sentir que apenas ESSE especialista sabe disso.
3. PROFUNDIDADE (INSIGHT PROPRIETÁRIO): Não dê "dicas". Mostre bastidores, frameworks lógicos, assimetrias de mercado. Apele para a inteligência da audiência. O conteúdo deve ser intelectualmente estimulante.
4. CUMPRIMENTO DA PROMESSA: O script DEVE entregar o valor prático ou o argumento completo prometido no gancho. NUNCA termine o roteiro como se fosse um "trailer" ou apenas uma introdução (ex: "Neste vídeo vamos explorar... [Fim]"). Entregue a tese central e os passos do método no corpo do texto.
5. ESQUELETO DE RETENÇÃO: Mantenha a estrutura de tensão (Início) -> Entrega de Valor/Resolução (Meio) -> Chamada Elegante (Fim).
6. FORMATO NATIVO: Entregue ganchos curtos, corpo direto, legendas que estendem a discussão e CTAs não-óbvios.

Retorne OBRIGATORIAMENTE um JSON com estas chaves:
{"hook": "O gancho sofisticado", "full_script": "O corpo denso e técnico com a ENTREGA DA PROMESSA", "caption": "A legenda de reflexão", "cta": "A chamada elegante", "hashtags": ["lista"]}"""

        # Montar contexto do dossie
        dossier_ctx = ""
        if dossier:
            persona = dossier.persona_profile or {}
            branding = dossier.cult_branding or {}
            dossier_ctx = f"Persona: {json.dumps(persona, ensure_ascii=False)[:1500]}\nBranding: {json.dumps(branding, ensure_ascii=False)[:1500]}"

        # Montar contexto de audiencia
        intel_ctx = ""
        if intel:
            for i in intel:
                intel_ctx += f"- [{i.intel_type}] {i.topic}: {i.description}\n"

        user_prompt = f"""
--- SLOT DO CALENDARIO ---
Formato: {slot.get('format_type', 'Any')}
Pilar: {slot.get('content_pillar', 'Any')}
Tema Sugerido: {slot.get('topic_suggestion', 'Livre')}

--- SCRIPT BASE (ESQUELETO DE RETENCAO) ---
Hook: {script.hook or 'N/A'}
Corpo: {script.script_body or 'N/A'}
CTA Original: {script.cta or 'N/A'}
Framework de Retencao: {script.retention_framework or 'N/A'}

--- DOSSIE DA MARCA ---
{dossier_ctx or 'Sem dossie disponivel.'}

--- INTELIGENCIA DE AUDIENCIA ---
{intel_ctx or 'Sem inteligencia de audiencia disponivel.'}

Funda tudo e entregue a peca final pronta para publicacao.
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.6
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"Error generating content: {e}")
        return None

def process_tenant(tenant_id):
    db = next(get_db())
    client = OpenAI() if OpenAI else None
    
    if not client:
        print("OpenAI client could not be initialized.")
        return

    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        print(f"Tenant {tenant_id} not found.")
        return

    print(f"Processing tenant: {tenant.name} ({tenant_id})")

    # Find the active month ContentPlan
    plan = db.query(ContentPlan).filter(
        ContentPlan.tenant_id == tenant_id,
        ContentPlan.period_type == 'month',
        ContentPlan.status.in_(['draft', 'active'])
    ).first()

    if not plan:
        print(f"No active month ContentPlan found for tenant {tenant_id}.")
        return

    dossier = db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
    if not dossier:
        print(f"No BrandDossier found for tenant {tenant_id}.")
        return

    intel = db.query(AudienceIntel).filter(
        AudienceIntel.tenant_id == tenant_id
    ).order_by(AudienceIntel.relevance_score.desc()).limit(10).all()

    calendar = plan.editorial_calendar or []
    
    for slot in calendar:
        print(f"  Processing slot: {slot}")
        
        format_type = slot.get('format_type')
        content_pillar = slot.get('content_pillar', '')
        topic = slot.get('topic_suggestion', slot.get('topic', ''))
        
        # OMNI-TAGGING: Buscar scripts baseados nas tags do Tenant
        tenant_tags = tenant.strategic_tags or []
        
        all_scripts_for_format = db.query(ContentScript).filter(
            ContentScript.tenant_id == tenant_id,
            ContentScript.status == 'vault',
            ContentScript.format_type == format_type
        ).all()
        
        # Filtro de interseção de tags (se o tenant tiver tags)
        valid_scripts = []
        if tenant_tags:
            for s in all_scripts_for_format:
                s_tags = s.intent_tags or []
                # Se tiver alguma interseção de tags, é um match válido
                if any(tag in s_tags for tag in tenant_tags):
                    valid_scripts.append(s)
                    
        # Fallbacks em cascata
        script = None
        if valid_scripts:
            script = valid_scripts[0]
        elif all_scripts_for_format: # Fallback 1: Ignora as tags, pega do mesmo formato
            script = all_scripts_for_format[0]
        else: # Fallback 2: Qualquer script disponível no vault
            script = db.query(ContentScript).filter(
                ContentScript.tenant_id == tenant_id,
                ContentScript.status == 'vault'
            ).first()
            
        if not script:
            print(f"  No vault scripts found for tenant {tenant_id}. Skipping slot.")
            continue
            
        print(f"  Found script: {script.id}")
        
        result = generate_content(client, script, dossier, intel, slot)
        
        if result:
            piece = ContentPiece(
                tenant_id=tenant_id,
                plan_id=plan.id,
                script_id=script.id,
                format_type=format_type or script.format_type,
                title=topic or "Conteudo Estrategico",
                content_pillar=content_pillar,
                hook=result.get('hook', ''),
                full_script=result.get('full_script', ''),
                caption=result.get('caption', ''),
                cta=result.get('cta', ''),
                hashtags=result.get('hashtags', []),
                intent_tags=script.intent_tags, # Repassa a tag de intenção original
                publish_status='draft'
            )
            db.add(piece)
            script.status = 'planned'
            db.commit()
            print(f"  Created ContentPiece based on script {script.id}")
            time.sleep(2)
        else:
            print(f"  Failed to generate content for slot.")

def process_all_tenants():
    db = next(get_db())
    tenants = db.query(Tenant).all()
    for tenant in tenants:
        process_tenant(tenant.id)

if __name__ == "__main__":
    load_dotenv()
    init_db()
    
    if not os.environ.get("OPENAI_API_KEY"):
        print("Warning: OPENAI_API_KEY not set. Generation will fail.")
        
    process_all_tenants()
