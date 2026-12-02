"""
MARCO ZERO — Motor de Calendário Comercial, Sazonalidade e Datas Móveis (Fase 1).

Atende à Regra #1 do Motor de Planejamento e à ADR-004:
1. Base oficial Marco Zero mantida no banco (`tenant_id IS NULL`), sem depender de busca web instável.
2. Cálculo determinístico de datas móveis brasileiras para qualquer ano (Páscoa de Meeus/Jones/Butcher,
   Carnaval, Sexta-Feira Santa, Corpus Christi, Dia das Mães, Dia dos Pais, Black Friday real pós-4ª quinta
   de novembro e Cyber Monday).
3. Filtragem inteligente por nicho/vertical: um consultor B2B não recebe datas infantis irrelevantes;
   uma clínica médica recebe marcos de saúde; um e-commerce recebe o calendário completo de varejo.
4. Cálculo automático da janela de preparação (`prep_window_start = event_date - prep_days_before`).
5. Combinação transparente com datas próprias do cliente/agência (`layer = tenant_custom`) e silenciamento
   opcional (`muted_slugs`).
"""
from __future__ import annotations

import calendar
import re
import unicodedata
from datetime import date, timedelta
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set

from sqlalchemy.orm import Session

from database.studio_v3_models import StudioCalendarEvent
from modules.studio.domain_vocabulary import CalendarLayer, CampaignType


# =====================================================================
# 1. TAXONOMIA DE NICHOS PARA FILTRAGEM RELEVANTE DE DATAS
# =====================================================================

NICHE_KEYWORDS_MAP: Dict[str, Sequence[str]] = {
    "saude_bem_estar": (
        "saude", "medicin", "medic", "clinic", "psicolog", "terapi", "nutri",
        "odonto", "dentist", "fisio", "fitness", "treino", "longevidade", "hospital",
        "bem estar", "farmac", "psiquiatr", "dermato", "endocrino",
    ),
    "beleza_estetica": (
        "beleza", "estetica", "harmonizacao", "skincare", "salao", "barbearia",
        "maquiagem", "cosmetic", "spa", "cabelo", "unha", "cilios",
    ),
    "financas_patrimonio": (
        "financ", "invest", "contabil", "contador", "tribut", "patrimon", "bolsa",
        "fii", "renda", "cripto", "seguro", "consorcio", "planejamento financeiro", "banco",
    ),
    "juridico": (
        "juridic", "advocac", "advogad", "direito", "escritorio", "previdenciar",
        "trabalhist", "tributarista", "civil", "penal", "cartorio",
    ),
    "b2b_consultoria": (
        "consultoria", "b2b", "agencia", "marketing", "gestao", "vendas", "comercial",
        "software", "saas", "tecnologia", "corporativ", "empres", "lideranca", "rh",
        "trafego", "copywriting", "estrategia", "processos",
    ),
    "educacao_infoproduto": (
        "educacao", "mentoria", "infoprodut", "curso", "treinamento", "idioma",
        "ingles", "concurso", "vestibular", "carreira", "professor", "ensino", "escola",
    ),
    "varejo_ecommerce": (
        "varejo", "ecommerce", "e commerce", "loja", "moda", "roupa", "vestuario",
        "calcado", "joia", "acessorio", "presente", "pet", "decoracao", "moveis",
        "eletronico", "ótica", "otica", "papelaria", "brinquedo",
    ),
    "gastronomia_hospitalidade": (
        "gastronom", "restaurante", "confeitaria", "doceria", "cafe", "padaria",
        "delivery", "hamburgueria", "pizzaria", "bar", "hotel", "pousada", "turismo", "buffet",
    ),
    "arquitetura_imobiliario": (
        "arquitet", "engenhari", "imobil", "imoveis", "imovel", "corretor",
        "construcao", "interiores", "reforma", "incorporadora",
    ),
}


def _normalize_ascii(text: str) -> str:
    if not text:
        return ""
    nfkd = unicodedata.normalize("NFKD", str(text))
    ascii_str = nfkd.encode("ASCII", "ignore").decode("utf-8").lower()
    return re.sub(r"[^a-z0-9]+", " ", ascii_str).strip()


def infer_niche_tags(niche_text: Optional[str]) -> List[str]:
    """
    Converte o texto livre do nicho do cliente nas tags setoriais canônicas.
    Se o texto for genérico ou vazio, assume perfil de serviços/especialistas (`b2b_consultoria`, `educacao_infoproduto`).
    """
    norm = _normalize_ascii(niche_text or "")
    if not norm:
        return ["b2b_consultoria", "educacao_infoproduto"]

    matched: List[str] = []
    for tag, keywords in NICHE_KEYWORDS_MAP.items():
        if any(kw in norm for kw in keywords):
            matched.append(tag)

    return matched if matched else ["b2b_consultoria", "educacao_infoproduto"]


# =====================================================================
# 2. ALGORITMOS DETERMINÍSTICOS DE DATAS MÓVEIS
# =====================================================================

def compute_easter_sunday(year: int) -> date:
    """Algoritmo Gregoriano de Meeus/Jones/Butcher para o Domingo de Páscoa."""
    if year < 1583:
        raise ValueError("Ano deve pertencer ao calendário Gregoriano (>= 1583).")
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l_val = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_val) // 451
    month = (h + l_val - 7 * m + 114) // 31
    day = ((h + l_val - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def compute_nth_weekday(year: int, month: int, weekday: int, nth: int) -> date:
    """
    Retorna a n-ésima ocorrência de um dia da semana no mês (`weekday`: 0=Seg .. 6=Dom).
    Suporta `nth = -1` para a última ocorrência do mês.
    """
    if not (1 <= month <= 12):
        raise ValueError(f"Mês inválido: {month}")
    if not (0 <= weekday <= 6):
        raise ValueError(f"Dia da semana inválido: {weekday} (esperado 0..6)")

    if nth == -1:
        last_day = calendar.monthrange(year, month)[1]
        d = date(year, month, last_day)
        offset = (d.weekday() - weekday) % 7
        return d - timedelta(days=offset)

    if nth < 1 or nth > 5:
        raise ValueError(f"Índice nth inválido: {nth}")

    first_day = date(year, month, 1)
    days_ahead = (weekday - first_day.weekday()) % 7
    target = first_day + timedelta(days=days_ahead + (nth - 1) * 7)
    if target.month != month:
        raise ValueError(f"Não existe a {nth}ª ocorrência do weekday={weekday} em {month}/{year}.")
    return target


def resolve_movable_rule(rule: str, year: int) -> date:
    """
    Interpreta regras canônicas de datas móveis:
    - `easter_offset:<dias>` -> ex.: `easter_offset:-47` (Terça de Carnaval), `easter_offset:0` (Páscoa)
    - `nth_weekday:<mes>:<weekday>:<nth>` -> ex.: `nth_weekday:5:6:2` (Dia das Mães = 2º dom de maio)
    - `after_nth_weekday:<mes>:<weekday>:<nth>:<offset_dias>` -> ex.: `after_nth_weekday:11:3:4:1`
      (Black Friday = sexta-feira imediatamente após a 4ª quinta-feira de novembro, exata mesmo em anos com 5 sextas!)
    """
    clean = (rule or "").strip().lower()
    parts = clean.split(":")
    kind = parts[0]

    if kind == "easter_offset" and len(parts) == 2:
        offset = int(parts[1])
        return compute_easter_sunday(year) + timedelta(days=offset)

    if kind == "nth_weekday" and len(parts) == 4:
        month, weekday, nth = int(parts[1]), int(parts[2]), int(parts[3])
        return compute_nth_weekday(year, month, weekday, nth)

    if kind == "after_nth_weekday" and len(parts) == 5:
        month, weekday, nth, offset = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
        base = compute_nth_weekday(year, month, weekday, nth)
        return base + timedelta(days=offset)

    raise ValueError(f"Regra de data móvel desconhecida ou malformada: '{rule}'")


def resolve_event_date_for_year(
    *,
    is_movable: bool,
    movable_rule: Optional[str],
    fixed_month: Optional[int],
    fixed_day: Optional[int],
    specific_year: Optional[int],
    year: int,
) -> Optional[date]:
    """Calcula a data exata do evento no ano solicitado (ou None se restrito a outro `specific_year`)."""
    if specific_year is not None and specific_year != year:
        return None

    if is_movable:
        if not movable_rule:
            return None
        return resolve_movable_rule(movable_rule, year)

    if not fixed_month or not fixed_day:
        return None

    max_day = calendar.monthrange(year, fixed_month)[1]
    safe_day = min(fixed_day, max_day)
    return date(year, fixed_month, safe_day)


def add_months(start: date, months: int) -> date:
    """Soma `months` meses preservando fim de janela calendário (ex.: 01/01 + 12m -> 31/12)."""
    total_month = (start.month - 1) + months
    target_year = start.year + (total_month // 12)
    target_month = (total_month % 12) + 1
    max_day = calendar.monthrange(target_year, target_month)[1]
    next_period_start = date(target_year, target_month, min(start.day, max_day))
    return next_period_start - timedelta(days=1)


# =====================================================================
# 3. BASE OFICIAL DO CALENDÁRIO COMERCIAL MARCO ZERO (SEED IDEMPOTENTE)
# =====================================================================

B2C_GIFT_NICHES = [
    "varejo_ecommerce",
    "beleza_estetica",
    "gastronomia_hospitalidade",
    "saude_bem_estar",
    "arquitetura_imobiliario",
]

DEFAULT_MARCO_ZERO_CALENDAR_EVENTS: List[Dict[str, Any]] = [
    # --- CAMADA 1: NACIONAIS E GRANDES MARCOS COMERCIAIS (`national_retail`) ---
    {
        "slug": "ano-novo-planejamento",
        "title": "Virada de Ano & Metas do Novo Ciclo",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": False,
        "fixed_month": 1,
        "fixed_day": 5,
        "duration_days": 10,
        "prep_days_before": 20,
        "target_niches": ["all"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Diagnóstico de início de ano, quebra de promessas vazias e plano concreto para os próximos 12 meses.",
    },
    {
        "slug": "carnaval",
        "title": "Carnaval",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": True,
        "movable_rule": "easter_offset:-47",
        "duration_days": 4,
        "prep_days_before": 21,
        "target_niches": ["varejo_ecommerce", "beleza_estetica", "gastronomia_hospitalidade", "saude_bem_estar"],
        "commercial_weight": 3,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Preparação pré-feriado, autocuidado, experiência presencial ou retomada pós-Quarta de Cinzas.",
    },
    {
        "slug": "dia-da-mulher",
        "title": "Dia Internacional da Mulher",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": False,
        "fixed_month": 3,
        "fixed_day": 8,
        "duration_days": 1,
        "prep_days_before": 18,
        "target_niches": B2C_GIFT_NICHES + ["educacao_infoproduto"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Posicionamento autoral para público feminino decisor e ofertas com significado real (sem clichês).",
    },
    {
        "slug": "semana-do-consumidor",
        "title": "Semana do Consumidor (15/03)",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": False,
        "fixed_month": 3,
        "fixed_day": 15,
        "duration_days": 7,
        "prep_days_before": 25,
        "target_niches": ["all"],
        "commercial_weight": 5,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "A 'Black Friday do 1º semestre': condição comercial estruturada com bônus ou reversão de risco.",
    },
    {
        "slug": "pascoa",
        "title": "Domingo de Páscoa",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": True,
        "movable_rule": "easter_offset:0",
        "duration_days": 1,
        "prep_days_before": 28,
        "target_niches": ["gastronomia_hospitalidade", "varejo_ecommerce"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Encomendas antecipadas, kits presenteáveis, escassez real de agenda/produção.",
    },
    {
        "slug": "dia-das-maes",
        "title": "Dia das Mães",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": True,
        "movable_rule": "nth_weekday:5:6:2",
        "duration_days": 1,
        "prep_days_before": 35,
        "target_niches": B2C_GIFT_NICHES,
        "commercial_weight": 5,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "2ª maior data do varejo brasileiro: guia de escolha, prova social emocional e compra antecipada.",
    },
    {
        "slug": "dia-dos-namorados-br",
        "title": "Dia dos Namorados (Brasil)",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": False,
        "fixed_month": 6,
        "fixed_day": 12,
        "duration_days": 1,
        "prep_days_before": 25,
        "target_niches": ["varejo_ecommerce", "gastronomia_hospitalidade", "beleza_estetica"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Experiências a dois, reservas limitadas e presentes de alto valor percebido.",
    },
    {
        "slug": "dia-dos-pais",
        "title": "Dia dos Pais",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": True,
        "movable_rule": "nth_weekday:8:6:2",
        "duration_days": 1,
        "prep_days_before": 28,
        "target_niches": B2C_GIFT_NICHES + ["financas_patrimonio"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Legado, proteção familiar, experiências e curadoria prática para compra rápida.",
    },
    {
        "slug": "dia-do-cliente",
        "title": "Dia do Cliente (15/09)",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": False,
        "fixed_month": 9,
        "fixed_day": 15,
        "duration_days": 5,
        "prep_days_before": 21,
        "target_niches": ["all"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.RETENTION_MONETIZATION.value,
        "recommended_sales_cycle": "recorrencia",
        "editorial_angle_hint": "Ativação de base atual, estudos de caso de clientes reais, upsell e condição de renovação.",
    },
    {
        "slug": "dia-das-criancas",
        "title": "Dia das Crianças",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": False,
        "fixed_month": 10,
        "fixed_day": 12,
        "duration_days": 1,
        "prep_days_before": 25,
        "target_niches": ["varejo_ecommerce", "gastronomia_hospitalidade"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Campanha voltada aos pais decisores com foco em experiência familiar e pronta-entrega.",
    },
    {
        "slug": "black-friday",
        "title": "Black Friday",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": True,
        "movable_rule": "after_nth_weekday:11:3:4:1",
        "duration_days": 4,
        "prep_days_before": 60,
        "target_niches": ["all"],
        "commercial_weight": 5,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "lancamento_classico",
        "editorial_angle_hint": "Exige aquecimento de 8 semanas (captação de lista VIP em outubro + oferta irrecusável em novembro).",
    },
    {
        "slug": "cyber-monday",
        "title": "Cyber Monday",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": True,
        "movable_rule": "after_nth_weekday:11:3:4:4",
        "duration_days": 1,
        "prep_days_before": 14,
        "target_niches": ["varejo_ecommerce", "educacao_infoproduto", "b2b_consultoria"],
        "commercial_weight": 3,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Última chamada digital ou pacote anual de software/educação pós-Black Friday.",
    },
    {
        "slug": "natal",
        "title": "Natal",
        "layer": CalendarLayer.NATIONAL_RETAIL.value,
        "is_movable": False,
        "fixed_month": 12,
        "fixed_day": 25,
        "duration_days": 1,
        "prep_days_before": 35,
        "target_niches": B2C_GIFT_NICHES,
        "commercial_weight": 5,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Maior volume de compras físicas/presentes do ano; foco em prazo logístico e kits prontos.",
    },

    # --- CAMADA 2: CICLOS ECONÔMICOS E DE NEGÓCIO (`business_cycle`) ---
    {
        "slug": "volta-as-aulas-s1",
        "title": "Retomada de Rotina & Volta às Aulas (1º Semestre)",
        "layer": CalendarLayer.BUSINESS_CYCLE.value,
        "is_movable": False,
        "fixed_month": 2,
        "fixed_day": 2,
        "duration_days": 10,
        "prep_days_before": 21,
        "target_niches": ["educacao_infoproduto", "saude_bem_estar", "varejo_ecommerce", "b2b_consultoria"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.LAUNCH_SEED.value,
        "recommended_sales_cycle": "lancamento_semente",
        "editorial_angle_hint": "Quando o ano realmente começa para famílias e empresas: momento ideal para turmas e diagnósticos.",
    },
    {
        "slug": "fechamento-q1",
        "title": "Balanço do 1º Trimestre & Ajuste de Rota Q2",
        "layer": CalendarLayer.BUSINESS_CYCLE.value,
        "is_movable": False,
        "fixed_month": 3,
        "fixed_day": 25,
        "duration_days": 7,
        "prep_days_before": 14,
        "target_niches": ["b2b_consultoria", "financas_patrimonio", "juridico", "educacao_infoproduto"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Confronto entre a meta prometida em janeiro e a realidade do caixa no fim do Q1.",
    },
    {
        "slug": "revisao-semestral-q2",
        "title": "Fechamento do 1º Semestre & Plano de 2º Semestre",
        "layer": CalendarLayer.BUSINESS_CYCLE.value,
        "is_movable": False,
        "fixed_month": 6,
        "fixed_day": 22,
        "duration_days": 9,
        "prep_days_before": 21,
        "target_niches": ["all"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.LAUNCH_CLASSIC.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Auditoria de meio de ano: ainda há 6 meses para virar o resultado anual.",
    },
    {
        "slug": "retomada-agosto-s2",
        "title": "Abertura do 2º Semestre / Retomada de Agosto",
        "layer": CalendarLayer.BUSINESS_CYCLE.value,
        "is_movable": False,
        "fixed_month": 8,
        "fixed_day": 3,
        "duration_days": 10,
        "prep_days_before": 18,
        "target_niches": ["educacao_infoproduto", "b2b_consultoria", "saude_bem_estar", "arquitetura_imobiliario"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.PERPETUAL.value,
        "recommended_sales_cycle": "perpetuo",
        "editorial_angle_hint": "Forte janela de contratação e formação antes do sprint final do ano.",
    },
    {
        "slug": "planejamento-orcamentario-ano-seguinte",
        "title": "Planejamento Orçamentário & Comercial do Próximo Ano",
        "layer": CalendarLayer.BUSINESS_CYCLE.value,
        "is_movable": False,
        "fixed_month": 10,
        "fixed_day": 19,
        "duration_days": 12,
        "prep_days_before": 21,
        "target_niches": ["b2b_consultoria", "financas_patrimonio", "juridico", "arquitetura_imobiliario"],
        "commercial_weight": 5,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Contratos anuais B2B são decididos em outubro/novembro, antes do travamento de verba em dezembro.",
    },
    {
        "slug": "entrada-decimo-terceiro",
        "title": "Liquidez da 1ª Parcela do 13º Salário",
        "layer": CalendarLayer.BUSINESS_CYCLE.value,
        "is_movable": False,
        "fixed_month": 11,
        "fixed_day": 20,
        "duration_days": 10,
        "prep_days_before": 15,
        "target_niches": ["financas_patrimonio", "varejo_ecommerce", "educacao_infoproduto", "arquitetura_imobiliario"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Pico anual de liquidez das famílias para aporte patrimonial, quitação inteligente ou compra planejada.",
    },

    # --- CAMADA 3: SETORIAIS POR NICHO (`sector_niche`) ---
    # Saúde & Bem-Estar
    {
        "slug": "janeiro-branco-saude-mental",
        "title": "Janeiro Branco (Saúde Mental e Emocional)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 1,
        "fixed_day": 10,
        "duration_days": 20,
        "prep_days_before": 14,
        "target_niches": ["saude_bem_estar"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Educação sobre sintomas silenciosos, esgotamento e busca qualificada de acompanhamento clínico.",
    },
    {
        "slug": "dia-mundial-da-saude",
        "title": "Dia Mundial da Saúde (07/04)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 4,
        "fixed_day": 7,
        "duration_days": 3,
        "prep_days_before": 18,
        "target_niches": ["saude_bem_estar", "beleza_estetica"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Prevenção baseada em evidências vs. soluções milagrosas de internet.",
    },
    {
        "slug": "dia-do-nutricionista",
        "title": "Dia do Nutricionista & Performance Metabólica",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 8,
        "fixed_day": 31,
        "duration_days": 1,
        "prep_days_before": 15,
        "target_niches": ["saude_bem_estar"],
        "commercial_weight": 3,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Bastidores do método clínico, adesão real e preparação saudável para o verão.",
    },
    {
        "slug": "outubro-rosa-saude",
        "title": "Outubro Rosa & Check-up Preventivo",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 10,
        "fixed_day": 1,
        "duration_days": 31,
        "prep_days_before": 20,
        "target_niches": ["saude_bem_estar", "beleza_estetica"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Série educativa de check-up feminino, diagnóstico precoce e cuidado integral.",
    },
    {
        "slug": "dia-do-medico",
        "title": "Dia do Médico (18/10)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 10,
        "fixed_day": 18,
        "duration_days": 1,
        "prep_days_before": 14,
        "target_niches": ["saude_bem_estar"],
        "commercial_weight": 3,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Carta aberta de filosofia clínica, vocação e defesa da boa medicina.",
    },

    # Finanças, Contabilidade & Patrimônio
    {
        "slug": "temporada-irpf-abertura",
        "title": "Abertura da Temporada do Imposto de Renda (IRPF)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 3,
        "fixed_day": 15,
        "duration_days": 15,
        "prep_days_before": 25,
        "target_niches": ["financas_patrimonio", "juridico"],
        "commercial_weight": 5,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Erros que levam à malha fina, organização patrimonial e blindagem tributária legal.",
    },
    {
        "slug": "prazo-final-irpf",
        "title": "Reta Final de Entrega do IRPF",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 5,
        "fixed_day": 29,
        "duration_days": 7,
        "prep_days_before": 21,
        "target_niches": ["financas_patrimonio"],
        "commercial_weight": 5,
        "recommended_campaign_type": CampaignType.SEASONAL.value,
        "recommended_sales_cycle": "sazonal",
        "editorial_angle_hint": "Urgência real com prazo legal improrrogável para contribuintes e investidores.",
    },

    # Jurídico
    {
        "slug": "mes-da-advocacia",
        "title": "Dia do Advogado & Mês da Advocacia (11/08)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 8,
        "fixed_day": 11,
        "duration_days": 7,
        "prep_days_before": 20,
        "target_niches": ["juridico"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Segurança jurídica preventiva, teses relevantes para clientes e posicionamento ético (OAB).",
    },

    # B2B, Consultoria & Empreendedorismo
    {
        "slug": "dia-do-empreendedor",
        "title": "Dia Nacional da Micro e Pequena Empresa / Empreendedor (05/10)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 10,
        "fixed_day": 5,
        "duration_days": 3,
        "prep_days_before": 18,
        "target_niches": ["b2b_consultoria", "financas_patrimonio", "educacao_infoproduto"],
        "commercial_weight": 4,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Contraste entre o empresário operacional sobrecarregado e a empresa guiada por processos.",
    },

    # Educação & Mentorias
    {
        "slug": "dia-dos-professores-educacao",
        "title": "Dia dos Professores & Mentores (15/10)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 10,
        "fixed_day": 15,
        "duration_days": 1,
        "prep_days_before": 14,
        "target_niches": ["educacao_infoproduto"],
        "commercial_weight": 3,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "perpetuo",
        "editorial_angle_hint": "História de origem do método de ensino e resultados concretos de alunos.",
    },

    # Arquitetura & Imobiliário
    {
        "slug": "dia-do-arquiteto-urbanista",
        "title": "Dia do Arquiteto e Urbanista (15/12)",
        "layer": CalendarLayer.SECTOR_NICHE.value,
        "is_movable": False,
        "fixed_month": 12,
        "fixed_day": 15,
        "duration_days": 1,
        "prep_days_before": 21,
        "target_niches": ["arquitetura_imobiliario"],
        "commercial_weight": 3,
        "recommended_campaign_type": CampaignType.AUTHORITY_SPRINT.value,
        "recommended_sales_cycle": "consultivo",
        "editorial_angle_hint": "Retrospectiva de projetos entregues e abertura de agenda de projetos do próximo ano.",
    },
]


def seed_official_calendar_events(db: Session) -> int:
    """
    Garante de forma idempotente que todos os eventos oficiais da base Marco Zero (`tenant_id IS NULL`)
    estejam gravados em `studio_calendar_events`. Retorna quantos registros novos foram inseridos.
    """
    existing_rows = (
        db.query(StudioCalendarEvent)
        .filter(StudioCalendarEvent.tenant_id.is_(None))
        .all()
    )
    existing_by_slug = {row.slug: row for row in existing_rows}

    inserted = 0
    for item in DEFAULT_MARCO_ZERO_CALENDAR_EVENTS:
        slug = item["slug"]
        if slug in existing_by_slug:
            continue
        ev = StudioCalendarEvent(
            tenant_id=None,
            slug=slug,
            title=item["title"],
            description=item.get("editorial_angle_hint"),
            layer=item["layer"],
            is_movable=bool(item.get("is_movable", False)),
            movable_rule=item.get("movable_rule"),
            fixed_month=item.get("fixed_month"),
            fixed_day=item.get("fixed_day"),
            specific_year=item.get("specific_year"),
            duration_days=int(item.get("duration_days", 1)),
            prep_days_before=int(item.get("prep_days_before", 14)),
            target_niches=list(item.get("target_niches", ["all"])),
            commercial_weight=int(item.get("commercial_weight", 3)),
            recommended_campaign_type=item.get("recommended_campaign_type", CampaignType.SEASONAL.value),
            recommended_sales_cycle=item.get("recommended_sales_cycle", "sazonal"),
            editorial_angle_hint=item.get("editorial_angle_hint"),
            is_active=True,
        )
        db.add(ev)
        inserted += 1

    if inserted > 0:
        db.commit()
    return inserted


# =====================================================================
# 4. RESOLUTOR DE JANELA DE CALENDÁRIO COMERCIAL (1 A 12+ MESES)
# =====================================================================

def _event_matches_niche(target_niches: Iterable[str], client_niche_tags: Set[str]) -> bool:
    targets = {str(t).strip().lower() for t in (target_niches or []) if str(t).strip()}
    if not targets or "all" in targets:
        return True
    return bool(targets.intersection(client_niche_tags))


def build_commercial_calendar_window(
    db: Session,
    *,
    niche: Optional[str],
    start_date: date,
    months: int = 12,
    end_date: Optional[date] = None,
    tenant_id: Optional[int] = None,
    muted_slugs: Optional[Sequence[str]] = None,
    include_all_niches: bool = False,
) -> Dict[str, Any]:
    """
    Critério central da Fase 1:
    Dado um nicho, `start_date` e duração (ex.: 12 meses), devolve todas as ocorrências
    comerciais relevantes ordenadas cronologicamente, com:
    - Datas móveis resolvidas com exatidão para cada ano abrangido (incluindo virada de ano).
    - Janela de preparação calculada (`prep_window_start` até `event_date`).
    - Alertas imediatos de preparação caso `start_date` já esteja dentro da janela de aquecimento.
    - Mesclagem das datas próprias do cliente (`tenant_custom`) e exclusão de `muted_slugs`.
    """
    seed_official_calendar_events(db)

    effective_end = end_date or add_months(start_date, max(1, months))
    if effective_end < start_date:
        raise ValueError("end_date não pode ser anterior a start_date.")

    niche_tags = infer_niche_tags(niche)
    niche_tag_set = set(niche_tags)
    muted_set = {str(s).strip().lower() for s in (muted_slugs or []) if str(s).strip()}

    query = db.query(StudioCalendarEvent).filter(StudioCalendarEvent.is_active.is_(True))
    if tenant_id is not None:
        query = query.filter(
            (StudioCalendarEvent.tenant_id.is_(None)) | (StudioCalendarEvent.tenant_id == tenant_id)
        )
    else:
        query = query.filter(StudioCalendarEvent.tenant_id.is_(None))

    rows = query.all()

    # Avalia todos os anos tocados pela janela (inclusive eventos do início do ano seguinte cuja preparação cai no fim da janela)
    lookahead_end = effective_end + timedelta(days=75)
    candidate_years = list(range(start_date.year, lookahead_end.year + 1))

    events_in_window: List[Dict[str, Any]] = []
    upcoming_prep_CrossYear: List[Dict[str, Any]] = []

    for row in rows:
        if row.slug.lower() in muted_set:
            continue

        is_tenant_custom = row.tenant_id is not None or row.layer == CalendarLayer.TENANT_CUSTOM.value
        if not is_tenant_custom and not include_all_niches:
            if not _event_matches_niche(row.target_niches or ["all"], niche_tag_set):
                continue

        for yr in candidate_years:
            ev_date = resolve_event_date_for_year(
                is_movable=row.is_movable,
                movable_rule=row.movable_rule,
                fixed_month=row.fixed_month,
                fixed_day=row.fixed_day,
                specific_year=row.specific_year,
                year=yr,
            )
            if ev_date is None:
                continue

            ev_end_date = ev_date + timedelta(days=max(1, int(row.duration_days or 1)) - 1)
            prep_days = max(0, int(row.prep_days_before or 0))
            prep_start = ev_date - timedelta(days=prep_days)

            if start_date <= ev_date <= effective_end or (ev_date < start_date <= ev_end_date):
                if start_date > ev_end_date:
                    window_status = "past"
                elif ev_date <= start_date <= ev_end_date:
                    window_status = "event_active"
                elif prep_start <= start_date < ev_date:
                    window_status = "in_prep_window"
                else:
                    window_status = "upcoming"

                events_in_window.append({
                    "event_id": row.id,
                    "slug": row.slug,
                    "title": row.title,
                    "layer": row.layer,
                    "is_custom": is_tenant_custom,
                    "is_movable": row.is_movable,
                    "event_date": ev_date.isoformat(),
                    "event_end_date": ev_end_date.isoformat(),
                    "year": yr,
                    "month": ev_date.month,
                    "prep_days_before": prep_days,
                    "prep_window_start": prep_start.isoformat(),
                    "window_status_at_start": window_status,
                    "commercial_weight": row.commercial_weight,
                    "target_niches": row.target_niches or ["all"],
                    "recommended_campaign_type": row.recommended_campaign_type,
                    "recommended_sales_cycle": row.recommended_sales_cycle,
                    "editorial_angle_hint": row.editorial_angle_hint or row.description or "",
                })
            elif ev_date > effective_end and prep_start <= effective_end:
                # Evento imediatamente após o fim do horizonte cuja preparação já começa dentro do plano!
                upcoming_prep_CrossYear.append({
                    "event_id": row.id,
                    "slug": row.slug,
                    "title": row.title,
                    "event_date": ev_date.isoformat(),
                    "prep_window_start": prep_start.isoformat(),
                    "prep_days_before": prep_days,
                    "note": f"A preparação para '{row.title}' ({ev_date.isoformat()}) inicia em {prep_start.isoformat()}, dentro deste plano.",
                })

    events_in_window.sort(key=lambda x: (x["event_date"], -x["commercial_weight"], x["slug"]))
    upcoming_prep_CrossYear.sort(key=lambda x: x["prep_window_start"])

    # Agrupamento mensal para alimentar diretamente a visão de 12 meses
    by_month: Dict[str, List[Dict[str, Any]]] = {}
    cursor = date(start_date.year, start_date.month, 1)
    end_month_anchor = date(effective_end.year, effective_end.month, 1)
    while cursor <= end_month_anchor:
        key = f"{cursor.year:04d}-{cursor.month:02d}"
        by_month[key] = []
        if cursor.month == 12:
            cursor = date(cursor.year + 1, 1, 1)
        else:
            cursor = date(cursor.year, cursor.month + 1, 1)

    for ev in events_in_window:
        m_key = ev["event_date"][:7]
        by_month.setdefault(m_key, []).append(ev)

    immediate_prep_alerts = [
        ev for ev in events_in_window if ev["window_status_at_start"] in {"in_prep_window", "event_active"}
    ]

    seasonal_demand_by_month: Dict[int, float] = {}
    counter_seasonal_months: List[int] = []
    if tenant_id is not None:
        try:
            from modules.prisma_engine.dossier_store import get_dossier_view, get_latest_dossier

            latest_st = get_latest_dossier(db, tenant_id, only_completed=True)
            if latest_st:
                d_v2 = get_dossier_view(latest_st, version="v2")
                seas = ((d_v2.get("international") or {}).get("seasonality")) or {}
                for m_row in seas.get("monthly_index") or []:
                    if isinstance(m_row, dict) and m_row.get("month"):
                        seasonal_demand_by_month[int(m_row["month"])] = float(m_row.get("demand_index") or 100.0)
                counter_seasonal_months = [int(x) for x in (seas.get("counter_seasonal_opportunity_months") or [])]
        except Exception:
            pass

    return {
        "niche_input": niche or "",
        "inferred_niche_tags": niche_tags,
        "start_date": start_date.isoformat(),
        "end_date": effective_end.isoformat(),
        "total_events": len(events_in_window),
        "immediate_prep_alerts": immediate_prep_alerts,
        "lookahead_prep_notices": upcoming_prep_CrossYear,
        "events": events_in_window,
        "events_by_month": by_month,
        "seasonal_demand_by_month": seasonal_demand_by_month,
        "counter_seasonal_opportunity_months": counter_seasonal_months,
    }
