"""
MARCO ZERO — Biblioteca Parametrizada de Ciclos de Venda e Cronogramas de Campanha (Fase 1).

Atende às Regras #2 e #3 do Motor de Planejamento (`plano_estudio_planejamento_marco_zero.md`):
- Ciclos modelados com rigor científico (Jeff Walker PLF, Binet & Field, Eugene Schwartz, Cialdini):
  1. `consultivo` (Serviço Consultivo, B2B, Clínicas, Alto Ticket — 30 dias)
  2. `perpetuo` (Infoproduto / Funil Evergreen — 28 dias)
  3. `lancamento_semente` (Seed Launch de Validação — 28 dias)
  4. `lancamento_classico` (Product Launch Formula Completo: PPL + CPLs + Carrinho — 42 dias)
  5. `recorrencia` (Assinatura, Comunidade, SaaS, Clube — 30 dias)
  6. `sazonal` (Data Comemorativa / Varejo / Condição Especial — 28 dias)

Permite instanciar qualquer ciclo para frente (`anchor_mode="start"`), ancorado na abertura de
carrinho (`anchor_mode="open_cart"`) ou ancorado de trás para frente na data-limite comercial
(`anchor_mode="event_end"`, ex.: Dia das Mães, Natal, Prazo IRPF).
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from modules.studio.domain_vocabulary import (
    AwarenessStage,
    BusinessModelArchetype,
    CampaignPhase,
    CampaignType,
    CialdiniLever,
    ContentTier,
    StudioFormat,
)


SALES_CYCLES_LIBRARY: Dict[str, Dict[str, Any]] = {
    "consultivo": {
        "code": "consultivo",
        "name": "Ciclo Consultivo & Agenda de Alto Valor (30 dias)",
        "summary": "Ideal para consultorias, B2B, clínicas médicas, escritórios jurídicos e mentorias individuais. Constrói diagnóstico e prova antes de abrir vagas na agenda.",
        "compatible_business_models": [
            BusinessModelArchetype.CONSULTATIVE_B2B.value,
            BusinessModelArchetype.HIGH_TICKET_AUTHORITY.value,
            BusinessModelArchetype.LOCAL_SERVICE.value,
        ],
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "total_duration_days": 30,
        "default_brand_pct": 50,
        "default_activation_pct": 50,
        "phases": [
            {
                "phase": CampaignPhase.WARMUP.value,
                "label_pt": "1. Diagnóstico de Sintomas & CEPs",
                "duration_days": 7,
                "brand_pct": 80,
                "activation_pct": 20,
                "dominant_awareness": AwarenessStage.PROBLEM_AWARE.value,
                "dominant_tier": ContentTier.HELP.value,
                "recommended_formats": [StudioFormat.REELS.value, StudioFormat.CARROSSEL.value],
                "recommended_cialdini": CialdiniLever.AUTHORITY.value,
                "primary_kpi": "reach",
                "editorial_goal": "Nomear com precisão cirúrgica o problema cotidiano que o cliente sente mas diagnostica errado.",
            },
            {
                "phase": CampaignPhase.EDUCATE.value,
                "label_pt": "2. Desconstrução do Caminho Comum & Tese Autoral",
                "duration_days": 8,
                "brand_pct": 65,
                "activation_pct": 35,
                "dominant_awareness": AwarenessStage.SOLUTION_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.POST_ESTATICO.value],
                "recommended_cialdini": CialdiniLever.AUTHORITY.value,
                "primary_kpi": "saves_per_reach_pct",
                "editorial_goal": "Explicar por que soluções amadoras falham e apresentar os pilares do Mecanismo Único.",
            },
            {
                "phase": CampaignPhase.PROVE.value,
                "label_pt": "3. Bastidores Reais, Estudos de Caso & Critérios",
                "duration_days": 8,
                "brand_pct": 50,
                "activation_pct": 50,
                "dominant_awareness": AwarenessStage.PRODUCT_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.SOCIAL_PROOF.value,
                "primary_kpi": "dm_conversations",
                "editorial_goal": "Eliminar o medo de errar mostrando antes/depois documentado e como funciona o acompanhamento.",
            },
            {
                "phase": CampaignPhase.OPEN_CART.value,
                "label_pt": "4. Convocação para Sessão de Diagnóstico / Aplicação",
                "duration_days": 7,
                "brand_pct": 25,
                "activation_pct": 75,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [
                    StudioFormat.STORIES.value,
                    StudioFormat.ANUNCIO_META.value,
                    StudioFormat.CARTA_VENDAS.value,
                ],
                "recommended_cialdini": CialdiniLever.SCARCITY.value,
                "primary_kpi": "scheduled_meetings",
                "editorial_goal": "Abrir número real e limitado de horários na agenda com filtro claro de quem é elegível.",
            },
        ],
    },

    "perpetuo": {
        "code": "perpetuo",
        "name": "Ciclo Perpétuo Evergreen (28 dias)",
        "summary": "Motor contínuo em 4 semanas para cursos, infoprodutos perpétuos e serviços padronizados: renova audiência fria toda semana 1 e colhe picos previsíveis na semana 4.",
        "compatible_business_models": [
            BusinessModelArchetype.PERPETUAL_INFOPRODUCT.value,
            BusinessModelArchetype.LOCAL_SERVICE.value,
        ],
        "recommended_campaign_type": CampaignType.PERPETUAL.value,
        "total_duration_days": 28,
        "default_brand_pct": 60,
        "default_activation_pct": 40,
        "phases": [
            {
                "phase": CampaignPhase.WARMUP.value,
                "label_pt": "Semana 1 · Aquisição de Novos Seguidores (Alcance)",
                "duration_days": 7,
                "brand_pct": 80,
                "activation_pct": 20,
                "dominant_awareness": AwarenessStage.UNAWARE.value,
                "dominant_tier": ContentTier.HELP.value,
                "recommended_formats": [StudioFormat.REELS.value, StudioFormat.POST_ESTATICO.value],
                "recommended_cialdini": CialdiniLever.LIKING.value,
                "primary_kpi": "net_new_followers",
                "editorial_goal": "Expandir penetração em não-seguidores através de situações de entrada (CEPs) amplas.",
            },
            {
                "phase": CampaignPhase.EDUCATE.value,
                "label_pt": "Semana 2 · Elevação de Consciência & Mecanismo",
                "duration_days": 7,
                "brand_pct": 70,
                "activation_pct": 30,
                "dominant_awareness": AwarenessStage.SOLUTION_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.REELS.value],
                "recommended_cialdini": CialdiniLever.AUTHORITY.value,
                "primary_kpi": "saves_per_reach_pct",
                "editorial_goal": "Conectar a dor da audiência nova ao método proprietário da marca.",
            },
            {
                "phase": CampaignPhase.PROVE.value,
                "label_pt": "Semana 3 · Demonstração Prática & Quebra de Objeções",
                "duration_days": 7,
                "brand_pct": 55,
                "activation_pct": 45,
                "dominant_awareness": AwarenessStage.PRODUCT_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.SOCIAL_PROOF.value,
                "primary_kpi": "link_clicks",
                "editorial_goal": "Responder às 3 maiores objeções (tempo, dinheiro, 'será que funciona para mim?').",
            },
            {
                "phase": CampaignPhase.OPEN_CART.value,
                "label_pt": "Semana 4 · Pico Mensal de Ativação Direta",
                "duration_days": 7,
                "brand_pct": 35,
                "activation_pct": 65,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [
                    StudioFormat.ANUNCIO_META.value,
                    StudioFormat.STORIES.value,
                    StudioFormat.CARTA_VENDAS.value,
                ],
                "recommended_cialdini": CialdiniLever.COMMITMENT.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Converter a audiência aquecida nas 3 semanas anteriores com incentivo real de decisão.",
            },
        ],
    },

    "lancamento_semente": {
        "code": "lancamento_semente",
        "name": "Lançamento Semente / Validação de Nova Oferta (28 dias)",
        "summary": "Estrutura enxuta de 4 semanas baseada em Jeff Walker para validar um novo produto, mentoria ou turma fundadora com alta proximidade e baixo risco.",
        "compatible_business_models": [
            BusinessModelArchetype.LAUNCH_INFOPRODUCT.value,
            BusinessModelArchetype.HIGH_TICKET_AUTHORITY.value,
        ],
        "recommended_campaign_type": CampaignType.LAUNCH_SEED.value,
        "total_duration_days": 28,
        "default_brand_pct": 55,
        "default_activation_pct": 45,
        "phases": [
            {
                "phase": CampaignPhase.WARMUP.value,
                "label_pt": "1. Pesquisa de Campo & Lista de Interessados",
                "duration_days": 7,
                "brand_pct": 75,
                "activation_pct": 25,
                "dominant_awareness": AwarenessStage.PROBLEM_AWARE.value,
                "dominant_tier": ContentTier.HELP.value,
                "recommended_formats": [StudioFormat.STORIES.value, StudioFormat.REELS.value],
                "recommended_cialdini": CialdiniLever.COMMITMENT.value,
                "primary_kpi": "qualified_leads",
                "editorial_goal": "Co-criar a pauta com a audiência e captar interessados para um encontro fechado.",
            },
            {
                "phase": CampaignPhase.EDUCATE.value,
                "label_pt": "2. Aquecimento Temático da Nova Oportunidade",
                "duration_days": 10,
                "brand_pct": 65,
                "activation_pct": 35,
                "dominant_awareness": AwarenessStage.SOLUTION_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.REELS.value],
                "recommended_cialdini": CialdiniLever.RECIPROCITY.value,
                "primary_kpi": "qualified_leads",
                "editorial_goal": "Entregar vitórias antecipadas e aumentar comparecimento para a aula ao vivo.",
            },
            {
                "phase": CampaignPhase.PROVE.value,
                "label_pt": "3. Encontro Semente Ao Vivo (Oportunidade + Mapa)",
                "duration_days": 4,
                "brand_pct": 50,
                "activation_pct": 50,
                "dominant_awareness": AwarenessStage.PRODUCT_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.STORIES.value, StudioFormat.CARTA_VENDAS.value],
                "recommended_cialdini": CialdiniLever.AUTHORITY.value,
                "primary_kpi": "link_clicks",
                "editorial_goal": "Conduzir a aula ao vivo mostrando o mapa completo e revelando a Turma Fundadora.",
            },
            {
                "phase": CampaignPhase.OPEN_CART.value,
                "label_pt": "4. Inscrições Abertas · Condição de Fundador",
                "duration_days": 4,
                "brand_pct": 30,
                "activation_pct": 70,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.STORIES.value, StudioFormat.ANUNCIO_META.value],
                "recommended_cialdini": CialdiniLever.SOCIAL_PROOF.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Apresentar stack de valor, garantia e acompanhamento próximo da primeira turma.",
            },
            {
                "phase": CampaignPhase.CLOSE_CART.value,
                "label_pt": "5. Fechamento de Vagas & Contorno de Objeções",
                "duration_days": 3,
                "brand_pct": 20,
                "activation_pct": 80,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.STORIES.value, StudioFormat.ANUNCIO_META.value],
                "recommended_cialdini": CialdiniLever.SCARCITY.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Fechar inscrições no horário prometido com ética e urgência real.",
            },
        ],
    },

    "lancamento_classico": {
        "code": "lancamento_classico",
        "name": "Lançamento Clássico PLF (42 dias / 6 semanas)",
        "summary": "Sequência completa da Product Launch Formula (PPL -> Aquecimento -> CPL 1/2/3 -> Abertura -> Fechamento -> Pós-Lançamento) para picos de faturamento.",
        "compatible_business_models": [
            BusinessModelArchetype.LAUNCH_INFOPRODUCT.value,
            BusinessModelArchetype.HIGH_TICKET_AUTHORITY.value,
            BusinessModelArchetype.SEASONAL_RETAIL.value,
        ],
        "recommended_campaign_type": CampaignType.LAUNCH_CLASSIC.value,
        "total_duration_days": 42,
        "default_brand_pct": 60,
        "default_activation_pct": 40,
        "phases": [
            {
                "phase": CampaignPhase.WARMUP.value,
                "label_pt": "Semanas 1-2 · Pré-Pré-Lançamento (PPL) & Captação",
                "duration_days": 14,
                "brand_pct": 80,
                "activation_pct": 20,
                "dominant_awareness": AwarenessStage.PROBLEM_AWARE.value,
                "dominant_tier": ContentTier.HELP.value,
                "recommended_formats": [StudioFormat.REELS.value, StudioFormat.ANUNCIO_META.value],
                "recommended_cialdini": CialdiniLever.RECIPROCITY.value,
                "primary_kpi": "qualified_leads",
                "editorial_goal": "Captar leads qualificados com anúncios e conteúdos de descoberta ancorados na Grande Ideia.",
            },
            {
                "phase": CampaignPhase.EDUCATE.value,
                "label_pt": "Semana 3 · Aquecimento de Inscritos & Quebra de Mitos",
                "duration_days": 7,
                "brand_pct": 70,
                "activation_pct": 30,
                "dominant_awareness": AwarenessStage.SOLUTION_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.AUTHORITY.value,
                "primary_kpi": "sends_per_reach_pct",
                "editorial_goal": "Remover falsas crenças antes do evento para elevar comparecimento na Aula 1.",
            },
            {
                "phase": CampaignPhase.PROVE.value,
                "label_pt": "Semana 4 · Série de Pré-Lançamento (CPL 1, CPL 2 e CPL 3)",
                "duration_days": 7,
                "brand_pct": 50,
                "activation_pct": 50,
                "dominant_awareness": AwarenessStage.PRODUCT_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.REELS.value, StudioFormat.CARROSSEL.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.SOCIAL_PROOF.value,
                "primary_kpi": "link_clicks",
                "editorial_goal": "Conduzir a tríade Oportunidade -> Transformação -> Experiência de Propriedade.",
            },
            {
                "phase": CampaignPhase.OPEN_CART.value,
                "label_pt": "Semana 5 (Início) · Abertura de Carrinho & Bônus de Velocidade",
                "duration_days": 5,
                "brand_pct": 30,
                "activation_pct": 70,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [
                    StudioFormat.CARTA_VENDAS.value,
                    StudioFormat.STORIES.value,
                    StudioFormat.ANUNCIO_META.value,
                ],
                "recommended_cialdini": CialdiniLever.SCARCITY.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Converter os decididos nas primeiras 48h com Carta de Vendas, bônus e garantia explícita.",
            },
            {
                "phase": CampaignPhase.CLOSE_CART.value,
                "label_pt": "Semana 5 (Fim) · Objeções Letais & Última Chamada",
                "duration_days": 4,
                "brand_pct": 20,
                "activation_pct": 80,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.STORIES.value, StudioFormat.ANUNCIO_META.value],
                "recommended_cialdini": CialdiniLever.SCARCITY.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Destravar indecisos com estudos de caso específicos e encerramento real do carrinho.",
            },
            {
                "phase": CampaignPhase.RETAIN.value,
                "label_pt": "Semana 6 · Onboarding Público & Colheita de Depoimentos",
                "duration_days": 5,
                "brand_pct": 70,
                "activation_pct": 30,
                "dominant_awareness": AwarenessStage.PROBLEM_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.STORIES.value, StudioFormat.POST_ESTATICO.value],
                "recommended_cialdini": CialdiniLever.UNITY.value,
                "primary_kpi": "saves_per_reach_pct",
                "editorial_goal": "Celebrar novos membros, gerar efeito de comunidade e preparar lista de espera do próximo ciclo.",
            },
        ],
    },

    "recorrencia": {
        "code": "recorrencia",
        "name": "Ciclo de Recorrência, Assinatura & Comunidade (30 dias)",
        "summary": "Desenhado para SaaS, clubes de assinatura, comunidades e contratos recorrentes: equilibra aquisição constante com rituais de retenção e upgrade anual.",
        "compatible_business_models": [
            BusinessModelArchetype.RECURRING_SAAS_CLUB.value,
        ],
        "recommended_campaign_type": CampaignType.RETENTION_MONETIZATION.value,
        "total_duration_days": 30,
        "default_brand_pct": 60,
        "default_activation_pct": 40,
        "phases": [
            {
                "phase": CampaignPhase.WARMUP.value,
                "label_pt": "1. Custo do Improviso vs. Acesso Contínuo",
                "duration_days": 8,
                "brand_pct": 75,
                "activation_pct": 25,
                "dominant_awareness": AwarenessStage.PROBLEM_AWARE.value,
                "dominant_tier": ContentTier.HELP.value,
                "recommended_formats": [StudioFormat.REELS.value, StudioFormat.CARROSSEL.value],
                "recommended_cialdini": CialdiniLever.AUTHORITY.value,
                "primary_kpi": "reach",
                "editorial_goal": "Mostrar quanto tempo e dinheiro o público perde tentando montar tudo do zero sozinho.",
            },
            {
                "phase": CampaignPhase.PROVE.value,
                "label_pt": "2. Tour por Dentro & Vitórias Rápidas dos Membros",
                "duration_days": 8,
                "brand_pct": 60,
                "activation_pct": 40,
                "dominant_awareness": AwarenessStage.PRODUCT_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.SOCIAL_PROOF.value,
                "primary_kpi": "link_clicks",
                "editorial_goal": "Tornar tangível o entregável recorrente (ferramentas, encontros, templates ou software).",
            },
            {
                "phase": CampaignPhase.OPEN_CART.value,
                "label_pt": "3. Convite Direto & Ancoragem do Plano Anual",
                "duration_days": 7,
                "brand_pct": 35,
                "activation_pct": 65,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.ANUNCIO_META.value, StudioFormat.CARTA_VENDAS.value],
                "recommended_cialdini": CialdiniLever.RECIPROCITY.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Converter novos assinantes destacando o custo diário irrisório frente ao retorno.",
            },
            {
                "phase": CampaignPhase.RETAIN.value,
                "label_pt": "4. Ritual da Comunidade & Destaque de Membros",
                "duration_days": 7,
                "brand_pct": 70,
                "activation_pct": 30,
                "dominant_awareness": AwarenessStage.SOLUTION_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.POST_ESTATICO.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.UNITY.value,
                "primary_kpi": "sends_per_reach_pct",
                "editorial_goal": "Fortalecer identidade de grupo (Unidade), reduzir cancelamentos e estimular indicações.",
            },
        ],
    },

    "sazonal": {
        "code": "sazonal",
        "name": "Campanha Sazonal & Data Comemorativa (28 dias)",
        "summary": "ancorada em uma data comercial real do calendário (ex.: Dia das Mães, Semana do Consumidor, Natal, Prazo IRPF), preparando a demanda antes da concorrência.",
        "compatible_business_models": [
            BusinessModelArchetype.SEASONAL_RETAIL.value,
            BusinessModelArchetype.LOCAL_SERVICE.value,
            BusinessModelArchetype.PERPETUAL_INFOPRODUCT.value,
        ],
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "total_duration_days": 28,
        "default_brand_pct": 55,
        "default_activation_pct": 45,
        "phases": [
            {
                "phase": CampaignPhase.WARMUP.value,
                "label_pt": "1. Antecipação Sazonal & Lista Prioritária",
                "duration_days": 10,
                "brand_pct": 75,
                "activation_pct": 25,
                "dominant_awareness": AwarenessStage.PROBLEM_AWARE.value,
                "dominant_tier": ContentTier.HELP.value,
                "recommended_formats": [StudioFormat.REELS.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.RECIPROCITY.value,
                "primary_kpi": "qualified_leads",
                "editorial_goal": "Despertar o gatilho da data com antecedência e abrir lista VIP antes da guerra de preços.",
            },
            {
                "phase": CampaignPhase.PROVE.value,
                "label_pt": "2. Guia de Escolha, Curadoria & Prova Social",
                "duration_days": 8,
                "brand_pct": 55,
                "activation_pct": 45,
                "dominant_awareness": AwarenessStage.PRODUCT_AWARE.value,
                "dominant_tier": ContentTier.HUB.value,
                "recommended_formats": [StudioFormat.CARROSSEL.value, StudioFormat.REELS.value],
                "recommended_cialdini": CialdiniLever.SOCIAL_PROOF.value,
                "primary_kpi": "saves_per_reach_pct",
                "editorial_goal": "Facilitar a decisão de compra mostrando comparativos, kits ou condições preparadas.",
            },
            {
                "phase": CampaignPhase.OPEN_CART.value,
                "label_pt": "3. Abertura Oficial da Condição Sazonal",
                "duration_days": 6,
                "brand_pct": 30,
                "activation_pct": 70,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.ANUNCIO_META.value, StudioFormat.STORIES.value],
                "recommended_cialdini": CialdiniLever.SCARCITY.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Liberar a oferta sazonal primeiro para a lista VIP e em seguida para o perfil aberto.",
            },
            {
                "phase": CampaignPhase.CLOSE_CART.value,
                "label_pt": "4. Prazo Final Logístico / Encerramento na Data",
                "duration_days": 4,
                "brand_pct": 20,
                "activation_pct": 80,
                "dominant_awareness": AwarenessStage.MOST_AWARE.value,
                "dominant_tier": ContentTier.HERO.value,
                "recommended_formats": [StudioFormat.STORIES.value, StudioFormat.POST_ESTATICO.value],
                "recommended_cialdini": CialdiniLever.SCARCITY.value,
                "primary_kpi": "closed_sales_brl",
                "editorial_goal": "Comunicar prazo real de entrega/agenda e encerrar a condição pontualmente na data-âncora.",
            },
        ],
    },
}


DEFAULT_CYCLE_BY_BUSINESS_MODEL: Dict[BusinessModelArchetype, str] = {
    BusinessModelArchetype.CONSULTATIVE_B2B: "consultivo",
    BusinessModelArchetype.HIGH_TICKET_AUTHORITY: "consultivo",
    BusinessModelArchetype.PERPETUAL_INFOPRODUCT: "perpetuo",
    BusinessModelArchetype.LAUNCH_INFOPRODUCT: "lancamento_classico",
    BusinessModelArchetype.RECURRING_SAAS_CLUB: "recorrencia",
    BusinessModelArchetype.SEASONAL_RETAIL: "sazonal",
    BusinessModelArchetype.LOCAL_SERVICE: "consultivo",
}


def list_sales_cycles() -> List[Dict[str, Any]]:
    """Retorna todos os modelos de ciclos de venda disponíveis na biblioteca."""
    return list(SALES_CYCLES_LIBRARY.values())


def get_sales_cycle(cycle_code: str) -> Dict[str, Any]:
    """Busca um ciclo de venda pelo código canônico."""
    key = (cycle_code or "").strip().lower()
    if key not in SALES_CYCLES_LIBRARY:
        raise ValueError(
            f"Ciclo de venda desconhecido: '{cycle_code}'. Opções válidas: {sorted(SALES_CYCLES_LIBRARY.keys())}"
        )
    return SALES_CYCLES_LIBRARY[key]


def recommend_sales_cycle_for_business(business_model: BusinessModelArchetype) -> Dict[str, Any]:
    """Retorna o ciclo de venda padrão recomendado para um arquétipo de modelo de negócio."""
    code = DEFAULT_CYCLE_BY_BUSINESS_MODEL.get(business_model, "perpetuo")
    return get_sales_cycle(code)


def enrich_sales_cycle_with_market_intel(
    schedule_dict: Dict[str, Any],
    market_intel: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Enriquece um cronograma de ciclo de vendas com recomendações empíricas de oferta (S4):
    bônus para neutralizar dores ABSA, garantia reversora de risco, faixas típicas de preço
    e ângulo de Oceano Azul descoberto no Gap-Field.
    """
    if not market_intel or not isinstance(market_intel, dict):
        return schedule_dict

    enriched = dict(schedule_dict)
    offer_rec = market_intel.get("offer_recommendations") if isinstance(market_intel.get("offer_recommendations"), dict) else {}
    ws_list = market_intel.get("white_spaces") if isinstance(market_intel.get("white_spaces"), list) else []
    top_ws = ws_list[0] if ws_list and isinstance(ws_list[0], dict) else {}

    bonuses = list(offer_rec.get("recommended_bonuses") or offer_rec.get("high_leverage_bonuses") or [])
    guarantee = str(offer_rec.get("recommended_guarantee") or "").strip()
    price_bands = list(offer_rec.get("typical_price_bands") or [])
    guardrail = str(offer_rec.get("regulatory_guardrail") or "").strip()

    enriched["market_offer_stack"] = {
        "recommended_bonuses": bonuses,
        "recommended_guarantee": guarantee,
        "typical_price_bands": price_bands,
        "regulatory_guardrail": guardrail,
        "blue_ocean_hook": str(top_ws.get("blue_ocean_angle") or ""),
        "sophistication_stage": market_intel.get("sophistication_stage", 3),
    }

    new_phases: List[Dict[str, Any]] = []
    for p in enriched.get("phases_schedule") or []:
        p_copy = dict(p)
        if p_copy.get("phase") in {CampaignPhase.PROVE.value, CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
            if bonuses:
                p_copy["recommended_bonuses"] = bonuses[:2]
            if guarantee:
                p_copy["recommended_guarantee"] = guarantee
        new_phases.append(p_copy)
    enriched["phases_schedule"] = new_phases
    return enriched


def instantiate_sales_cycle_schedule(
    cycle_code: str,
    anchor_date: date,
    anchor_mode: str = "start",
    market_intel: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Calcula as datas exatas (`start_date` e `end_date` inclusivos) de cada fase do ciclo:
    - `anchor_mode == "start"`: `anchor_date` é o 1º dia da Fase 1 (`warmup`).
    - `anchor_mode == "open_cart"`: `anchor_date` é o 1º dia da fase `open_cart` (ex.: Black Friday ou abertura de carrinho),
      calculando automaticamente o aquecimento retroativo.
    - `anchor_mode == "event_end"`: `anchor_date` é o último dia da fase `close_cart` (ou última fase comercial,
      ex.: Dia das Mães, Natal), posicionando todas as fases anteriores de trás para frente.
    """
    template = get_sales_cycle(cycle_code)
    phases = template["phases"]
    mode = (anchor_mode or "start").strip().lower()
    if mode not in {"start", "open_cart", "event_end"}:
        raise ValueError(f"anchor_mode inválido: '{anchor_mode}'. Use 'start', 'open_cart' ou 'event_end'.")

    if mode == "start":
        cycle_start = anchor_date
    elif mode == "open_cart":
        days_before_open = 0
        for p in phases:
            if p["phase"] == CampaignPhase.OPEN_CART.value:
                break
            days_before_open += int(p["duration_days"])
        cycle_start = anchor_date - timedelta(days=days_before_open)
    else:
        # event_end: o último dia de close_cart (ou da última fase caso não haja close_cart) coincide com anchor_date
        days_until_close_end = 0
        has_close = any(p["phase"] == CampaignPhase.CLOSE_CART.value for p in phases)
        for p in phases:
            days_until_close_end += int(p["duration_days"])
            if has_close and p["phase"] == CampaignPhase.CLOSE_CART.value:
                break
        cycle_start = anchor_date - timedelta(days=max(0, days_until_close_end - 1))

    scheduled_phases: List[Dict[str, Any]] = []
    cursor = cycle_start
    for idx, p in enumerate(phases, start=1):
        dur = max(1, int(p["duration_days"]))
        p_end = cursor + timedelta(days=dur - 1)
        scheduled_phases.append({
            "step": idx,
            "phase": p["phase"],
            "label_pt": p["label_pt"],
            "start_date": cursor.isoformat(),
            "end_date": p_end.isoformat(),
            "duration_days": dur,
            "brand_pct": p["brand_pct"],
            "activation_pct": p["activation_pct"],
            "dominant_awareness": p["dominant_awareness"],
            "dominant_tier": p["dominant_tier"],
            "recommended_formats": list(p["recommended_formats"]),
            "recommended_cialdini": p["recommended_cialdini"],
            "primary_kpi": p["primary_kpi"],
            "editorial_goal": p["editorial_goal"],
        })
        cursor = p_end + timedelta(days=1)

    cycle_end = cursor - timedelta(days=1)
    base_sched = {
        "cycle_code": template["code"],
        "cycle_name": template["name"],
        "recommended_campaign_type": template["recommended_campaign_type"],
        "anchor_date": anchor_date.isoformat(),
        "anchor_mode": mode,
        "start_date": cycle_start.isoformat(),
        "end_date": cycle_end.isoformat(),
        "total_duration_days": (cycle_end - cycle_start).days + 1,
        "default_brand_pct": template["default_brand_pct"],
        "default_activation_pct": template["default_activation_pct"],
        "phases_schedule": scheduled_phases,
    }
    return enrich_sales_cycle_with_market_intel(base_sched, market_intel)
