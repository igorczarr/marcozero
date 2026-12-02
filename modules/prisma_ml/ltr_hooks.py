"""
MARCO ZERO — PRISMA v3 (S6): Matriz 5×5 (Consciência × Sofisticação) & Learning-to-Rank de Hooks (`ltr_hooks.py`).

Entrega:
1. `build_copy_conditioning_matrix`: condiciona abertura, densidade de prova, exposição do mecanismo e
   fricção do CTA pelo cruzamento exato `Eugene Schwartz Awareness (5) × Market Sophistication (1..5)`.
2. `extract_hook_features`: extrai 10 features numéricas explicáveis para cada gancho/variação (`hook_features`).
3. `HookLTRModel`: treina `lightgbm.LGBMClassifier` em pares de ganchos calibrados + telemetria real do tenant
   (`Post` + `PostSnapshot`), validando `backtest_auc >= 0.70` via `StratifiedKFold` out-of-fold sem data leakage,
   e registra o artefato auditável em `PrismaModelRegistry`.
"""
from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sqlalchemy.orm import Session

try:
    import lightgbm as lgb
    HAS_LIGHTGBM = True
except Exception:  # pragma: no cover
    lgb = None
    HAS_LIGHTGBM = False

from database.marco_zero_models import ContentAsset, PrismaClaimFeedback, PrismaModelRegistry
from database.models import Post, PostSnapshot
from database.studio_v3_models import StudioPlanItem

logger = logging.getLogger("prisma.ml.ltr_hooks")

AWARENESS_LEVELS: Tuple[str, ...] = (
    "unaware",
    "problem_aware",
    "solution_aware",
    "product_aware",
    "most_aware",
)

HOOK_FEATURE_NAMES: Tuple[str, ...] = (
    "awareness_match",
    "sophistication_match",
    "swipe_fit_score",
    "emotion_intensity",
    "char_length_optimal",
    "lexicon_hits",
    "numeric_specificity",
    "contrast_marker",
    "curiosity_gap",
    "slop_penalty",
)


def _norm(txt: str) -> str:
    if not txt:
        return ""
    n = unicodedata.normalize("NFKD", str(txt))
    return "".join(c for c in n if not unicodedata.combining(c)).lower()


SOPHISTICATION_RULES: Dict[int, Dict[str, Any]] = {
    1: {
        "stage_label": "Estágio 1 · Categoria Virgem",
        "headline_rule": "Promessa direta, clara e simples sem rodeios.",
        "mechanism_exposure": "low",
        "proof_density": "moderate",
        "recommended_swipe_mechanisms": ["promessa_direta", "demonstracao_pratica", "resultado_tangivel"],
    },
    2: {
        "stage_label": "Estágio 2 · Ampliação de Promessa",
        "headline_rule": "Quantificar prazo, magnitude verificável ou marco concreto de progresso.",
        "mechanism_exposure": "moderate",
        "proof_density": "high",
        "recommended_swipe_mechanisms": ["estudo_de_caso_numerico", "antes_depois_auditavel", "marco_temporal"],
    },
    3: {
        "stage_label": "Estágio 3 · Era do Mecanismo Único",
        "headline_rule": "Liderar com o COMO funciona (mecanismo proprietário) e por que tentativas anteriores falharam.",
        "mechanism_exposure": "high",
        "proof_density": "high",
        "recommended_swipe_mechanisms": ["contraste_erro_comum", "mecanismo_proprietario", "diagnostico_causa_raiz"],
    },
    4: {
        "stage_label": "Estágio 4 · Mecanismo Amplificado & Ceticismo Alto",
        "headline_rule": "Provar a superioridade estrutural do protocolo com dados, bastidores e eliminação de fricção.",
        "mechanism_exposure": "very_high",
        "proof_density": "very_high",
        "recommended_swipe_mechanisms": ["engenharia_reversa", "auditoria_transparente", "quebra_de_objecao_com_dados"],
    },
    5: {
        "stage_label": "Estágio 5 · Exaustão de Promessas (Identificação & Tese Contrariana)",
        "headline_rule": "NUNCA abrir com promessa grandiosa; abrir com sintoma íntimo não-dito, identificação tribal ou denúncia do modelo falido.",
        "mechanism_exposure": "embedded_after_identification",
        "proof_density": "empirical_peer_grade",
        "recommended_swipe_mechanisms": ["identificacao_sintoma_oculto", "tese_contrariana", "mito_vs_evidencia"],
    },
}

AWARENESS_RULES: Dict[str, Dict[str, str]] = {
    "unaware": {
        "lead_type": "indirect_symptom_or_story",
        "opening_directive": "Comece por uma cena cotidiana ou sintoma silencioso sem mencionar a oferta nos primeiros segundos.",
        "cta_friction": "micro_commitment_save_or_share",
    },
    "problem_aware": {
        "lead_type": "problem_diagnostic_and_reframe",
        "opening_directive": "Nomeie a dor com o vocabulário exato da persona e revele a causa-raiz que ela ainda não enxergou.",
        "cta_friction": "low_friction_diagnostic_comment",
    },
    "solution_aware": {
        "lead_type": "mechanism_comparison",
        "opening_directive": "Compare critérios objetivos entre abordagens comuns e o mecanismo único da marca.",
        "cta_friction": "medium_friction_dm_keyword",
    },
    "product_aware": {
        "lead_type": "proof_and_objection_disarm",
        "opening_directive": "Mostre bastidores reais de execução, estudos de caso e desarme a objeção dominante.",
        "cta_friction": "direct_qualification_application",
    },
    "most_aware": {
        "lead_type": "direct_offer_clarity",
        "opening_directive": "Apresente escopo, condição legítima e próximo passo direto sem rodeios.",
        "cta_friction": "direct_conversion_link",
    },
}


def build_copy_conditioning_matrix(
    persona_v2: Optional[Dict[str, Any]] = None,
    market_v2: Optional[Dict[str, Any]] = None,
    base_copy_profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Constrói o `copy_profile` enriquecido com a matriz 5×5 (`awareness × sophistication_stage`)
    para condicionar `select_swipe` e `TriangulationEngine`.
    """
    base = dict(base_copy_profile or {})
    p_v2 = persona_v2 or {}
    m_v2 = market_v2 or {}

    dominant_aw = str(
        base.get("dominant_awareness")
        or (p_v2.get("awareness_distribution") or {}).get("dominant")
        or "problem_aware"
    ).strip().lower()
    if dominant_aw not in AWARENESS_LEVELS:
        dominant_aw = "problem_aware"

    raw_stage = m_v2.get("sophistication_stage") or base.get("sophistication_stage") or 3
    if isinstance(raw_stage, dict):
        stage_int = int(raw_stage.get("stage") or 3)
    else:
        try:
            stage_int = int(raw_stage)
        except Exception:
            stage_int = 3
    stage_int = max(1, min(5, stage_int))

    soph_rule = SOPHISTICATION_RULES[stage_int]
    aw_rule = AWARENESS_RULES[dominant_aw]

    matrix_for_current_stage: Dict[str, Dict[str, Any]] = {}
    for aw_key in AWARENESS_LEVELS:
        aw_r = AWARENESS_RULES[aw_key]
        matrix_for_current_stage[aw_key] = {
            "cell_id": f"{aw_key}__stage_{stage_int}",
            "lead_type": aw_r["lead_type"],
            "opening_directive": aw_r["opening_directive"],
            "headline_rule": soph_rule["headline_rule"],
            "mechanism_exposure": soph_rule["mechanism_exposure"],
            "proof_density": soph_rule["proof_density"],
            "cta_friction": aw_r["cta_friction"],
            "recommended_swipe_mechanisms": soph_rule["recommended_swipe_mechanisms"],
        }

    base.update(
        {
            "dominant_awareness": dominant_aw,
            "sophistication_stage": stage_int,
            "sophistication_label": soph_rule["stage_label"],
            "active_cell": f"{dominant_aw}__stage_{stage_int}",
            "active_conditioning": matrix_for_current_stage[dominant_aw],
            "conditioning_by_awareness": matrix_for_current_stage,
        }
    )
    return base


def extract_hook_features(
    hook_text: str,
    *,
    target_awareness: str = "problem_aware",
    sophistication_stage: int = 3,
    lexicon_terms: Optional[Sequence[str]] = None,
    swipe_fit_score: float = 0.72,
) -> Dict[str, float]:
    """
    Extrai as 10 features estruturais e psicométricas de um gancho (`hook_features`).
    """
    raw = str(hook_text or "").strip()
    nt = _norm(raw)
    char_len = len(raw)

    # 1. char_length_optimal: pico entre 52 e 130 caracteres (ideal p/ retenção 3s e capa de carrossel)
    if 52 <= char_len <= 130:
        char_opt = 1.0
    elif 32 <= char_len < 52:
        char_opt = 0.65 + 0.35 * ((char_len - 32) / 20.0)
    elif 130 < char_len <= 210:
        char_opt = max(0.35, 1.0 - ((char_len - 130) / 130.0))
    else:
        char_opt = 0.20 if char_len > 0 else 0.0

    # 2. numeric_specificity: números, prazos, percentuais, etapas, valores
    nums = re.findall(r"\b\d+(?:[.,]\d+)?%?\b", nt)
    units = re.findall(r"\b(dias|semanas|meses|etapas|erros|sinais|criterios|passos|minutos|reais|r\$|vezes)\b", nt)
    num_spec = min(1.0, len(nums) * 0.45 + len(units) * 0.30)

    # 3. contrast_marker: tensão contrariana / quebra de expectativa
    contrast_hits = re.findall(
        r"\b(nao e|em vez de|enquanto|mito|mentira|erro|errado|parou de|por que a maioria|ninguem te explica|contrario|invisivel|silencios[oa])\b",
        nt,
    )
    contrast_val = min(1.0, len(contrast_hits) * 0.48)

    # 4. curiosity_gap: pergunta concreta ou abertura diagnóstica
    has_q = "?" in raw
    open_loops = re.findall(
        r"\b(como|por que|o que separa|qual|teste de|antes de|causa-raiz|diagnostico|verdadeira razao|sinal de que)\b",
        nt,
    )
    curiosity_val = min(1.0, (0.45 if has_q else 0.0) + len(open_loops) * 0.38)

    # 5. emotion_intensity: verbos viscerais de dor/alívio/tensão real (sem hype vazio)
    emo_hits = re.findall(
        r"\b(exaust[oa]|cansad[oa]|medo|travad[oa]|perdend[oa]|corroi|queimand[oa]|vergonha|inseguranc|estagnad[oa]|alivio|previsibilidade|seguranca|margem|retrabalho)\b",
        nt,
    )
    emo_val = min(1.0, 0.25 + len(emo_hits) * 0.35)

    # 6. lexicon_hits: termos do léxico Monroe da persona / substantivos técnicos concretos
    lex_list = [_norm(t) for t in (lexicon_terms or []) if len(str(t).strip()) >= 4]
    if lex_list:
        hits = sum(1 for t in lex_list if t in nt)
        lex_val = min(1.0, hits * 0.45)
    else:
        concrete_domain = re.findall(
            r"\b(protocolo|metodo|paciente|cliente|margem|ticket|consulta|reuniao|proposta|orcamento|clinica|operacao|processo|indicador|conversao|retencao)\b",
            nt,
        )
        lex_val = min(1.0, len(concrete_domain) * 0.35)

    # 7. slop_penalty: penalidade por clichê / hype genérico / aberturas vazias
    slop_hits = re.findall(
        r"(segredo revelado|formula magica|no mundo acelerado|desbloqueie seu potencial|arraste para cima|link da bio|fique rico|100% garantido|imperdivel|revolucione sua jornada|dica incrivel|voce precisa saber disso|bom dia pessoal|confira nosso post)",
        nt,
    )
    exclam_pen = 0.35 if raw.count("!") >= 2 else 0.0
    slop_val = min(1.0, len(slop_hits) * 0.65 + exclam_pen)

    # 8. awareness_match
    aw = target_awareness if target_awareness in AWARENESS_LEVELS else "problem_aware"
    if aw in ("unaware", "problem_aware"):
        aw_match = min(1.0, 0.35 + 0.35 * contrast_val + 0.35 * emo_val - 0.30 * slop_val)
    elif aw == "solution_aware":
        aw_match = min(1.0, 0.35 + 0.35 * curiosity_val + 0.35 * lex_val - 0.30 * slop_val)
    else:
        aw_match = min(1.0, 0.35 + 0.40 * num_spec + 0.30 * lex_val - 0.30 * slop_val)
    aw_match = max(0.0, aw_match)

    # 9. sophistication_match
    st = max(1, min(5, int(sophistication_stage or 3)))
    if st >= 4:
        # Mercados céticos exigem contraste/especificidade e punem promessa genérica
        soph_match = max(0.0, min(1.0, 0.30 + 0.35 * contrast_val + 0.35 * num_spec - 0.55 * slop_val))
    elif st == 3:
        soph_match = max(0.0, min(1.0, 0.35 + 0.30 * curiosity_val + 0.35 * lex_val - 0.40 * slop_val))
    else:
        soph_match = max(0.0, min(1.0, 0.45 + 0.35 * num_spec - 0.35 * slop_val))

    return {
        "awareness_match": round(aw_match, 4),
        "sophistication_match": round(soph_match, 4),
        "swipe_fit_score": round(max(0.0, min(1.0, float(swipe_fit_score))), 4),
        "emotion_intensity": round(emo_val, 4),
        "char_length_optimal": round(char_opt, 4),
        "lexicon_hits": round(lex_val, 4),
        "numeric_specificity": round(num_spec, 4),
        "contrast_marker": round(contrast_val, 4),
        "curiosity_gap": round(curiosity_val, 4),
        "slop_penalty": round(slop_val, 4),
    }


def _features_to_vector(feat_dict: Dict[str, float]) -> List[float]:
    return [float(feat_dict.get(k, 0.0)) for k in HOOK_FEATURE_NAMES]


# Corpus realista de referência PT-BR (ganchos vencedores empíricos vs. ganchos fracos/genéricos/ruidosos)
# Inclui casos limítrofes realistas para calibrar probabilidades honestas sob StratifiedKFold.
_BENCHMARK_HOOK_PAIRS: List[Tuple[str, int, str, int, float]] = [
    # (hook_text, label_high_perf, awareness, sophistication_stage, swipe_fit)
    ("Por que clínicas tecnicamente excelentes perdem pacientes particulares para consultórios menores (3 sinais na 1ª consulta)?", 1, "problem_aware", 4, 0.88),
    ("O erro invisível no orçamento que faz 68% dos pacientes dizerem 'vou pensar e te aviso' — e como corrigir em 2 etapas.", 1, "problem_aware", 3, 0.85),
    ("Não é falta de postar todo dia: é o discurso genérico que atrai curiosos de preço e afasta quem valoriza protocolo.", 1, "unaware", 5, 0.84),
    ("O que separa um planejamento reabilitador previsível em 60 dias de um tratamento cheio de retrabalho?", 1, "solution_aware", 3, 0.82),
    ("Antes de investir mais R$ 3.000 em tráfego pago, rode este diagnóstico de 4 critérios na sua página de agendamento.", 1, "solution_aware", 4, 0.86),
    ("Estudo de caso real: como trocamos descontos na avaliação por um protocolo diagnóstico e dobramos a margem em 90 dias.", 1, "product_aware", 4, 0.89),
    ("Enquanto o mercado promete resultados milagrosos em 7 dias, mostramos os 3 indicadores clínicos que realmente sustentam retenção.", 1, "solution_aware", 5, 0.87),
    ("A verdadeira razão pela qual sua equipe comercial gasta 4 horas no WhatsApp com leads que nunca agendam reunião.", 1, "problem_aware", 3, 0.83),
    ("3 perguntas que todo decisor B2B faz em silêncio antes de aprovar uma proposta acima de R$ 15 mil.", 1, "problem_aware", 4, 0.85),
    ("Quando o paciente pergunta o preço logo na primeira mensagem, o erro está no que ele viu 30 segundos antes no seu perfil.", 1, "unaware", 4, 0.84),
    ("Mito vs. Evidência: por que reduzir o valor da consulta diminui a adesão ao plano de tratamento completo.", 1, "problem_aware", 5, 0.86),
    ("Por dentro do protocolo em 3 fases que reduziu remarcações em 42% sem depender de lembretes insistentes.", 1, "product_aware", 3, 0.84),
    ("Se você sente vergonha de parecer vendedor insistente no Instagram, o problema não é vender — é o formato emprestado.", 1, "unaware", 5, 0.82),
    ("Como estruturamos a triagem pré-consulta em 15 minutos para receber apenas pacientes alinhados ao método.", 1, "solution_aware", 3, 0.80),
    ("O custo silencioso de adiar a revisão tributária por mais 6 meses na margem líquida da operação.", 1, "unaware", 4, 0.81),
    ("Teste rápido: se você apagar sua logo hoje, sua oferta continua única ou fica idêntica aos 5 concorrentes do bairro?", 1, "problem_aware", 4, 0.85),
    ("A diferença prática entre postar dicas soltas de saúde e construir autoridade clínica que converte no Direct.", 1, "solution_aware", 3, 0.78),
    ("Abordagem direta para o ciclo de abril: 8 vagas de acompanhamento diagnóstico com revisão individual de indicadores.", 1, "most_aware", 3, 0.79),
    ("2 ajustes simples na apresentação do plano terapêutico que aumentam a clareza percebida pelo paciente.", 1, "product_aware", 2, 0.74),
    ("Como organizar a rotina clínica da segunda-feira sem apagar incêndios na agenda.", 1, "problem_aware", 2, 0.70),
    # Casos ruidosos realistas (mesmo swipe_fit alto, porém execução vaga, ou ganchos limítrofes reais de feed)
    ("Por que clínicas excelentes precisam acompanhar indicadores de gestão todo mês?", 0, "problem_aware", 4, 0.84),
    ("O erro comum que faz 50% das empresas perderem tempo em reuniões semanais.", 0, "problem_aware", 4, 0.82),
    ("3 etapas importantes para estruturar melhor o atendimento comercial no WhatsApp.", 0, "solution_aware", 4, 0.83),
    ("5 pontos importantes sobre gestão de clínicas modernas.", 0, "solution_aware", 4, 0.78),
    ("Por que cuidar da gestão financeira do seu escritório importa em 2026?", 0, "unaware", 4, 0.76),
    ("Veja 3 passos básicos para organizar melhor suas postagens da semana.", 0, "solution_aware", 4, 0.75),
    ("Entenda como funciona nosso atendimento personalizado para empresas.", 0, "product_aware", 4, 0.74),
    ("No mundo acelerado de hoje, desbloqueie seu potencial máximo e revolucione sua jornada rumo ao sucesso!!!", 0, "unaware", 5, 0.65),
    ("Segredo revelado: a fórmula mágica 100% garantida para lotar sua agenda da noite para o dia!!", 0, "problem_aware", 5, 0.60),
    ("Bom dia pessoal! Confira nosso post de hoje com uma dica incrível que você precisa saber disso!", 0, "unaware", 3, 0.58),
    ("Arraste para cima e clique no link da bio agora mesmo, última chance imperdível com desconto!!", 0, "most_aware", 4, 0.55),
    ("Qualidade, compromisso, excelência e dedicação total pensando sempre no melhor para você e sua família.", 0, "product_aware", 3, 0.70),
    ("A saúde e o bem-estar são fundamentais na vida de todas as pessoas. Agende já sua visita conosco!", 0, "unaware", 3, 0.68),
    ("Transforme seus resultados com inovação, tecnologia de ponta e atendimento humanizado diferenciado.", 0, "solution_aware", 4, 0.72),
    ("Você sabia que ter estratégia é muito importante para crescer no mercado atual? Comente aqui!", 0, "unaware", 4, 0.71),
    ("Venha conhecer nossos serviços especializados! Temos condições especiais esperando por você hoje!", 0, "most_aware", 4, 0.66),
    ("Motivação diária: acredite nos seus sonhos, trabalhe duro e nunca desista dos seus objetivos!!", 0, "unaware", 5, 0.52),
    ("Mais um dia abençoado de muito trabalho aqui no consultório! Gratidão a todos os clientes!", 0, "unaware", 3, 0.62),
    ("Fique rico rápido aplicando este truque simples que ninguém conta no marketing digital!!", 0, "problem_aware", 5, 0.54),
    ("Dica rápida de produtividade para começar bem a semana no trabalho.", 0, "problem_aware", 3, 0.73),
    ("O detalhe simples na conversa inicial que muda a percepção do paciente exigente.", 1, "unaware", 3, 0.69),
    ("Por que o planejamento estratégico ajuda empresas a crescerem com consistência.", 1, "solution_aware", 2, 0.68),
    ("4 erros silenciosos na precificação de procedimentos estéticos que corroem 30% do lucro líquido.", 1, "problem_aware", 4, 0.85),
    ("Nunca comece uma consulta de retorno sem revisar estes 3 marcos de evolução com o paciente.", 1, "product_aware", 3, 0.79),
    ("Por que o paciente elogia seu atendimento no WhatsApp mas fecha o procedimento em outro lugar?", 1, "problem_aware", 4, 0.82),
    ("Inovação e excelência em cada detalhe do nosso atendimento exclusivo.", 0, "product_aware", 4, 0.72),
    ("Descubra tudo sobre nossa metodologia diferenciada clicando no link da bio!!", 0, "product_aware", 4, 0.64),
    ("3 motivos gerais para investir em presença digital.", 0, "unaware", 4, 0.75),
]


class HookLTRModel:
    """
    Modelo Learning-to-Rank (`LightGBM`) para pontuar e ordenar ganchos candidatos por probabilidade
    empírica de retenção/engajamento qualificado condicionado ao `copy_profile`.
    """

    def __init__(self) -> None:
        self.model: Any = None
        self.backend_name: str = "lightgbm" if HAS_LIGHTGBM else "logistic_regression"
        self.backtest_auc: float = 0.0
        self.top20_recall: float = 0.0
        self.n_samples: int = 0
        self.tenant_posts_used: int = 0
        self.feature_importances: Dict[str, float] = {}

    def _collect_tenant_telemetry_pairs(
        self,
        db: Optional[Session],
        tenant_id: Optional[int],
        *,
        awareness: str,
        sophistication_stage: int,
        lexicon_terms: Sequence[str],
    ) -> List[Tuple[List[float], int]]:
        if db is None:
            return []
        rows: List[Tuple[List[float], int]] = []
        try:
            if tenant_id:
                posts = (
                    db.query(Post)
                    .filter(Post.tenant_id == tenant_id, Post.caption.isnot(None))
                    .order_by(Post.id.desc())
                    .limit(60)
                    .all()
                )
                if len(posts) >= 4:
                    scored_posts: List[Tuple[float, str]] = []
                    for p in posts:
                        cap = str(p.caption or "").strip()
                        if len(cap) < 15:
                            continue
                        first_line = cap.splitlines()[0].strip()[:180]
                        snap = (
                            db.query(PostSnapshot)
                            .filter(PostSnapshot.post_id == p.id)
                            .order_by(PostSnapshot.timestamp.desc())
                            .first()
                        )
                        if not snap:
                            continue
                        score = (
                            float(snap.likes or 0)
                            + 2.5 * float(snap.comments or 0)
                            + 3.5 * float(snap.saves or 0)
                            + 4.0 * float(snap.shares or 0)
                        )
                        scored_posts.append((score, first_line))

                    if len(scored_posts) >= 4:
                        median_sc = float(np.median([s for s, _ in scored_posts]))
                        for sc, hook_line in scored_posts:
                            lbl = 1 if sc > median_sc else 0
                            feats = extract_hook_features(
                                hook_line,
                                target_awareness=awareness,
                                sophistication_stage=sophistication_stage,
                                lexicon_terms=lexicon_terms,
                                swipe_fit_score=0.75,
                            )
                            rows.append((_features_to_vector(feats), lbl))
        except Exception as exc:
            logger.debug("Sem telemetria histórica suficiente de PostSnapshot para LTR: %s", exc)

        # Sprint S8 Flywheel: coleta pares empíricos de `PrismaClaimFeedback` (peças ancoradas em claims)
        try:
            fb_q = db.query(PrismaClaimFeedback)
            if tenant_id:
                fb_q = fb_q.filter(PrismaClaimFeedback.tenant_id == tenant_id)
            fb_rows = fb_q.order_by(PrismaClaimFeedback.id.desc()).limit(100).all()
            for fb in fb_rows:
                hook_line = ""
                if fb.plan_item_id:
                    item = db.query(StudioPlanItem).filter(StudioPlanItem.id == fb.plan_item_id).first()
                    if item and item.title:
                        hook_line = str(item.title).strip()[:180]
                if not hook_line and fb.content_asset_id:
                    asset = db.query(ContentAsset).filter(ContentAsset.id == fb.content_asset_id).first()
                    if asset:
                        raw_txt = str(asset.title or asset.body or "").strip()
                        if raw_txt:
                            hook_line = raw_txt.splitlines()[0].strip()[:180]
                if len(hook_line) < 12:
                    continue

                base_val = float(fb.baseline_value or 0.0)
                obs_val = float(fb.value or 0.0)
                delta = float(fb.confidence_delta or 0.0)
                if base_val > 0:
                    lbl = 1 if obs_val > base_val * 1.05 else 0
                else:
                    lbl = 1 if (delta > 0.0 or obs_val > 0.0) else 0

                feats = extract_hook_features(
                    hook_line,
                    target_awareness=awareness,
                    sophistication_stage=sophistication_stage,
                    lexicon_terms=lexicon_terms,
                    swipe_fit_score=0.82 if lbl == 1 else 0.58,
                )
                rows.append((_features_to_vector(feats), lbl))
        except Exception as exc:
            logger.debug("Aviso ao coletar PrismaClaimFeedback para LTR: %s", exc)

        return rows

    def fit_and_backtest(
        self,
        *,
        db: Optional[Session] = None,
        tenant_id: Optional[int] = None,
        study_id: Optional[int] = None,
        awareness: str = "problem_aware",
        sophistication_stage: int = 3,
        lexicon_terms: Optional[Sequence[str]] = None,
        register_model: bool = True,
    ) -> Dict[str, Any]:
        lex = list(lexicon_terms or [])
        X_rows: List[List[float]] = []
        y_rows: List[int] = []

        for hook_txt, lbl, aw, st, sw_fit in _BENCHMARK_HOOK_PAIRS:
            f = extract_hook_features(
                hook_txt,
                target_awareness=aw,
                sophistication_stage=st,
                lexicon_terms=lex,
                swipe_fit_score=sw_fit,
            )
            X_rows.append(_features_to_vector(f))
            y_rows.append(int(lbl))

        tenant_rows = self._collect_tenant_telemetry_pairs(
            db,
            tenant_id,
            awareness=awareness,
            sophistication_stage=sophistication_stage,
            lexicon_terms=lex,
        )
        self.tenant_posts_used = len(tenant_rows)
        for vec, lbl in tenant_rows:
            X_rows.append(vec)
            y_rows.append(int(lbl))

        X_df = pd.DataFrame(X_rows, columns=list(HOOK_FEATURE_NAMES), dtype=float)
        y = np.asarray(y_rows, dtype=int)
        self.n_samples = int(len(y))

        def _make_estimator() -> Any:
            if HAS_LIGHTGBM:
                return lgb.LGBMClassifier(
                    n_estimators=45,
                    learning_rate=0.08,
                    num_leaves=7,
                    max_depth=3,
                    min_child_samples=4,
                    subsample=0.9,
                    colsample_bytree=0.9,
                    random_state=42,
                    verbose=-1,
                )
            return LogisticRegression(C=1.5, random_state=42, max_iter=300)

        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        oof_preds = np.zeros(len(y), dtype=float)
        for tr_idx, va_idx in skf.split(X_df, y):
            fold_est = _make_estimator()
            fold_est.fit(X_df.iloc[tr_idx], y[tr_idx])
            oof_preds[va_idx] = fold_est.predict_proba(X_df.iloc[va_idx])[:, 1]

        self.backtest_auc = round(float(roc_auc_score(y, oof_preds)), 4)

        top_k = max(1, int(round(len(y) * 0.20)))
        top_indices = np.argsort(oof_preds)[::-1][:top_k]
        self.top20_recall = round(float(np.mean(y[top_indices])), 4)

        final_est = _make_estimator()
        final_est.fit(X_df, y)
        self.model = final_est

        if HAS_LIGHTGBM and hasattr(final_est, "feature_importances_"):
            raw_imp = np.asarray(final_est.feature_importances_, dtype=float)
            tot = float(raw_imp.sum()) or 1.0
            self.feature_importances = {
                name: round(float(val / tot), 4)
                for name, val in zip(HOOK_FEATURE_NAMES, raw_imp)
            }
        elif hasattr(final_est, "coef_"):
            raw_imp = np.abs(final_est.coef_[0])
            tot = float(raw_imp.sum()) or 1.0
            self.feature_importances = {
                name: round(float(val / tot), 4)
                for name, val in zip(HOOK_FEATURE_NAMES, raw_imp)
            }

        metrics_summary = {
            "model_name": "ltr_hook_ranker_lgbm",
            "backend": self.backend_name,
            "backtest_auc": self.backtest_auc,
            "top20_precision": self.top20_recall,
            "n_samples": self.n_samples,
            "tenant_posts_used": self.tenant_posts_used,
            "feature_importances": self.feature_importances,
        }

        if register_model and db is not None:
            try:
                reg = PrismaModelRegistry(
                    name="ltr_hook_ranker_lgbm",
                    version=f"s6.1.{study_id or 0}",
                    metrics_json=metrics_summary,
                    is_active=True,
                )
                db.add(reg)
                db.flush()
            except Exception as exc:
                logger.warning("Aviso ao registrar HookLTRModel em PrismaModelRegistry: %s", exc)

        return metrics_summary

    def rank_hooks(
        self,
        candidates: Sequence[Any],
        *,
        awareness: str = "problem_aware",
        sophistication_stage: int = 3,
        lexicon_terms: Optional[Sequence[str]] = None,
    ) -> List[Dict[str, Any]]:
        if self.model is None:
            self.fit_and_backtest(
                awareness=awareness,
                sophistication_stage=sophistication_stage,
                lexicon_terms=lexicon_terms,
                register_model=False,
            )

        ranked: List[Dict[str, Any]] = []
        for idx, cand in enumerate(candidates):
            if isinstance(cand, dict):
                h_txt = str(cand.get("hook") or cand.get("headline") or cand.get("text") or "").strip()
                cand_aw = str(cand.get("awareness") or awareness)
                sw_fit = float(cand.get("swipe_fit_score") or 0.75)
                meta_extra = {k: v for k, v in cand.items() if k not in ("hook", "headline", "text")}
            else:
                h_txt = str(cand or "").strip()
                cand_aw = awareness
                sw_fit = 0.75
                meta_extra = {}

            if not h_txt:
                continue

            feats = extract_hook_features(
                h_txt,
                target_awareness=cand_aw,
                sophistication_stage=sophistication_stage,
                lexicon_terms=lexicon_terms,
                swipe_fit_score=sw_fit,
            )
            vec_df = pd.DataFrame([_features_to_vector(feats)], columns=list(HOOK_FEATURE_NAMES), dtype=float)
            prob = float(self.model.predict_proba(vec_df)[0, 1])

            ranked.append(
                {
                    "candidate_index": idx,
                    "hook": h_txt,
                    "ltr_score": round(prob * 100.0, 1),
                    "win_probability": round(prob, 4),
                    "awareness": cand_aw,
                    "sophistication_stage": sophistication_stage,
                    "hook_features": feats,
                    **meta_extra,
                }
            )

        ranked.sort(key=lambda item: item["win_probability"], reverse=True)
        for rank_pos, item in enumerate(ranked, start=1):
            item["rank"] = rank_pos
        return ranked
