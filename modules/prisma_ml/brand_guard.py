"""
MARCO ZERO — PRISMA v3 (S6): Sistema de Marca Verificável & `Brand Guard` (`brand_guard.py`).

Unifica:
1. `business_profile` (`Meu Negócio`) como **fonte única de verdade** quando `declared` ou `prisma_accepted`.
2. Primal Branding / Cult Branding (`primary_archetype`, `shadow_risk`, `origin_myth`, `sacred_concepts`,
   `polarization`, `rituals`, `editorial_pillars`) integrado à Fase M do PRISMA.
3. Projeção automática e retrocompatível em `BrandEquity` e `BrandIdentity`.
4. `BrandGuardClassifier` (Regras determinísticas de `forbidden_terms`, Conselhos Regulatórios e AI Slop
   + Classificador Supervisionado TF-IDF + LogisticRegression de aderência ao sistema verbal da marca).
"""
from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion
from sqlalchemy.orm import Session

from database.models import BrandEquity, BrandIdentity

logger = logging.getLogger("prisma.ml.brand_guard")


UNIVERSAL_SLOP_PATTERNS: Tuple[str, ...] = (
    "arraste para cima",
    "clique no link da bio",
    "no mundo acelerado de hoje",
    "no cenario atual em constante mudanca",
    "desbloqueie seu potencial",
    "desvende os segredos",
    "segredo revelado",
    "formula magica",
    "fique rico rapido",
    "ganhe dinheiro dormindo",
    "revolucione sua jornada",
    "ultima chance imperdivel",
    "eleve seu patamar para o proximo nivel",
    "transformacao quantico-vibracional",
)

REGULATORY_FORBIDDEN_BY_COUNCIL: Dict[str, Tuple[str, ...]] = {
    "CFM": (
        "100% garantido",
        "cura definitiva",
        "resultado garantido",
        "sem nenhum risco",
        "antes e depois milagroso",
        "tratamento infalivel",
    ),
    "CFO": (
        "100% garantido",
        "sorriso perfeito garantido",
        "resultado garantido",
        "sem dor garantido",
        "promocao relampago de implante",
        "desconto imperdivel no clareamento",
    ),
    "CRP": (
        "cura garantida da ansiedade",
        "resultado imediato em 1 sessao",
        "100% garantido",
        "alta garantida",
    ),
    "OAB": (
        "causa ganha",
        "vitoria garantida",
        "indenizacao garantida",
        "consulta gratis chame agora",
        "processo sem risco de perder",
    ),
    "CVM": (
        "retorno garantido acima do cdi",
        "lucro certo sem risco",
        "dobrar seu patrimonio em 30 dias",
        "rentabilidade garantida",
    ),
    "CONAR": (
        "milagre comprovado",
        "cura instantanea",
        "100% garantido sem esforco",
    ),
}

ARCHETYPE_PROFILES: Dict[str, Dict[str, str]] = {
    "O Sábio / O Soberano": {
        "shadow_risk": "Arrogância acadêmica ou distanciamento frio que inibe a conexão prática com o comprador.",
        "ritual_default": "Diagnóstico Orientado a Evidências antes de qualquer prescrição comercial.",
    },
    "O Governante": {
        "shadow_risk": "Autoritarismo rígido ou inacessibilidade excessiva que trava o primeiro passo.",
        "ritual_default": "Revisão Executiva de Marcos e Padrão Ouro Inegociável.",
    },
    "O Sábio": {
        "shadow_risk": "Paralisia por análise teórica sem direção imediata de execução.",
        "ritual_default": "Auditoria de Causa-Raiz com Dados Reais.",
    },
    "O Criador": {
        "shadow_risk": "Perfeccionismo artesanal que atrasa a escala e a clareza comercial.",
        "ritual_default": "Engenharia Autoral Sob Medida (Zero Templates Prontos).",
    },
    "O Fora-da-Lei": {
        "shadow_risk": "Rebeldia performática sem método sólido de sustentação pós-venda.",
        "ritual_default": "Desconstrução Semanal das Mentiras Confortáveis da Categoria.",
    },
    "O Cuidador": {
        "shadow_risk": "Excesso de acolhimento paternalista que dilui a firmeza técnica da recomendação.",
        "ritual_default": "Escuta Estruturada e Protocolo Seguro de Acompanhamento.",
    },
}


def _strip_accents(text: str) -> str:
    if not text:
        return ""
    norm = unicodedata.normalize("NFKD", str(text))
    return "".join(ch for ch in norm if not unicodedata.combining(ch)).lower()


def _parse_terms_list(raw_val: Any) -> List[str]:
    if not raw_val:
        return []
    if isinstance(raw_val, (list, tuple, set)):
        items = [str(x).strip() for x in raw_val if str(x).strip()]
    else:
        txt = str(raw_val)
        # Extrai termos entre aspas simples/duplas + itens separados por vírgula/ponto-e-vírgula/quebra de linha
        quoted = [m.strip() for m in re.findall(r"['\"]([^'\"]{3,80})['\"]", txt)]
        parts = [p.strip(" '\"\t\r\n.") for p in re.split(r"[,;\n|]+", txt)]
        items = quoted + parts

    cleaned: List[str] = []
    seen: set[str] = set()
    generic_descriptors = {
        "gatilhos baratos",
        "promessas exageradas",
        "jargoes genericos de marketing",
        "jargoes genericos de ia",
    }
    for it in items:
        norm = _strip_accents(it).strip()
        if len(norm) < 3 or norm in seen:
            continue
        seen.add(norm)
        if norm in generic_descriptors:
            continue
        cleaned.append(it.strip())
    return cleaned


def _parse_pillars_list(raw_val: Any) -> List[str]:
    if not raw_val:
        return []
    if isinstance(raw_val, (list, tuple)):
        out = [str(x).strip() for x in raw_val if str(x).strip()]
        return out[:6]
    parts = [p.strip() for p in re.split(r"[|\n;]+", str(raw_val)) if p.strip()]
    if len(parts) == 1 and "," in parts[0]:
        parts = [p.strip() for p in parts[0].split(",") if p.strip()]
    return parts[:6]


def infer_regulatory_body(briefing: Dict[str, Any], subniche_resolution: Optional[Dict[str, Any]] = None) -> Optional[str]:
    sub = subniche_resolution or {}
    reg = str(sub.get("regulatory_council") or briefing.get("regulatory_body") or "").strip().upper()
    if reg in REGULATORY_FORBIDDEN_BY_COUNCIL:
        return reg

    macro = str(sub.get("macro_slug") or briefing.get("macro_niche_slug") or "").lower()
    blob = _strip_accents(
        f"{macro} {briefing.get('study_name', '')} {briefing.get('business_description', '')}"
    )
    if "odont" in blob or "dentist" in blob or "ortodont" in blob or "implantodont" in blob:
        return "CFO"
    if any(k in blob for k in ("medic", "dermatolog", "cirurgi", "endocrin", "cardiolog", "clinica medica")):
        return "CFM"
    if any(k in blob for k in ("psicolog", "psicanal", "terapia cognitiv")):
        return "CRP"
    if any(k in blob for k in ("advocac", "juridic", "advogad", "tributari", "trabalhist")):
        return "OAB"
    if any(k in blob for k in ("investiment", "wealth", "assessoria financeira", "carteira recomendada")):
        return "CVM"
    return None


def build_verifiable_brand_system(
    briefing: Dict[str, Any],
    *,
    persona_v2: Optional[Dict[str, Any]] = None,
    market_v2: Optional[Dict[str, Any]] = None,
    phase_m: Optional[Dict[str, Any]] = None,
    business_profile: Optional[Dict[str, Any]] = None,
    business_profile_meta: Optional[Dict[str, Any]] = None,
    subniche_resolution: Optional[Dict[str, Any]] = None,
    regulatory_body: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Constrói o `brand_system` verificável (Primal Branding + Regras Auditáveis), respeitando
    `business_profile` como fonte única de verdade quando o campo foi declarado/aceito pelo cliente.
    """
    bp = business_profile or {}
    bp_meta = business_profile_meta or {}
    p_v2 = persona_v2 or {}
    m_v2 = market_v2 or {}
    fm = phase_m or {}

    verbal = fm.get("verbal_system") if isinstance(fm.get("verbal_system"), dict) else {}
    assets = fm.get("distinctive_brand_assets") if isinstance(fm.get("distinctive_brand_assets"), dict) else {}
    territories = fm.get("editorial_territories") if isinstance(fm.get("editorial_territories"), list) else []

    def _is_trusted(field_name: str) -> bool:
        src = (bp_meta.get(field_name) or {}).get("source", "default")
        return src in ("declared", "prisma_accepted") and bool(bp.get(field_name))

    # 1. Arquétipo Primário + Sombra
    if _is_trusted("brand_archetype"):
        primary_archetype = str(bp["brand_archetype"]).strip()
        archetype_source = (bp_meta.get("brand_archetype") or {}).get("source", "declared")
    else:
        btype = _strip_accents(str(briefing.get("business_type") or ""))
        if "saude" in btype or "clinica" in btype:
            primary_archetype = "O Sábio / O Cuidador"
        elif "b2b" in btype or "consultoria" in btype:
            primary_archetype = "O Sábio / O Soberano"
        else:
            primary_archetype = "O Sábio / O Soberano"
        archetype_source = "prisma_synthesized"

    arch_ref = ARCHETYPE_PROFILES.get(primary_archetype) or ARCHETYPE_PROFILES["O Sábio / O Soberano"]

    # 2. Tom de Voz
    if _is_trusted("tone_of_voice"):
        tone_str = str(bp["tone_of_voice"]).strip()
        tone_adjs = [t.strip() for t in re.split(r"[,;/|]+", tone_str) if t.strip()][:5]
    else:
        raw_adjs = (verbal.get("tone_of_voice") or {}).get("adjectives") or ["Soberano", "Empírico", "Pragmático", "Preciso"]
        tone_adjs = [str(a).strip() for a in raw_adjs if str(a).strip()][:5]
        tone_str = ", ".join(tone_adjs)

    # 3. Pilares Editoriais
    if _is_trusted("editorial_pillars"):
        editorial_pillars = _parse_pillars_list(bp["editorial_pillars"])
    else:
        editorial_pillars = [
            str(t.get("name") or "").split("·")[-1].strip()
            for t in territories[:4]
            if isinstance(t, dict) and t.get("name")
        ]
        if not editorial_pillars:
            editorial_pillars = [
                f"Diagnóstico Empírico em {briefing.get('study_name', 'Categoria')}",
                f"Mecanismo Proprietário ({briefing.get('unique_mechanism') or 'Método Autoral'})",
                "Estudos de Caso & Provas Auditáveis",
                "Desconstrução de Mitos da Categoria",
            ]

    # 4. Termos Proibidos (Cliente + Conselho Regulatório + Universal Anti-Slop)
    reg_council = regulatory_body or infer_regulatory_body(briefing, subniche_resolution)
    client_forbidden = _parse_terms_list(bp.get("forbidden_terms")) if _is_trusted("forbidden_terms") else []
    default_forbidden = [
        "arraste para cima",
        "clique no link da bio",
        "fórmula mágica",
        "segredo revelado",
        "fique rico rápido",
        "no mundo acelerado de hoje",
        "desbloqueie seu potencial",
    ]
    council_forbidden = list(REGULATORY_FORBIDDEN_BY_COUNCIL.get(reg_council or "", ()))

    forbidden_terms: List[str] = []
    seen_forb: set[str] = set()
    for term in client_forbidden + council_forbidden + default_forbidden:
        nt = _strip_accents(term).strip()
        if len(nt) >= 3 and nt not in seen_forb:
            seen_forb.add(nt)
            forbidden_terms.append(term)

    # 5. Vocabulário Distintivo & Conceitos Sagrados (Primal Branding)
    lexicon_terms = [
        str(x.get("term")).strip()
        for x in (p_v2.get("lexicon") or [])[:12]
        if isinstance(x, dict) and x.get("term") and len(str(x.get("term")).strip()) >= 4
    ]
    sig_concepts = [str(x).strip() for x in (assets.get("signature_concepts") or []) if str(x).strip()]
    tribal_vocab = [str(x).strip() for x in (assets.get("tribal_vocabulary") or []) if str(x).strip()]
    mech = str(bp.get("unique_mechanism") if _is_trusted("unique_mechanism") else briefing.get("unique_mechanism") or "").strip()
    if mech and mech not in sig_concepts:
        sig_concepts.insert(0, mech)

    allowed_vocabulary: List[str] = []
    seen_allow: set[str] = set()
    for w in sig_concepts + tribal_vocab + lexicon_terms:
        nw = _strip_accents(w)
        if nw and nw not in seen_allow and nw not in seen_forb:
            seen_allow.add(nw)
            allowed_vocabulary.append(w)

    enemy = str(
        bp.get("common_enemy")
        if _is_trusted("common_enemy")
        else ((m_v2.get("errc") or {}).get("eliminar") or ["Promessas rasas e comoditizadas sem evidência real"])[0]
    ).strip()

    study_name = str(briefing.get("study_name") or bp.get("niche") or "Especialidade").strip()
    owner_name = str(briefing.get("owner_name") or bp.get("founder_name") or "Especialista").strip()

    sacred_concepts = [
        {
            "concept": mech or f"Protocolo Diagnóstico {study_name}",
            "meaning": f"Substitui o improviso do mercado por critério técnico auditável em {study_name}.",
        },
        {
            "concept": "Evidência Antes da Promessa",
            "meaning": "Toda recomendação parte de sinais reais do comprador e métricas verificáveis.",
        },
        {
            "concept": "Custo Invisível da Inação",
            "meaning": "Tangibilizar quanto o cliente perde mantendo o método antigo e ineficiente.",
        },
    ]

    polarization = {
        "we_stand_for": str(verbal.get("value_proposition") or bp.get("core_promise") or f"Rigor técnico e clareza em {study_name}"),
        "common_enemy": enemy,
        "who_is_not_for": "Curiosos em busca de atalhos milagrosos, fórmulas copiadas ou leilão de preço baixo.",
    }

    rituals = [
        arch_ref["ritual_default"],
        f"Triagem qualificada com foco em resolver '{briefing.get('main_objection_from_clients') or 'a fricção real de execução'}'.",
        "Revisão periódica de indicadores reais sem métricas de vaidade.",
    ]

    origin_myth = (
        f"Diante de um mercado de {study_name} saturado por '{enemy}', {owner_name} estruturou "
        f"{mech or 'um método proprietário'} para entregar previsibilidade real sem apelações comerciais."
    )

    verifiable_rules = [
        {
            "rule_id": "BG-01",
            "name": "Zero Termos Proibidos da Marca",
            "type": "hard_gate",
            "description": f"Bloqueia imediatamente qualquer ocorrência dos {len(forbidden_terms)} termos vetados.",
        },
        {
            "rule_id": "BG-02",
            "name": f"Conformidade Ética e Regulatória ({reg_council or 'CONAR'})",
            "type": "hard_gate",
            "description": "Impede promessas de resultado garantido, cura infalível ou mercantilização vedada.",
        },
        {
            "rule_id": "BG-03",
            "name": "Filtro Anti-Clichê e Anti-Slop de IA",
            "type": "hard_gate",
            "description": "Rejeita aberturas genéricas de IA e CTAs desgastados ('arraste para cima', 'fórmula mágica').",
        },
        {
            "rule_id": "BG-04",
            "name": "Ressonância Lexical & Ativos Distintivos",
            "type": "ml_scored",
            "description": "Premia presença do vocabulário real da persona (Monroe Log-Odds) e conceitos proprietários.",
        },
        {
            "rule_id": "BG-05",
            "name": "Sobriedade Tipográfica",
            "type": "rule_scored",
            "description": "Penaliza excesso de exclamações (!!!), CAIXA ALTA apelativa e urgência artificial.",
        },
    ]

    # Exemplares positivos e negativos explícitos para calibrar o classificador supervisionado
    positive_exemplars = [
        str(verbal.get("value_proposition") or ""),
        str(verbal.get("elevator_pitch_30s") or ""),
        *([str(m) for m in (verbal.get("manifesto") or []) if m]),
        origin_myth,
        f"Em {study_name}, o diagnóstico preciso com {mech or 'critério técnico'} evita retrabalho e protege sua margem.",
        f"Por que a maioria erra em {study_name}: tratam sintomas superficiais em vez de medir a causa-raiz.",
        f"Dados de campo mostram como estruturar {study_name} com previsibilidade, ética e acompanhamento real.",
        f"3 critérios objetivos para avaliar {mech or study_name} antes de tomar sua próxima decisão.",
        f"Quando o paciente ou cliente hesita por '{briefing.get('main_objection_from_clients') or 'insegurança'}', clareza de protocolo resolve.",
        *([f"Análise prática sobre {p} aplicada a {study_name} com indicadores reais." for p in editorial_pillars]),
        *([f"Na prática clínica e estratégica de {study_name}, {w} define o padrão de entrega." for w in allowed_vocabulary[:6]]),
    ]
    positive_exemplars = [x.strip() for x in positive_exemplars if len(x.strip()) >= 20]

    negative_exemplars = [
        "Descubra o segredo revelado e a fórmula mágica para ficar rico rápido sem esforço nenhum!!!",
        "Arraste para cima e clique no link da bio agora mesmo, última chance imperdível 100% garantido!",
        "No mundo acelerado de hoje, desbloqueie seu potencial máximo e revolucione sua jornada rumo ao topo!",
        "Promoção relâmpago milagrosa com resultado garantido em 24 horas sem nenhum risco para você!",
        "Ganhe dinheiro dormindo com esse hack secreto que os gurus esconderam de você, vagas acabando!!!",
        "Causa ganha e vitória garantida! Chame agora na consulta grátis e mude sua vida para sempre!",
        *([f"Use {ft} agora mesmo para ter sucesso instantâneo!" for ft in forbidden_terms[:8]]),
    ]

    return {
        "source_of_truth": "business_profile",
        "archetype_provenance": archetype_source,
        "primary_archetype": primary_archetype,
        "shadow_risk": arch_ref["shadow_risk"],
        "tone_of_voice": tone_str,
        "tone_adjectives": tone_adjs,
        "origin_myth": origin_myth,
        "sacred_concepts": sacred_concepts,
        "polarization": polarization,
        "rituals": rituals,
        "editorial_pillars": editorial_pillars,
        "allowed_vocabulary": allowed_vocabulary[:20],
        "forbidden_terms": forbidden_terms,
        "regulatory_body": reg_council or "CONAR",
        "verifiable_rules": verifiable_rules,
        "study_context": {
            "study_name": study_name,
            "unique_mechanism": mech,
            "owner_name": owner_name,
        },
        "_training_positive": positive_exemplars,
        "_training_negative": negative_exemplars,
    }


def project_brand_system_to_legacy_tables(
    db: Session,
    *,
    tenant_id: int,
    brand_system: Dict[str, Any],
) -> None:
    """
    Projeta `brand_system` (derivado de `business_profile` + PRISMA M) nas tabelas
    `BrandEquity` e `BrandIdentity` para manter compatibilidade total com `CultBrandEngine` e módulos legados.
    """
    if not tenant_id or not isinstance(brand_system, dict):
        return

    public_dna = {k: v for k, v in brand_system.items() if not str(k).startswith("_")}

    eq = db.query(BrandEquity).filter(BrandEquity.tenant_id == tenant_id).first()
    if not eq:
        eq = BrandEquity(tenant_id=tenant_id)
        db.add(eq)

    eq.archetype = str(brand_system.get("primary_archetype") or "O Sábio")[:80]
    eq.tone_of_voice = str(brand_system.get("tone_of_voice") or "Soberano, Empírico, Pragmático")[:220]
    eq.lexicon_tribal = list(brand_system.get("allowed_vocabulary") or [])[:15]
    eq.lexicon_taboo = list(brand_system.get("forbidden_terms") or [])[:20]
    pol = brand_system.get("polarization") if isinstance(brand_system.get("polarization"), dict) else {}
    eq.category_pov = str(pol.get("we_stand_for") or "")[:500]
    eq.shadow_fear = str(brand_system.get("shadow_risk") or "")[:500]
    eq.mimetic_rival = str(pol.get("common_enemy") or "")[:240]
    eq.brand_rituals = list(brand_system.get("rituals") or [])[:6]

    ident = db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant_id).first()
    if not ident:
        ident = BrandIdentity(tenant_id=tenant_id, dna_payload=public_dna)
        db.add(ident)
    else:
        ident.dna_payload = public_dna

    db.flush()


class BrandGuardClassifier:
    """
    Classificador híbrido (Regras determinísticas + TF-IDF char/word + LogisticRegression)
    para auditoria em tempo real de microtextos, legendas, roteiros e lotes de aprovação.
    """

    def __init__(self, brand_system: Dict[str, Any]):
        self.brand_system = brand_system or {}
        self.vectorizer = FeatureUnion(
            [
                ("word", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, min_df=1, max_features=1200)),
                ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, min_df=1, max_features=2000)),
            ]
        )
        self.clf: Optional[LogisticRegression] = None
        self._fit_internal_classifier()

    def _fit_internal_classifier(self) -> None:
        pos = list(self.brand_system.get("_training_positive") or [])
        neg = list(self.brand_system.get("_training_negative") or [])
        study_ctx = self.brand_system.get("study_context") or {}
        s_name = study_ctx.get("study_name") or "especialidade"
        mech = study_ctx.get("unique_mechanism") or "metodo estruturado"

        if len(pos) < 6:
            pos.extend(
                [
                    f"Diagnóstico técnico em {s_name} fundamentado em dados e protocolo claro.",
                    f"Como estruturar {mech} com previsibilidade, margem e acompanhamento sério.",
                    f"Estudo de caso real em {s_name}: critérios práticos antes de decidir.",
                    "Análise comparativa de processo, evidência empírica e segurança na entrega.",
                    "Orientação objetiva para evitar retrabalho e desperdício de orçamento.",
                    "Clareza de etapas, transparência de indicadores e respeito ao comprador.",
                ]
            )
        if len(neg) < 6:
            neg.extend(
                [
                    "Segredo revelado e fórmula mágica para enriquecer rápido sem esforço!",
                    "Arraste para cima e clique no link da bio agora, última chance imperdível!",
                    "No mundo acelerado de hoje desbloqueie seu potencial máximo!",
                    "100% garantido milagre instantâneo sem nenhum risco chame já!",
                    "Hack infalível que ninguém te conta para explodir vendas da noite pro dia!",
                    "Causa ganha e resultado garantido com desconto relâmpago hoje!",
                ]
            )

        texts = [_strip_accents(t) for t in (pos + neg)]
        labels = np.array([1] * len(pos) + [0] * len(neg), dtype=int)
        try:
            X = self.vectorizer.fit_transform(texts)
            clf = LogisticRegression(C=2.0, class_weight="balanced", random_state=42, max_iter=300)
            clf.fit(X, labels)
            self.clf = clf
        except Exception as exc:
            logger.warning("BrandGuardClassifier fallback para heurística pura: %s", exc)
            self.clf = None

    def evaluate(self, text_or_piece: Any, *, threshold: float = 75.0) -> Dict[str, Any]:
        if isinstance(text_or_piece, dict):
            parts = [
                str(text_or_piece.get("hook") or ""),
                str(text_or_piece.get("body") or ""),
                str(text_or_piece.get("cta") or ""),
            ]
            slides = text_or_piece.get("slides")
            if isinstance(slides, list):
                for sl in slides:
                    if isinstance(sl, dict):
                        parts.append(f"{sl.get('headline', '')} {sl.get('body', '')}")
            full_text = "\n".join(p.strip() for p in parts if p and p.strip())
        else:
            full_text = str(text_or_piece or "").strip()

        if not full_text:
            return {
                "score": 0.0,
                "passed": False,
                "status": "needs_review",
                "threshold": threshold,
                "violations": [{"rule_id": "BG-00", "severity": "high", "term": "empty_text", "reason": "Texto vazio."}],
                "matched_brand_markers": [],
                "ml_adherence_prob": 0.0,
                "rewrite_suggestions": ["Preencha o gancho, desenvolvimento e CTA com evidências do estudo."],
            }

        norm_text = _strip_accents(full_text)
        violations: List[Dict[str, str]] = []

        # 1. Hard Gate BG-01: Forbidden terms da marca
        for f_term in self.brand_system.get("forbidden_terms") or []:
            nf = _strip_accents(str(f_term)).strip()
            if len(nf) >= 3 and nf in norm_text:
                violations.append(
                    {
                        "rule_id": "BG-01",
                        "severity": "critical",
                        "term": str(f_term),
                        "reason": f"Contém termo explicitamente proibido pela marca: '{f_term}'.",
                    }
                )

        # 2. Hard Gate BG-02: Conselho Regulatório (CFM / CFO / OAB / CRP / CVM / CONAR)
        reg = str(self.brand_system.get("regulatory_body") or "CONAR").upper()
        for r_term in REGULATORY_FORBIDDEN_BY_COUNCIL.get(reg, ()):
            nr = _strip_accents(r_term)
            if nr and nr in norm_text:
                if not any(_strip_accents(v["term"]) == nr for v in violations):
                    violations.append(
                        {
                            "rule_id": "BG-02",
                            "severity": "critical",
                            "term": r_term,
                            "reason": f"Violação ético-regulatória ({reg}): '{r_term}'.",
                        }
                    )

        # 3. Hard Gate BG-03: AI Slop & Hype Universal
        for s_term in UNIVERSAL_SLOP_PATTERNS:
            if s_term in norm_text:
                if not any(_strip_accents(v["term"]) == s_term for v in violations):
                    violations.append(
                        {
                            "rule_id": "BG-03",
                            "severity": "high",
                            "term": s_term,
                            "reason": f"Clichê desgastado / AI slop detectado: '{s_term}'.",
                        }
                    )

        # 4. BG-05: Hype tipográfico (excesso de '!!!' ou palavras longas em CAPS gritando fora de rubricas de roteiro)
        prose_without_stage_headers = re.sub(
            r"(\[[^\]]+\]|^(?:SLIDE|TELA|PILAR|PE[ÇC]A)\s+\d+[^\n]*|^===[^\n]+===)",
            " ",
            full_text,
            flags=re.MULTILINE,
        )
        exclamations = prose_without_stage_headers.count("!")
        shouting_words = re.findall(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{5,}\b", prose_without_stage_headers)
        # Ignora siglas conhecidas ou palavras-chave únicas de CTA do Estúdio
        allowed_caps = {
            "PRISMA", "SEU", "TOQUE", "AUTORAL", "REELS", "STORIES", "CTA",
            "CFO", "CFM", "OAB", "CRP", "CVM", "CONAR", "LGPD", "WHATSAPP",
            "DIAGNOSTICO", "ROTEIRO", "METODO", "MAPA", "PROTOCOLO",
        }
        real_shouting = [w for w in shouting_words if w not in allowed_caps]
        typo_penalty = 0.0
        if exclamations >= 3 or len(real_shouting) >= 4:
            typo_penalty = 24.0
            violations.append(
                {
                    "rule_id": "BG-05",
                    "severity": "medium",
                    "term": "tipografia_apelativa",
                    "reason": "Excesso de exclamações ou CAIXA ALTA apelativa incompatível com o tom da marca.",
                }
            )

        # 5. Marcadores positivos de marca e vocabulário técnico
        matched_markers: List[str] = []
        for marker in self.brand_system.get("allowed_vocabulary") or []:
            nm = _strip_accents(str(marker)).strip()
            if len(nm) >= 4 and nm in norm_text:
                matched_markers.append(str(marker))

        # Sinais estruturais de sobriedade e especificidade técnica/clínica/estratégica
        sobriety_signals = re.findall(
            r"(\b\d+%?|\bcrit[eé]ri|\bdiagn[oó]stic|\bm[eé]tod|\bprotocol|\bevid[eê]nc|\bpasso|\bcaso|\bpacient|\bclient|\bdecis|\bmargem|\bprazo|\bris[co]|\ban[aá]lis|\bcl[ií]nic|\bt[eé]cnic|\bfuncion|\bplanej|\bavaliac|\bconsult|\bmanutenc|\bconservad|\bestrutur|\bproporc|\bensai)",
            norm_text,
        )

        # 6. Probabilidade supervisionada TF-IDF (word + char_wb) + LogisticRegression
        ml_prob = 0.65
        if self.clf is not None:
            try:
                vec = self.vectorizer.transform([norm_text])
                ml_prob = float(self.clf.predict_proba(vec)[0, 1])
            except Exception:
                ml_prob = 0.65

        # Score base calibrado (0..100)
        base_score = 59.5 + (33.0 * ml_prob)
        marker_bonus = min(10.0, len(matched_markers) * 4.0)
        sobriety_bonus = min(9.0, len(sobriety_signals) * 2.5)
        length_penalty = 12.0 if len(full_text) < 22 else 0.0

        raw_score = base_score + marker_bonus + sobriety_bonus - typo_penalty - length_penalty

        has_critical = any(v["severity"] in ("critical", "high") for v in violations)
        if has_critical:
            final_score = min(44.0, max(12.0, raw_score - 45.0))
            passed = False
        else:
            final_score = min(99.0, max(0.0, raw_score))
            passed = bool(final_score >= threshold and len(violations) == 0)

        rewrite_suggestions: List[str] = []
        for v in violations[:3]:
            rewrite_suggestions.append(
                f"Remova '{v['term']}' e substitua por evidência concreta ou critério do método proprietário."
            )
        if not passed and not rewrite_suggestions:
            rewrite_suggestions.append(
                "Incorpore termos do léxico da persona, dados verificáveis e o mecanismo único da marca."
            )

        return {
            "score": round(final_score, 1),
            "passed": passed,
            "status": "approved" if passed else "needs_review",
            "threshold": threshold,
            "regulatory_body": reg,
            "violations": violations,
            "matched_brand_markers": matched_markers[:8],
            "ml_adherence_prob": round(ml_prob, 4),
            "rewrite_suggestions": rewrite_suggestions,
        }


def evaluate_brand_guard(
    text_or_piece: Any,
    brand_system: Dict[str, Any],
    *,
    threshold: float = 75.0,
) -> Dict[str, Any]:
    clf = BrandGuardClassifier(brand_system)
    return clf.evaluate(text_or_piece, threshold=threshold)


def sanitize_piece_with_brand_guard(
    piece: Dict[str, Any],
    brand_system: Dict[str, Any],
    *,
    threshold: float = 75.0,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Audita uma peça gerada pelo `TriangulationEngine`; caso algum termo proibido tenha escapado
    em geração automática, neutraliza o termo preservando `[SEU TOQUE AUTORAL]` e retorna `(peça, laudo)`.
    """
    clf = BrandGuardClassifier(brand_system)
    initial_report = clf.evaluate(piece, threshold=threshold)
    if initial_report["passed"] or not initial_report["violations"]:
        return piece, initial_report

    cleaned = dict(piece)
    all_forbidden = list(brand_system.get("forbidden_terms") or []) + list(UNIVERSAL_SLOP_PATTERNS)

    def _scrub(val: str) -> str:
        out = val
        for ft in all_forbidden:
            if not ft or len(str(ft)) < 3:
                continue
            pattern = re.compile(re.escape(str(ft)), flags=re.IGNORECASE)
            out = pattern.sub("critério técnico comprovado", out)
        return out

    for key in ("hook", "body", "cta"):
        if isinstance(cleaned.get(key), str):
            cleaned[key] = _scrub(cleaned[key])

    if isinstance(cleaned.get("slides"), list):
        new_slides = []
        for sl in cleaned["slides"]:
            if isinstance(sl, dict):
                sl_c = dict(sl)
                if isinstance(sl_c.get("headline"), str):
                    sl_c["headline"] = _scrub(sl_c["headline"])
                if isinstance(sl_c.get("body"), str):
                    sl_c["body"] = _scrub(sl_c["body"])
                new_slides.append(sl_c)
            else:
                new_slides.append(sl)
        cleaned["slides"] = new_slides

    post_report = clf.evaluate(cleaned, threshold=threshold)
    post_report["auto_sanitized"] = True
    post_report["initial_violations_count"] = len(initial_report["violations"])
    return cleaned, post_report
