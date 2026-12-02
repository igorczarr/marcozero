"""
MARCO ZERO — Vocabulário Canônico, ADRs e Contratos de Domínio do Estúdio v3 (Fase 0).

Este módulo congela a linguagem ubíqua, as máquinas de estado, a calibragem científica
do Mix Marca vs. Ativação (Binet & Field), os papéis por formato (Mosseri / Instagram),
o Dicionário Mínimo de Métricas e a matriz de capacidades por plano comercial.

Decisões Arquiteturais Registradas na Fase 0:
- ADR-001: Métricas híbridas em 3 camadas (Apify/Radar + Meta Graph API opcional + Telemetria/Manual).
- ADR-002: Escopo profundo em Instagram na v1, com schema multi-canal nativo no banco.
- ADR-003: Mix Marca/Ativação dinâmico por modelo de negócio e janela de campanha (60/40, 50/50, 70/30, 30/70).
- ADR-004: Calendário Comercial oficial governado pelo Admin Marco Zero + camada personalizada por tenant.
- ADR-005: Modos Autônomo vs. Agência mapeados nos planos atuais (Pro, Consultoria Anual/Studio e Partner).
"""
from __future__ import annotations

from enum import Enum
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

from pydantic import BaseModel, Field, model_validator


# =====================================================================
# 1. REGISTRO CANÔNICO DE TABELAS (ISOLAMENTO DE LEGADO ORION V1)
# =====================================================================
# Nota de auditoria (Fase 0): `content_plans`, `content_pieces`, `campaigns` e
# `campaign_goals` já existem em `database/models.py` (legado Content Forge / Architect).
# As novas tabelas do Estúdio Marco Zero v3 usam prefixo explícito `studio_*` para
# impedir colisões no MetaData do SQLAlchemy e preservar retrocompatibilidade.

STUDIO_V3_TABLE_NAMES: Dict[str, str] = {
    "ContentPlan": "studio_plans",
    "PlanGoal": "studio_plan_goals",
    "Campaign": "studio_campaigns",
    "CalendarEvent": "studio_calendar_events",
    "PlanItem": "studio_plan_items",
    "ContentAsset": "content_assets",  # Reaproveitado e estendido com FK plan_item_id
    "MetricSnapshot": "studio_metric_snapshots",
    "ApprovalRequest": "studio_approval_requests",
    "WorkspaceMember": "workspace_members",
}


# =====================================================================
# 2. HORIZONTES DE PLANEJAMENTO E HIERARQUIA
# =====================================================================

class PlanHorizon(str, Enum):
    """Os 4 horizontes encadeados do Estúdio Marco Zero v3."""
    HORIZON_12M = "12m"  # Longo prazo (Plano Mestre Anual)
    HORIZON_6M = "6m"    # Médio prazo (Plano Semestral de Ciclos e Lançamentos)
    HORIZON_3M = "3m"    # Curto prazo (Plano Trimestral de Temas, Séries e Mix)
    HORIZON_1M = "1m"    # Imediato (Calendário Tático Mensal peça a peça)


HORIZON_SPECS: Dict[PlanHorizon, Dict[str, Any]] = {
    PlanHorizon.HORIZON_12M: {
        "label_pt": "Longo Prazo · 12 Meses",
        "short_label": "Anual (12m)",
        "duration_months": 12,
        "granularity": "month",
        "parent_horizon": None,
        "child_horizon": PlanHorizon.HORIZON_6M,
        "strategic_question": "Onde queremos chegar em posicionamento, audiência e receita anual?",
    },
    PlanHorizon.HORIZON_6M: {
        "label_pt": "Médio Prazo · 6 Meses",
        "short_label": "Semestral (6m)",
        "duration_months": 6,
        "granularity": "fortnight",
        "parent_horizon": PlanHorizon.HORIZON_12M,
        "child_horizon": PlanHorizon.HORIZON_3M,
        "strategic_question": "Quais ciclos de venda, produtos perpétuos e janelas de lançamento entram?",
    },
    PlanHorizon.HORIZON_3M: {
        "label_pt": "Curto Prazo · 3 Meses",
        "short_label": "Trimestral (3m)",
        "duration_months": 3,
        "granularity": "week",
        "parent_horizon": PlanHorizon.HORIZON_6M,
        "child_horizon": PlanHorizon.HORIZON_1M,
        "strategic_question": "Quais temas, séries Hub, apostas Hero, CEPs e mix Marca/Ativação sustentam a meta?",
    },
    PlanHorizon.HORIZON_1M: {
        "label_pt": "Imediato · 1 Mês",
        "short_label": "Mensal (1m)",
        "duration_months": 1,
        "granularity": "day",
        "parent_horizon": PlanHorizon.HORIZON_3M,
        "child_horizon": None,
        "strategic_question": "Qual conteúdo publicar em cada dia, com qual formato e qual carta do Swipe File?",
    },
}


# =====================================================================
# 3. VOCABULÁRIO CIENTÍFICO DE MARKETING & PERSUASÃO
# =====================================================================

class BusinessModelArchetype(str, Enum):
    """Modelos de negócio para calibragem de ciclo de vendas e Mix Binet & Field (ADR-003)."""
    CONSULTATIVE_B2B = "consultative_b2b"            # Consultoria, agência, software B2B, serviços corporativos
    HIGH_TICKET_AUTHORITY = "high_ticket_authority"  # Mentoria premium, medicina/saúde privada, jurídico, finanças
    PERPETUAL_INFOPRODUCT = "perpetual_infoproduct"  # Curso/produto perpétuo evergreen
    LAUNCH_INFOPRODUCT = "launch_infoproduct"        # Lançamentos digitais (PLF / Semente / Clássico)
    RECURRING_SAAS_CLUB = "recurring_saas_club"      # Assinatura, comunidade paga, SaaS self-service
    SEASONAL_RETAIL = "seasonal_retail"              # E-commerce, varejo, gastronomia, moda, presentes
    LOCAL_SERVICE = "local_service"                  # Clínica local, escritório regional, estética, arquitetura


class ContentRoleFamily(str, Enum):
    """Separação estrutural de Binet & Field (IPA): Construção de Marca vs. Ativação de Vendas."""
    BRAND = "brand"            # Longo prazo: alcance, disponibilidade mental, autoridade, CEPs
    ACTIVATION = "activation"  # Curto prazo: resposta direta, captura de leads, abertura de conversas e vendas


class CampaignType(str, Enum):
    """Arquitetura de campanhas suportadas pelo Motor de Planejamento."""
    PERPETUAL = "perpetual"                        # Funil contínuo evergreen (aquisição + conversão constante)
    LAUNCH_SEED = "launch_seed"                    # Lançamento Semente (validação rápida 3-4 semanas)
    LAUNCH_CLASSIC = "launch_classic"              # Lançamento Clássico PLF (PPL + CPL1/2/3 + Carrinho 4-6 semanas)
    SEASONAL = "seasonal"                          # Campanha ancorada em data comercial (ex.: Black Friday, Dia das Mães)
    AUTHORITY_SPRINT = "authority_sprint"          # Ciclo focado em provas, estudos de caso e posicionamento
    FOLLOWER_SPRINT = "follower_sprint"            # Ciclo de penetração e topo de funil (Byron Sharp / Reels)
    RETENTION_MONETIZATION = "retention_monetization"  # Ascensão de base atual, LTV, indicação e renovação


class CampaignPhase(str, Enum):
    """Fases internas de uma campanha ao longo do calendário."""
    WARMUP = "warmup"          # Aquecimento e ampliação de alcance / CEPs
    EDUCATE = "educate"        # Quebra de falsas crenças e elevação de consciência
    PROVE = "prove"            # Demonstração do mecanismo único, bastidores e provas sociais
    OPEN_CART = "open_cart"    # Abertura de oferta / chamada comercial direta
    CLOSE_CART = "close_cart"  # Urgência real, contorno de objeções letais e fechamento
    RETAIN = "retain"          # Pós-campanha, entrega, colheita de depoimentos e retenção


class CalendarLayer(str, Enum):
    """Camadas combináveis do Calendário Comercial e Sazonal (ADR-004)."""
    NATIONAL_RETAIL = "national_retail"  # Feriados nacionais e grandes marcos do varejo BR (Admin)
    SECTOR_NICHE = "sector_niche"        # Datas específicas por vertical: saúde, finanças, jurídico, etc. (Admin)
    BUSINESS_CYCLE = "business_cycle"    # Sazonalidade econômica: 13º, início de trimestre, volta às aulas (Admin)
    TENANT_CUSTOM = "tenant_custom"      # Datas exclusivas do cliente: lançamento, aniversário, evento (Cliente/Agência)


class StudioChannel(str, Enum):
    """Canais modelados no banco (ADR-002: Instagram ativo na v1; demais prontos para expansão)."""
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"
    TIKTOK = "tiktok"
    YOUTUBE = "youtube"
    WHATSAPP = "whatsapp"
    EMAIL = "email"


V1_ACTIVE_CHANNELS: FrozenSet[StudioChannel] = frozenset({StudioChannel.INSTAGRAM})


class StudioFormat(str, Enum):
    """Formatos oficiais da v1 no ecossistema Instagram + Conversão."""
    REELS = "reels"
    CARROSSEL = "carrossel"
    POST_ESTATICO = "post_estatico"
    STORIES = "stories"
    ANUNCIO_META = "anuncio_meta"
    CARTA_VENDAS = "carta_vendas"


FORMAT_PLATFORM_SPECS: Dict[StudioFormat, Dict[str, Any]] = {
    StudioFormat.REELS: {
        "label_pt": "Reels",
        "channel": StudioChannel.INSTAGRAM,
        "platform_role": "Descoberta em não-seguidores e penetração de marca",
        "primary_signals": ["watch_time", "sends_per_reach_pct", "net_new_followers"],
        "default_family": ContentRoleFamily.BRAND,
        "swipe_deliverable_key": "reels_template",
    },
    StudioFormat.CARROSSEL: {
        "label_pt": "Carrossel (até 12 slides)",
        "channel": StudioChannel.INSTAGRAM,
        "platform_role": "Profundidade argumentativa, salvamentos e construção de autoridade",
        "primary_signals": ["saves_per_reach_pct", "sends_per_reach_pct", "reach"],
        "default_family": ContentRoleFamily.BRAND,
        "swipe_deliverable_key": "carousel_template",
    },
    StudioFormat.POST_ESTATICO: {
        "label_pt": "Post Estático / Gráfico Editorial",
        "channel": StudioChannel.INSTAGRAM,
        "platform_role": "Tese sintética de posicionamento, prova rápida ou comunicado direto",
        "primary_signals": ["saves_per_reach_pct", "sends_per_reach_pct"],
        "default_family": ContentRoleFamily.BRAND,
        "swipe_deliverable_key": "five_hooks",
    },
    StudioFormat.STORIES: {
        "label_pt": "Sequência de Stories",
        "channel": StudioChannel.INSTAGRAM,
        "platform_role": "Proximidade diária, qualificação de audiência quente e abertura de Direct",
        "primary_signals": ["dm_conversations", "keyword_triggers", "link_clicks"],
        "default_family": ContentRoleFamily.ACTIVATION,
        "swipe_deliverable_key": "offer_engineering",
    },
    StudioFormat.ANUNCIO_META: {
        "label_pt": "Anúncio (Tráfego / Resposta Direta)",
        "channel": StudioChannel.INSTAGRAM,
        "platform_role": "Aquisição previsível de leads/clientes e distribuição forçada da oferta",
        "primary_signals": ["link_clicks", "qualified_leads", "closed_sales_brl"],
        "default_family": ContentRoleFamily.ACTIVATION,
        "swipe_deliverable_key": "ad_template",
    },
    StudioFormat.CARTA_VENDAS: {
        "label_pt": "Carta de Vendas / Página de Conversão",
        "channel": StudioChannel.INSTAGRAM,
        "platform_role": "Fechamento estruturado com Grande Ideia, Mecanismo Único, Oferta e Garantia",
        "primary_signals": ["qualified_leads", "scheduled_meetings", "closed_sales_brl"],
        "default_family": ContentRoleFamily.ACTIVATION,
        "swipe_deliverable_key": "big_idea",
    },
}


class ContentTier(str, Enum):
    """Arquitetura editorial Hero / Hub / Help (Google / CoSchedule)."""
    HERO = "hero"  # Grandes marcos e campanhas-âncora (10% do esforço, alto impacto)
    HUB = "hub"    # Séries autorais recorrentes com nome próprio (30% do esforço, hábito)
    HELP = "help"  # Conteúdo utilitário ligado a dúvidas reais e CEPs (60% do esforço, descoberta contínua)


HERO_HUB_HELP_DEFAULT_RATIO: Dict[ContentTier, int] = {
    ContentTier.HERO: 10,
    ContentTier.HUB: 30,
    ContentTier.HELP: 60,
}


class AwarenessStage(str, Enum):
    """Os 5 níveis de consciência de Eugene Schwartz (*Breakthrough Advertising*)."""
    UNAWARE = "unaware"                # 1. Inconsciente
    PROBLEM_AWARE = "problem_aware"    # 2. Consciente do Problema
    SOLUTION_AWARE = "solution_aware"  # 3. Consciente da Solução
    PRODUCT_AWARE = "product_aware"    # 4. Consciente do Produto
    MOST_AWARE = "most_aware"          # 5. Mais Consciente (pronto para oferta direta)


class CialdiniLever(str, Enum):
    """Alavancas clássicas de influência persuasiva (Robert Cialdini)."""
    AUTHORITY = "authority"
    SOCIAL_PROOF = "social_proof"
    RECIPROCITY = "reciprocity"
    SCARCITY = "scarcity"
    COMMITMENT = "commitment"
    LIKING = "liking"
    UNITY = "unity"


# =====================================================================
# 4. CICLO DE VIDA DO PLANO, DAS PEÇAS E DE APROVAÇÃO (AUTÔNOMO & AGÊNCIA)
# =====================================================================

class PlanStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class PlanItemStatus(str, Enum):
    """Máquina de estados unificada de cada item do calendário até a publicação rastreada."""
    PLANNED = "planned"                      # Pauta definida no calendário (ainda sem roteiro redigido)
    BRIEFING = "briefing"                    # Em preparação de insumos / direção criativa
    DRAFTING = "drafting"                    # Roteiro/legenda em confecção no Estúdio
    IN_REVIEW = "in_review"                  # Aguardando aprovação interna ou do cliente (link público/PDF)
    CHANGES_REQUESTED = "changes_requested"  # Revisor pediu ajustes específicos na peça
    APPROVED = "approved"                    # Aprovado formalmente para agendamento/postagem
    SCHEDULED = "scheduled"                  # Data e horário confirmados na fila
    READY_MONITORING = "ready_monitoring"    # Compatível com o Radar à Espreita ("Conteúdo Pronto")
    PUBLISHED = "published"                  # Publicado e reconciliado com métricas reais
    ARCHIVED = "archived"                    # Cancelado ou substituído


ALLOWED_ITEM_TRANSITIONS: Dict[PlanItemStatus, FrozenSet[PlanItemStatus]] = {
    PlanItemStatus.PLANNED: frozenset({
        PlanItemStatus.BRIEFING, PlanItemStatus.DRAFTING, PlanItemStatus.ARCHIVED,
    }),
    PlanItemStatus.BRIEFING: frozenset({
        PlanItemStatus.PLANNED, PlanItemStatus.DRAFTING, PlanItemStatus.ARCHIVED,
    }),
    PlanItemStatus.DRAFTING: frozenset({
        PlanItemStatus.IN_REVIEW, PlanItemStatus.APPROVED, PlanItemStatus.READY_MONITORING, PlanItemStatus.ARCHIVED,
    }),
    PlanItemStatus.IN_REVIEW: frozenset({
        PlanItemStatus.CHANGES_REQUESTED, PlanItemStatus.APPROVED, PlanItemStatus.DRAFTING,
    }),
    PlanItemStatus.CHANGES_REQUESTED: frozenset({
        PlanItemStatus.DRAFTING, PlanItemStatus.IN_REVIEW, PlanItemStatus.ARCHIVED,
    }),
    PlanItemStatus.APPROVED: frozenset({
        PlanItemStatus.SCHEDULED, PlanItemStatus.READY_MONITORING, PlanItemStatus.PUBLISHED, PlanItemStatus.DRAFTING,
    }),
    PlanItemStatus.SCHEDULED: frozenset({
        PlanItemStatus.READY_MONITORING, PlanItemStatus.PUBLISHED, PlanItemStatus.APPROVED,
    }),
    PlanItemStatus.READY_MONITORING: frozenset({
        PlanItemStatus.PUBLISHED, PlanItemStatus.DRAFTING, PlanItemStatus.ARCHIVED,
    }),
    PlanItemStatus.PUBLISHED: frozenset({
        PlanItemStatus.ARCHIVED,
    }),
    PlanItemStatus.ARCHIVED: frozenset({
        PlanItemStatus.PLANNED, PlanItemStatus.DRAFTING,
    }),
}


def can_transition_item_status(current: PlanItemStatus, target: PlanItemStatus) -> bool:
    """Verifica se a transição de estado do item respeita o fluxo de produção e aprovação."""
    if current == target:
        return True
    return target in ALLOWED_ITEM_TRANSITIONS.get(current, frozenset())


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    CHANGES_REQUESTED = "changes_requested"


class AgencyWorkspaceRole(str, Enum):
    """Papéis de equipe para o Modo Agência no plano Partner (ADR-005)."""
    OWNER = "owner"                      # Dono da agência / conta mestre
    STRATEGIST = "strategist"            # Cria e recalibra planos, metas e campanhas
    COPYWRITER = "copywriter"            # Redige roteiros, anúncios e legendas na fila de lote
    DESIGNER = "designer"                # Recebe direção visual e anexa criativos finais
    CLIENT_APPROVER = "client_approver"  # Cliente final (aprova ou pede ajuste via link externo sem login)


class StudioOperatingMode(str, Enum):
    AUTONOMOUS = "autonomous"  # Profissional solo ou empresário operando a própria marca
    AGENCY = "agency"          # Agência / consultoria operando carteira multi-cliente com equipe e aprovação


# =====================================================================
# 5. CALIBRAGEM DINÂMICA DO MIX MARCA VS. ATIVAÇÃO (ADR-003)
# =====================================================================

BRAND_ACTIVATION_MIX_PRESETS: Dict[BusinessModelArchetype, Tuple[int, int]] = {
    BusinessModelArchetype.CONSULTATIVE_B2B: (50, 50),        # Binet & Field B2B (~46/54 arredondado para 50/50 prático)
    BusinessModelArchetype.HIGH_TICKET_AUTHORITY: (70, 30),   # Serviços de alta confiança exigem lastro maior de marca
    BusinessModelArchetype.PERPETUAL_INFOPRODUCT: (60, 40),   # Clássico IPA 60/40
    BusinessModelArchetype.LAUNCH_INFOPRODUCT: (60, 40),      # Base trimestral 60/40 (invertendo para 30/70 no carrinho aberto)
    BusinessModelArchetype.RECURRING_SAAS_CLUB: (60, 40),     # Crescimento contínuo + conversão recorrente
    BusinessModelArchetype.SEASONAL_RETAIL: (60, 40),         # Base anual 60/40 (invertendo para 30/70 em datas de pico)
    BusinessModelArchetype.LOCAL_SERVICE: (55, 45),           # Presença regional + captação direta no WhatsApp
}

CONVERSION_PEAK_PHASES: FrozenSet[CampaignPhase] = frozenset({
    CampaignPhase.OPEN_CART,
    CampaignPhase.CLOSE_CART,
})

CONVERSION_WINDOW_MIX: Tuple[int, int] = (30, 70)


class PlanMixConfig(BaseModel):
    """Contrato validado de proporção entre Construção de Marca e Ativação de Vendas."""
    business_model: BusinessModelArchetype = BusinessModelArchetype.PERPETUAL_INFOPRODUCT
    brand_pct: int = Field(default=60, ge=10, le=90)
    activation_pct: int = Field(default=40, ge=10, le=90)
    is_custom_override: bool = False
    rationale: str = ""

    @model_validator(mode="after")
    def _validate_sum_100(self) -> "PlanMixConfig":
        if self.brand_pct + self.activation_pct != 100:
            raise ValueError(
                f"A soma de brand_pct ({self.brand_pct}) e activation_pct ({self.activation_pct}) deve ser exatamente 100%."
            )
        return self


def resolve_brand_activation_mix(
    business_model: BusinessModelArchetype = BusinessModelArchetype.PERPETUAL_INFOPRODUCT,
    campaign_phase: Optional[CampaignPhase] = None,
    custom_brand_pct: Optional[int] = None,
) -> PlanMixConfig:
    """
    Calcula o mix ótimo Marca/Ativação conforme ADR-003:
    - Respeita customização explícita do usuário quando fornecida.
    - Em janelas agudas de conversão (carrinho aberto / Black Friday), aplica 30/70 temporário.
    - Caso contrário, aplica o preset científico calibrado para o modelo de negócio.
    """
    if custom_brand_pct is not None:
        return PlanMixConfig(
            business_model=business_model,
            brand_pct=custom_brand_pct,
            activation_pct=100 - custom_brand_pct,
            is_custom_override=True,
            rationale="Mix personalizado manualmente pelo estrategista/usuário.",
        )

    if campaign_phase in CONVERSION_PEAK_PHASES:
        b_pct, a_pct = CONVERSION_WINDOW_MIX
        return PlanMixConfig(
            business_model=business_model,
            brand_pct=b_pct,
            activation_pct=a_pct,
            is_custom_override=False,
            rationale="Janela de pico comercial (abertura/fechamento de carrinho ou sazonal quente): 30% Marca / 70% Ativação.",
        )

    b_pct, a_pct = BRAND_ACTIVATION_MIX_PRESETS.get(business_model, (60, 40))
    return PlanMixConfig(
        business_model=business_model,
        brand_pct=b_pct,
        activation_pct=a_pct,
        is_custom_override=False,
        rationale=f"Calibragem padrão Binet & Field para o modelo '{business_model.value}': {b_pct}% Marca / {a_pct}% Ativação.",
    )


# =====================================================================
# 6. DICIONÁRIO MÍNIMO DE MÉTRICAS E SEMÁFORO DE RITMO (ADR-001)
# =====================================================================

class MetricSource(str, Enum):
    """As 4 fontes combinadas na arquitetura híbrida de métricas da Fase 0 (ADR-001)."""
    APIFY_RADAR = "apify_radar"                        # Coleta pública automatizada + atribuição por gancho/MZ-XXXX
    META_GRAPH_API = "meta_graph_api"                  # OAuth oficial Instagram Business/Creator (opcional)
    FIRST_PARTY_LINKPAGE = "first_party_linkpage"      # Eventos nativos da Linkpage (views, cliques em CTA/WhatsApp)
    MANUAL_SELF_REPORTED = "manual_self_reported"      # Registro assistido de conversas, leads, reuniões e vendas
    INTERNAL_PLAN_AUDIT = "internal_plan_audit"        # Calculado diretamente sobre os itens do plano (ex.: cobertura de CEPs)


class GoalPaceStatus(str, Enum):
    """Semáforo executivo de avanço da meta em relação ao tempo decorrido."""
    AHEAD = "ahead"        # Acima de 105% do ritmo esperado para a data atual
    ON_TRACK = "on_track"  # Entre 85% e 105% do ritmo esperado
    AT_RISK = "at_risk"    # Entre 60% e 84.9% do ritmo esperado (pede ajuste tático)
    BEHIND = "behind"      # Abaixo de 60% do ritmo esperado (exige recalibração do trimestre)


MINIMUM_METRICS_DICTIONARY: Dict[str, Dict[str, Any]] = {
    # --- FAMÍLIA 1: CONSTRUÇÃO DE MARCA (LONGO PRAZO — SHARP / ROMANIUK / MOSSERI) ---
    "reach": {
        "code": "reach",
        "label_pt": "Contas Alcançadas (Alcance)",
        "family": ContentRoleFamily.BRAND,
        "unit": "count",
        "formula": "Soma de contas únicas alcançadas ou views públicas no período",
        "primary_source": MetricSource.META_GRAPH_API,
        "fallback_source": MetricSource.APIFY_RADAR,
        "scientific_basis": "Byron Sharp — crescimento de marca exige penetração contínua em não-compradores.",
    },
    "net_new_followers": {
        "code": "net_new_followers",
        "label_pt": "Novos Seguidores Líquidos",
        "family": ContentRoleFamily.BRAND,
        "unit": "count",
        "formula": "Seguidores no fim do período - Seguidores no início do período",
        "primary_source": MetricSource.META_GRAPH_API,
        "fallback_source": MetricSource.APIFY_RADAR,
        "scientific_basis": "Expansão da base própria de alcance recorrente orgânico.",
    },
    "follower_growth_rate_pct": {
        "code": "follower_growth_rate_pct",
        "label_pt": "Taxa de Crescimento da Base (%)",
        "family": ContentRoleFamily.BRAND,
        "unit": "percent",
        "formula": "(Novos seguidores líquidos / Seguidores iniciais) * 100",
        "primary_source": MetricSource.META_GRAPH_API,
        "fallback_source": MetricSource.APIFY_RADAR,
        "scientific_basis": "Velocidade relativa de ganho de audiência qualificada.",
    },
    "sends_per_reach_pct": {
        "code": "sends_per_reach_pct",
        "label_pt": "Envios por Alcance / DM Shares (%)",
        "family": ContentRoleFamily.BRAND,
        "unit": "percent",
        "formula": "(Compartilhamentos via Direct / Contas alcançadas) * 100",
        "primary_source": MetricSource.META_GRAPH_API,
        "fallback_source": MetricSource.MANUAL_SELF_REPORTED,
        "scientific_basis": "Adam Mosseri — principal sinal algorítmico de recomendação para novos públicos.",
    },
    "saves_per_reach_pct": {
        "code": "saves_per_reach_pct",
        "label_pt": "Salvamentos por Alcance (%)",
        "family": ContentRoleFamily.BRAND,
        "unit": "percent",
        "formula": "(Salvamentos da peça / Contas alcançadas) * 100",
        "primary_source": MetricSource.META_GRAPH_API,
        "fallback_source": MetricSource.APIFY_RADAR,
        "scientific_basis": "Indicador de utilidade prática, densidade intelectual e autoridade (Carrosséis).",
    },
    "cep_coverage_pct": {
        "code": "cep_coverage_pct",
        "label_pt": "Cobertura de Gatilhos de Entrada (CEPs %)",
        "family": ContentRoleFamily.BRAND,
        "unit": "percent",
        "formula": "(CEPs do estudo PRISMA publicados no período / Total de CEPs prioritários) * 100",
        "primary_source": MetricSource.INTERNAL_PLAN_AUDIT,
        "fallback_source": MetricSource.INTERNAL_PLAN_AUDIT,
        "scientific_basis": "Jenni Romaniuk — disponibilidade mental medida pela variedade de situações de compra cobertas.",
    },

    # --- FAMÍLIA 2: ATIVAÇÃO COMERCIAL (CURTO PRAZO — RESPOSTA DIRETA) ---
    "link_clicks": {
        "code": "link_clicks",
        "label_pt": "Cliques no Link / Página Autoral",
        "family": ContentRoleFamily.ACTIVATION,
        "unit": "count",
        "formula": "Soma de eventos cta_click + whatsapp_click + cliques no link da bio/anúncio",
        "primary_source": MetricSource.FIRST_PARTY_LINKPAGE,
        "fallback_source": MetricSource.META_GRAPH_API,
        "scientific_basis": "Passagem concreta da atenção social para o ambiente de conversão.",
    },
    "dm_conversations": {
        "code": "dm_conversations",
        "label_pt": "Conversas Comerciais no Direct / WhatsApp",
        "family": ContentRoleFamily.ACTIVATION,
        "unit": "count",
        "formula": "Total de conversas reais iniciadas por potenciais compradores no período",
        "primary_source": MetricSource.MANUAL_SELF_REPORTED,
        "fallback_source": MetricSource.FIRST_PARTY_LINKPAGE,
        "scientific_basis": "Indicador antecedente direto de receita em serviços consultivos e alto ticket.",
    },
    "keyword_triggers": {
        "code": "keyword_triggers",
        "label_pt": "Palavras-Chave de CTA Recebidas",
        "family": ContentRoleFamily.ACTIVATION,
        "unit": "count",
        "formula": "Comentários ou DMs contendo a palavra-chave comercial rastreada das peças",
        "primary_source": MetricSource.APIFY_RADAR,
        "fallback_source": MetricSource.MANUAL_SELF_REPORTED,
        "scientific_basis": "Resposta direta mensurável por peça e por carta do Swipe File.",
    },
    "qualified_leads": {
        "code": "qualified_leads",
        "label_pt": "Leads Qualificados Capturados",
        "family": ContentRoleFamily.ACTIVATION,
        "unit": "count",
        "formula": "Cadastros válidos em formulário, diagnóstico, lista de espera ou grupo de lançamento",
        "primary_source": MetricSource.FIRST_PARTY_LINKPAGE,
        "fallback_source": MetricSource.MANUAL_SELF_REPORTED,
        "scientific_basis": "Base acionável para abertura de carrinho, funil perpétuo ou prospecção ativa.",
    },
    "scheduled_meetings": {
        "code": "scheduled_meetings",
        "label_pt": "Reuniões / Diagnósticos Agendados",
        "family": ContentRoleFamily.ACTIVATION,
        "unit": "count",
        "formula": "Sessões comerciais efetivamente agendadas no período",
        "primary_source": MetricSource.MANUAL_SELF_REPORTED,
        "fallback_source": MetricSource.FIRST_PARTY_LINKPAGE,
        "scientific_basis": "Conversão de meio de funil para modelos consultivos e B2B.",
    },
    "closed_sales_brl": {
        "code": "closed_sales_brl",
        "label_pt": "Receita Atribuída / Vendas Fechadas (R$)",
        "family": ContentRoleFamily.ACTIVATION,
        "unit": "BRL",
        "formula": "Soma do faturamento bruto fechado no período atribuído à operação",
        "primary_source": MetricSource.MANUAL_SELF_REPORTED,
        "fallback_source": MetricSource.MANUAL_SELF_REPORTED,
        "scientific_basis": "Validação econômica final da engrenagem Marca + Ativação.",
    },
}


class GoalProgressSummary(BaseModel):
    """Resumo calculado de Planejado vs. Realizado para o Semáforo do Plano."""
    metric_code: str
    target_value: float = Field(gt=0)
    current_value: float = Field(ge=0)
    elapsed_ratio: float = Field(ge=0.0, le=1.0, description="Fração do período já decorrida (0.0 a 1.0)")
    achievement_pct: float
    expected_by_now: float
    pace_ratio: float
    pace_status: GoalPaceStatus
    recommended_action: str


def evaluate_goal_pace(
    metric_code: str,
    target_value: float,
    current_value: float,
    elapsed_ratio: float,
) -> GoalProgressSummary:
    """
    Avalia o ritmo (pace) de uma meta comparando o realizado até hoje com a fração de tempo decorrida.
    Evita falsos alarmes nos primeiros dias do plano (piso mínimo de comparação = 10% do período).
    """
    if target_value <= 0:
        raise ValueError("target_value deve ser maior que zero.")
    clamped_elapsed = max(0.0, min(1.0, float(elapsed_ratio)))
    safe_curr = max(0.0, float(current_value))
    achievement_pct = round((safe_curr / target_value) * 100.0, 1)

    effective_elapsed = max(clamped_elapsed, 0.10)
    expected_by_now = round(target_value * effective_elapsed, 2)
    pace_ratio = round(safe_curr / expected_by_now, 2) if expected_by_now > 0 else 1.0

    if achievement_pct >= 100.0 or pace_ratio >= 1.05:
        status = GoalPaceStatus.AHEAD
        action = "Ritmo acima da meta. Mantenha a consistência e documente os ganchos campeões."
    elif pace_ratio >= 0.85:
        status = GoalPaceStatus.ON_TRACK
        action = "Plano dentro do ritmo esperado. Siga o calendário previsto para a semana."
    elif pace_ratio >= 0.60:
        status = GoalPaceStatus.AT_RISK
        action = "Atenção: entrega abaixo da curva ideal. Reforce os formatos campeões na próxima quinzena."
    else:
        status = GoalPaceStatus.BEHIND
        meta_info = MINIMUM_METRICS_DICTIONARY.get(metric_code, {})
        family = meta_info.get("family", ContentRoleFamily.BRAND)
        if family == ContentRoleFamily.BRAND:
            action = "Meta de alcance/marca atrasada: aumente a proporção de Reels de topo de funil e novos CEPs."
        else:
            action = "Meta de ativação atrasada: intensifique sequências de Stories com CTA, provas e chamada direta."

    return GoalProgressSummary(
        metric_code=metric_code,
        target_value=target_value,
        current_value=safe_curr,
        elapsed_ratio=clamped_elapsed,
        achievement_pct=achievement_pct,
        expected_by_now=expected_by_now,
        pace_ratio=pace_ratio,
        pace_status=status,
        recommended_action=action,
    )


# =====================================================================
# 7. MATRIZ DE CAPACIDADES POR PLANO COMERCIAL (ADR-005)
# =====================================================================

class StudioTierCapabilities(BaseModel):
    """Direitos operacionais do Estúdio v3 resolvidos a partir do plano atual do usuário."""
    tier: str
    operating_mode: StudioOperatingMode
    max_workspaces: int
    swipe_full_access: bool
    swipe_max_letters: Optional[int]
    horizons_enabled: List[PlanHorizon]
    plan_pdf_enabled: bool
    evaluation_pdf_enabled: bool
    white_label_pdf_enabled: bool
    agency_team_enabled: bool
    external_approval_link_enabled: bool


def resolve_studio_capabilities(tier: str, is_staff: bool = False) -> StudioTierCapabilities:
    """
    Resolve os direitos exatos do Estúdio Marco Zero v3 conforme ADR-005:
    - `pro` (R$ 29/mês ou R$ 247/ano): Modo Autônomo, 1 negócio, 20 estruturas essenciais do Swipe File, PDFs Marco Zero.
    - `studio` / `consultoria_anual` (R$ 597/ano): Modo Autônomo até 3 negócios, acervo completo do Swipe File, PDFs completos.
    - `partner` (R$ 1.497/ano) / `staff`: Modo Agência completo (até 15 clientes, equipe por papel, link público de aprovação sem login e PDF White-Label).
    """
    norm_tier = "staff" if is_staff else (tier or "trial").strip().lower()
    all_horizons = [
        PlanHorizon.HORIZON_12M,
        PlanHorizon.HORIZON_6M,
        PlanHorizon.HORIZON_3M,
        PlanHorizon.HORIZON_1M,
    ]

    if norm_tier in {"staff", "partner"}:
        return StudioTierCapabilities(
            tier=norm_tier,
            operating_mode=StudioOperatingMode.AGENCY,
            max_workspaces=999 if norm_tier == "staff" else 15,
            swipe_full_access=True,
            swipe_max_letters=None,
            horizons_enabled=all_horizons,
            plan_pdf_enabled=True,
            evaluation_pdf_enabled=True,
            white_label_pdf_enabled=True,
            agency_team_enabled=True,
            external_approval_link_enabled=True,
        )

    if norm_tier in {"studio", "consultoria", "consultoria_anual", "annual", "legacy"}:
        return StudioTierCapabilities(
            tier=norm_tier,
            operating_mode=StudioOperatingMode.AUTONOMOUS,
            max_workspaces=5 if norm_tier == "legacy" else 3,
            swipe_full_access=True,
            swipe_max_letters=None,
            horizons_enabled=all_horizons,
            plan_pdf_enabled=True,
            evaluation_pdf_enabled=True,
            white_label_pdf_enabled=False,
            agency_team_enabled=False,
            external_approval_link_enabled=False,
        )

    if norm_tier in {"pro", "recurring"}:
        return StudioTierCapabilities(
            tier=norm_tier,
            operating_mode=StudioOperatingMode.AUTONOMOUS,
            max_workspaces=1,
            swipe_full_access=False,
            swipe_max_letters=20,
            horizons_enabled=all_horizons,
            plan_pdf_enabled=True,
            evaluation_pdf_enabled=True,
            white_label_pdf_enabled=False,
            agency_team_enabled=False,
            external_approval_link_enabled=False,
        )

    # Trial: acesso demonstrativo apenas ao horizonte imediato (1m), sem exportação em PDF
    return StudioTierCapabilities(
        tier="trial",
        operating_mode=StudioOperatingMode.AUTONOMOUS,
        max_workspaces=1,
        swipe_full_access=False,
        swipe_max_letters=5,
        horizons_enabled=[PlanHorizon.HORIZON_1M],
        plan_pdf_enabled=False,
        evaluation_pdf_enabled=False,
        white_label_pdf_enabled=False,
        agency_team_enabled=False,
        external_approval_link_enabled=False,
    )
