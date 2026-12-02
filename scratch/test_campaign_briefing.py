import sys
import os
import json
from datetime import datetime, timezone, timedelta

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal, init_db
from database.models import Tenant, Campaign, CampaignBriefing, CampaignGoal
from api.schemas import CampaignBriefingCreate, CampaignBriefingResponse

def run_test():
    init_db()
    db = SessionLocal()
    
    print("🚀 Testando persistência e integridade do Campaign Architect Briefing (Passo 1)...")
    
    tenant = db.query(Tenant).first()
    if not tenant:
        print("❌ Nenhum tenant encontrado no banco de dados.")
        db.close()
        return
        
    tenant_id = tenant.id
    print(f"👤 Tenant selecionado: {tenant.name} (ID: {tenant_id})")
    
    # 1. Montagem de um Briefing de 8 Dígitos completo com os 7 Blocos
    briefing_payload = {
        # Bloco 1: A Oferta (Nuclear)
        "offer_name": "Mentoria Ecossistema Orion 8D",
        "offer_type": "mentoria",
        "price_point": 15000.00,
        "price_anchor": 35000.00,
        "payment_options": {
            "a_vista": 15000.00,
            "parcelado": "12x R$ 1.500,00",
            "entrada_mais_parcelas": "R$ 5.000 + 10x R$ 1.200"
        },
        "unique_mechanism": "Método do Fosso Competitivo Algorítmico: Engenharia reversa de retenção + Automação de inteligência preditiva que neutraliza concorrentes",
        "origin_story": "Após queimar R$ 500k em tráfego com métodos tradicionais de 'gurus' e perceber que o ROI despencava a cada trimestre, passamos 3 anos decodificando mais de 500 cartas de vendas históricas e conectando-as a modelos de IA de alta precisão.",
        "transformation_promise": "Construir um ecossistema de aquisição e retenção autônoma capaz de gerar R$ 100k a R$ 500k/mês em lucro líquido previsível sem depender de postagens diárias exaustivas.",
        "guarantee": "Garantia de Duplo Risco: Se em 90 dias aplicando o método você não recuperar 100% do investimento, devolvemos todo o dinheiro e pagamos R$ 2.000 pelo seu tempo.",
        
        # Bloco 2: A Persona da Campanha
        "persona_name": "Dr. Arquiteto de Negócios / Infoprodutor de Alto Ticket",
        "demographic_snapshot": {
            "faixa_etaria": "32 a 48 anos",
            "genero": "Ambos (Predom. Masculino 65%)",
            "faturamento_atual": "R$ 30k a R$ 150k/mês",
            "tamanho_equipe": "2 a 8 colaboradores",
            "nivel_consciencia": "Problem Aware / Solution Aware"
        },
        "current_situation": "Preso no operacional de criação de conteúdo, refém do algoritmo do Instagram, sofrendo com CAC crescente e exaustão de equipe para fechar clientes em calls manuais.",
        "dream_outcome": "Um sistema previsível onde a autoridade é construída nos bastidores com tecnologia proprietária, atraindo clientes qualificados prontos para pagar R$ 10k-50k.",
        "failed_attempts": "Já comprou cursos de lançamento perpétuo, contratou agências de tráfego que só trouxeram leads desqualificados e tentou fazer reels diários que só geravam curtidas de curiosos.",
        "false_beliefs": [
            "Preciso de 100k seguidores para vender alto ticket",
            "Tráfego direto não funciona mais no Brasil",
            "Para escalar preciso contratar 20 closers",
            "A IA só gera conteúdo genérico e robótico"
        ],
        "lethal_objections": [
            "Não tenho tempo para implementar mais uma ferramenta complexa",
            "Já fui enganado por promessas de gurus antes",
            "Meu nicho é muito específico e técnico para automações",
            "É um investimento alto neste momento do mercado"
        ],
        "internal_dialogue": "Se eu continuar desse jeito, vou ter um burnout em 6 meses. Meus concorrentes menores estão parecendo maiores que eu porque usam uma máquina que eu ainda não domino.",
        "sophistication_level": "solution_aware",
        
        # Bloco 3: Arquitetura do Funil
        "funnel_model": "perpetuo_vsl",
        "funnel_stages": [
            {"stage": 1, "name": "Topo - Anúncios de Quebra de Padrão (Cold Traffic)", "format": "Dark Post Video & Carousel"},
            {"stage": 2, "name": "Captura - Landing Page de Alta Conversão com Tese Contrarian", "format": "Opt-in Minimalista"},
            {"stage": 3, "name": "Doutrinação - VSL Cinematográfica de 18 min", "format": "Video Sales Letter + Framework Teardown"},
            {"stage": 4, "name": "Aplicação - Formulário de Qualificação Sniper", "format": "Typeform / CRM Qualification"},
            {"stage": 5, "name": "Fechamento - Sessão Estratégica de Diagnóstico ou Checkout Direto", "format": "Executive Briefing Call"}
        ],
        "traffic_sources": ["Meta Ads (Instagram/Facebook)", "YouTube In-Stream & Search", "Retargeting Google Display"],
        "retargeting_layers": [
            "Visitou LP sem opt-in (Ângulo: Prova Social e Teardown)",
            "Assistiu < 50% da VSL (Ângulo: Resumo do Mecanismo Único)",
            "Assistiu > 75% da VSL sem aplicar (Ângulo: Quebra de Objeção de Tempo/Equipe)",
            "Iniciou aplicação e abandonou (Ângulo: Urgência e Escassez de Turma)"
        ],
        "estimated_cpl": 12.50,
        "estimated_cac": 1250.00,
        "target_roas": 4.5,
        "total_budget": 50000.00,
        
        # Bloco 4: A Stack de Valor
        "core_deliverable": "Acesso vitalício à Plataforma Orion Enterprise + 6 Meses de Acompanhamento Quizenal com Copy Chiefs Seniores + Setup Completo do Ecossistema",
        "bonus_stack": [
            {"name": "Cofre Secreto de 500 Swipe Files Mapeados", "perceived_value": 9997.00},
            {"name": "Templates de VSL Cinematográfica Prontos", "perceived_value": 4997.00},
            {"name": "Script de Atendimento Automatizado para WhatsApp", "perceived_value": 3997.00},
            {"name": "Imersão Presencial de 2 Dias para o Especialista", "perceived_value": 12000.00}
        ],
        "total_perceived_value": 65991.00,
        "scarcity_element": "Apenas 15 vagas por coorte trimestral devido ao acompanhamento individualizado de arquitetura.",
        "urgency_element": "Condição de bônus presencial válida apenas para as primeiras 48 horas de abertura do lote.",
        "risk_reversal": "Diagnóstico prévio: se na primeira sessão nossa equipe identificar que o seu negócio não possui alavancagem para o método, o contrato é cancelado com reembolso integral no ato.",
        "social_proof_assets": [
            {"type": "Estudo de Caso em Vídeo", "client": "Empresa Alpha B2B", "result": "De R$ 40k para R$ 220k/mês em 90 dias"},
            {"type": "Print de Faturamento e ROAS", "client": "Dr. Mentor", "result": "ROAS 6.8x com R$ 100k investidos"},
            {"type": "Depoimentos em Texto e Áudio", "quantity": 45}
        ],
        
        # Bloco 5: O Especialista
        "specialist_name": "Igor Oliveira",
        "specialist_authority": "Mais de 10 anos desenvolvendo softwares e ecossistemas de inteligência de dados, responsável pela infraestrutura de conversão de múltiplos negócios de 7 e 8 dígitos.",
        "specialist_story": "Começou como engenheiro nos bastidores construindo ferramentas que grandes players usavam sem divulgar. Decidiu abrir o método quando percebeu que o mercado estava sendo enganado por promessas superficiais de dancinhas.",
        "specialist_philosophy": "Marketing sem arquitetura de produto é mero ruído. Quem não constrói fosso competitivo em torno dos dados e da retenção será expulso do mercado pelo aumento inevitável do tráfego.",
        "specialist_archetype": "o_arquiteto",
        "communication_style": "Direto, cirúrgico, analítico, fundamentado em dados e métricas reais, com tom de desabafo estratégico contra o amadorismo.",
        
        # Bloco 6: Cronograma e Metas
        "campaign_name": "Lançamento Q4 - Dominação Orion 8D",
        "warmup_start": datetime.now(timezone.utc),
        "traffic_start": datetime.now(timezone.utc) + timedelta(days=7),
        "launch_event_date": datetime.now(timezone.utc) + timedelta(days=21),
        "cart_open": datetime.now(timezone.utc) + timedelta(days=21),
        "cart_close": datetime.now(timezone.utc) + timedelta(days=28),
        "content_frequency": {
            "aquecimento": "1 Reel + 1 Carrossel Técnico por dia",
            "semana_evento": "2 Reels de Contexto + Live de Aprofundamento",
            "carrinho_aberto": "3 Peças diárias com foco em Objeções e Estudos de Caso"
        },
        "revenue_goal": 300000.00,
        "leads_goal": 4000,
        "conversion_rate_target": 2.5,
        
        # Bloco 7: Inteligência Competitiva e Contexto de Mercado
        "market_temperature": "saturado",
        "top_competitors": [
            {"name": "Gurus Tradicionais de Lançamento", "weakness": "Método cansativo, dependência de lives diárias e queima de audiência", "strength": "Grande audiência no Instagram"},
            {"name": "Agências de Tráfego Genéricas", "weakness": "Não entendem de copy nem de produto, focam apenas em cliques vazios", "strength": "Preço baixo"}
        ],
        "market_narrative": "Todo mundo diz: 'Grave 5 reels por dia, use áudios em alta e faça dancinhas para atrair clientes'.",
        "counter_narrative": "A verdade é que volume cego de conteúdo atrai apenas curiosos sem dinheiro. O cliente de alto ticket é atraído por densidade de argumento, prova estrutural e assimetria de mercado.",
        "seasonal_context": "Momento de planejamento de final de ano onde empresários buscam estruturar sua máquina para o próximo ano fiscal.",
        "intent_tags": ["MACRO_DIRECT_SALES", "MACRO_AUTHORITY", "ARC_OBJECTION_KILLER", "ARC_CASE_STUDY", "TONE_ACADEMIC"]
    }
    
    # 2. Validação Pydantic
    pydantic_briefing = CampaignBriefingCreate(**briefing_payload)
    print("✅ Validação Pydantic (CampaignBriefingCreate) passou com sucesso!")
    
    # 3. Criação ou Atualização da Campaign
    campaign = Campaign(
        tenant_id=tenant_id,
        name=pydantic_briefing.campaign_name,
        objective=pydantic_briefing.transformation_promise,
        status="planejamento",
        campaign_type=pydantic_briefing.funnel_model,
        budget=pydantic_briefing.total_budget,
        start_date=pydantic_briefing.warmup_start,
        end_date=pydantic_briefing.cart_close
    )
    db.add(campaign)
    db.flush()
    print(f"✅ Campanha criada no banco (ID: {campaign.id}, Nome: '{campaign.name}')")
    
    # 4. Criação dos CampaignGoals
    goal_rev = CampaignGoal(
        campaign_id=campaign.id,
        metric_name="Faturamento",
        target_value=pydantic_briefing.revenue_goal,
        unit="BRL",
        deadline=pydantic_briefing.cart_close
    )
    goal_leads = CampaignGoal(
        campaign_id=campaign.id,
        metric_name="Leads",
        target_value=float(pydantic_briefing.leads_goal),
        unit="QTD",
        deadline=pydantic_briefing.launch_event_date
    )
    db.add_all([goal_rev, goal_leads])
    db.flush()
    print(f"✅ Metas institucionais criadas (Faturamento: R$ {pydantic_briefing.revenue_goal:,.2f} | Leads: {pydantic_briefing.leads_goal})")
    
    # 5. Criação do CampaignBriefing
    briefing_orm = CampaignBriefing(
        campaign_id=campaign.id,
        tenant_id=tenant_id,
        **pydantic_briefing.model_dump()
    )
    db.add(briefing_orm)
    db.commit()
    db.refresh(briefing_orm)
    db.refresh(campaign)
    
    print(f"✅ CampaignBriefing de 8-Dígitos persistido com sucesso! (ID: {briefing_orm.id})")
    
    # 6. Teste de Leitura e Serialização de Resposta
    briefing_from_db = db.query(CampaignBriefing).filter(CampaignBriefing.id == briefing_orm.id).first()
    response_dto = CampaignBriefingResponse.model_validate(briefing_from_db)
    
    print("\n" + "=" * 60)
    print("📊 RESUMO DO BRIEFING CARREGADO DO POSTGRESQL:")
    print("=" * 60)
    print(f"• Oferta: {response_dto.offer_name} ({response_dto.offer_type.upper()}) - R$ {response_dto.price_point:,.2f}")
    print(f"• Mecanismo Único: {response_dto.unique_mechanism}")
    print(f"• Promessa: {response_dto.transformation_promise}")
    print(f"• Modelo de Funil: {response_dto.funnel_model.upper()} com {len(response_dto.funnel_stages)} etapas")
    print(f"• Falsas Crenças Mapeadas: {len(response_dto.false_beliefs)}")
    print(f"• Objeções Letais: {len(response_dto.lethal_objections)}")
    print(f"• Valor Percebido Total (Stack): R$ {response_dto.total_perceived_value:,.2f}")
    print(f"• Especialista: {response_dto.specialist_name} ({response_dto.specialist_archetype})")
    print(f"• Meta Financeira: R$ {response_dto.revenue_goal:,.2f} (ROAS {response_dto.target_roas}x)")
    print(f"• Tags Omni-Taxonomia: {response_dto.intent_tags}")
    print("=" * 60)
    print("🎉 PASSO 1 TOTALMENTE CONCLUÍDO E VALIDADO COM SUCESSO!\n")
    
    db.close()

if __name__ == "__main__":
    run_test()
