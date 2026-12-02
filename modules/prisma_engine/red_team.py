"""
MARCO ZERO — PRISMA v3 (S7): Agente Red Team Falsificacionista & Auditoria de Claims (`red_team.py`).

Princípio Popperiano (Falsificacionismo, Proposta v3 §2 & §4):
- Para cada `PrismaClaim` crítico do estudo, o Agente Red Team procura ativamente **contra-evidência**
  na base empírica (`PrismaEvidence`), gravando vínculos rastreáveis `prisma_claim_evidence(role='counter')`.
- Penaliza a confiança posterior via atualização em log-odds quando encontra sinais contraditórios reais:
  - `survived`: evidência de suporte supera contra-evidência (>= 2.2x) com >= 3 sinais de >= 2 fontes.
  - `challenged`: contra-evidência substancial encontrada (recalibrando `status` para `hypothesis` ou `verdict='refuted'`).
  - `hypothesis_untested`: amostra ainda insuficiente para selo definitivo.
- Fornece `audit_claims_support` para auditar lotes de até 50+ claims quanto a rastreabilidade,
  independência de fontes e honestidade epistêmica (meta: >= 92% de claims suportados).
"""
from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaClaim, PrismaClaimEvidence, PrismaEvidence
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema

_STOPWORDS = {
    "para", "como", "mais", "menos", "muito", "muita", "isso", "esse", "essa",
    "este", "esta", "pelo", "pela", "pelos", "pelas", "seus", "suas", "nosso",
    "nossa", "quem", "qual", "quais", "onde", "quando", "porque", "sobre",
    "entre", "sempre", "nunca", "todo", "toda", "todos", "todas", "fazer",
    "cliente", "clientes", "mercado", "negocio", "marca", "metodo", "hipotese",
}

# Marcadores explícitos de refutação / satisfação oposta a uma dor / rejeição de uma tese
_PAIN_DISCONFIRM_PATTERNS = re.compile(
    r"\b(nao tive problema|sem dor|super rapido|muito rapido|facil de aplicar|vale cada centavo|"
    r"preco justo|barato pelo que entrega|zero desgaste|nenhum arrependimento|funcionou de primeira|"
    r"atendimento impecavel|resultado imediato e seguro|nao sinto medo|tranquilo desde o inicio)\b"
)

_THESIS_REJECTION_PATTERNS = re.compile(
    r"\b(nao funciona|odeio|cansei de|arrependimento|perda de tempo|furada|golpe|propaganda enganosa|"
    r"nao compraria|nunca funcionou|pior experiencia|teoria demais|curso longo ninguem assiste|"
    r"promessa vazia|falso|mito|inutil|desisti)\b"
)

_NEGATIVE_CLAIM_KINDS = {"dor", "objecao", "crenca_limitante", "gargalo_mercado", "inimigo_comum"}
_POSITIVE_CLAIM_KINDS = {
    "desejo",
    "posicionamento",
    "mecanismo_unico",
    "proposta_valor",
    "oportunidade_oceano_azul",
    "arbitragem_internacional",
}


def _strip_accents(text: str) -> str:
    if not text:
        return ""
    n = unicodedata.normalize("NFKD", str(text))
    return "".join(ch for ch in n if not unicodedata.combining(ch)).lower()


def _tokens(text: str) -> set[str]:
    asc = _strip_accents(text)
    return {w for w in re.findall(r"[a-z0-9]{4,}", asc) if w not in _STOPWORDS}


def _logit(p: float) -> float:
    clamped = min(0.99, max(0.01, float(p)))
    return math.log(clamped / (1.0 - clamped))


def _sigmoid(x: float) -> float:
    xc = min(8.0, max(-8.0, float(x)))
    return 1.0 / (1.0 + math.exp(-xc))


def _detect_counter_signal_score(
    claim: PrismaClaim,
    claim_toks: set[str],
    ev: PrismaEvidence,
    support_ev_ids: set[int],
) -> float:
    """
    Pontua (`0.0 .. 1.0`) o quão fortemente `ev` contradiz `claim`.
    Retorna `0.0` quando não há contradição temática real.
    """
    ev_norm = _strip_accents(f"{ev.excerpt or ''} {ev.context or ''}")
    ev_toks = _tokens(ev_norm)
    overlap = len(claim_toks & ev_toks)
    if overlap == 0:
        return 0.0

    # Verifica polaridade da crença quando for `client_hypothesis`
    claim_norm = _strip_accents(claim.client_belief_text or claim.text or "")
    is_neg_claim = (
        claim.kind in _NEGATIVE_CLAIM_KINDS
        or (
            claim.kind == "client_hypothesis"
            and any(k in claim_norm for k in ("medo", "falta", "acha que precisa", "nao tem", "caro", "demora"))
            and not any(k in claim_norm for k in ("querem curso longo", "preferem teoria", "adoram"))
        )
    )

    sentiment = str((ev.classification or {}).get("sentiment") or "").lower()
    ev_type = str(ev.evidence_type or "").lower()

    contradiction_strength = 0.0
    if is_neg_claim:
        # Claim afirma uma dor/fricção; contra-evidência é relato explícito de ausência dessa dor no mesmo tópico
        if _PAIN_DISCONFIRM_PATTERNS.search(ev_norm):
            contradiction_strength = 0.72 + min(0.25, overlap * 0.08)
        elif sentiment == "positivo" and ev_type in ("elogio", "resultado") and overlap >= 2:
            contradiction_strength = 0.55 + min(0.20, overlap * 0.06)
    else:
        # Claim propõe desejo/tese/hipótese positiva; contra-evidência é rejeição explícita dessa abordagem
        if _THESIS_REJECTION_PATTERNS.search(ev_norm):
            contradiction_strength = 0.75 + min(0.22, overlap * 0.08)
        elif ev.id not in support_ev_ids and sentiment == "negativo" and ev_type in ("reclamacao", "contradicao") and overlap >= 2:
            contradiction_strength = 0.56 + min(0.20, overlap * 0.06)

    # Se já foi marcado como suporte direto, só aceita como contra-evidência se houver marcador explícito forte (>=0.72)
    if ev.id in support_ev_ids and contradiction_strength < 0.72:
        return 0.0

    return round(min(1.0, contradiction_strength), 3)


def run_red_team_on_study_claims(
    db: Session,
    *,
    study_id: int,
    claims: Optional[Sequence[PrismaClaim]] = None,
    evidences: Optional[Sequence[PrismaEvidence]] = None,
) -> Dict[str, Any]:
    """
    Executa o Agente Red Team sobre todos os `PrismaClaim`s do estudo, persistindo contra-evidências
    (`prisma_claim_evidence(role='counter')`) e atualizando `red_team_status`, `red_team_notes` e `confidence`.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    claim_rows: List[PrismaClaim] = (
        list(claims)
        if claims is not None
        else db.query(PrismaClaim).filter(PrismaClaim.study_id == study_id).order_by(PrismaClaim.id.asc()).all()
    )
    ev_list: List[PrismaEvidence] = (
        list(evidences)
        if evidences is not None
        else db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study_id).all()
    )

    if not claim_rows:
        return {
            "total_evaluated": 0,
            "survived_count": 0,
            "challenged_count": 0,
            "hypothesis_untested_count": 0,
            "counter_links_created": 0,
            "survival_rate": 1.0,
        }

    # Remove vínculos `counter` anteriores destes claims para reexecução idempotente
    claim_ids_int = [c.id for c in claim_rows if c.id is not None]
    if claim_ids_int:
        db.query(PrismaClaimEvidence).filter(
            PrismaClaimEvidence.claim_id.in_(claim_ids_int),
            PrismaClaimEvidence.role == "counter",
        ).delete(synchronize_session=False)
        db.flush()

    survived_cnt = 0
    challenged_cnt = 0
    untested_cnt = 0
    counter_links_total = 0

    for claim in claim_rows:
        sup_links = (
            db.query(PrismaClaimEvidence)
            .filter(PrismaClaimEvidence.claim_id == claim.id, PrismaClaimEvidence.role == "support")
            .all()
        )
        support_ev_ids = {lk.evidence_id for lk in sup_links}
        support_weight = sum(float(lk.weight or 0.6) for lk in sup_links)
        if support_weight == 0.0 and claim.n_evidences > 0:
            support_weight = float(claim.n_evidences) * 0.65

        claim_toks = _tokens(claim.client_belief_text or claim.text or "")

        counter_candidates: List[Tuple[float, PrismaEvidence]] = []
        for ev in ev_list:
            c_score = _detect_counter_signal_score(claim, claim_toks, ev, support_ev_ids)
            if c_score >= 0.52:
                counter_candidates.append((c_score, ev))

        counter_candidates.sort(key=lambda pair: (pair[0], pair[1].weight or 0), reverse=True)
        chosen_counters = counter_candidates[:4]

        counter_codes: List[str] = []
        counter_weight = 0.0
        for c_sc, c_ev in chosen_counters:
            # Se a mesma evidência estava erroneamente como suporte fraco, remove de support antes de gravar counter
            if c_ev.id in support_ev_ids:
                db.query(PrismaClaimEvidence).filter(
                    PrismaClaimEvidence.claim_id == claim.id,
                    PrismaClaimEvidence.evidence_id == c_ev.id,
                    PrismaClaimEvidence.role == "support",
                ).delete(synchronize_session=False)
                support_ev_ids.discard(c_ev.id)
                claim.n_evidences = max(0, int(claim.n_evidences or 1) - 1)
                support_weight = max(0.0, support_weight - 0.6)

            db.add(
                PrismaClaimEvidence(
                    claim_id=claim.id,
                    evidence_id=c_ev.id,
                    role="counter",
                    weight=c_sc,
                )
            )
            counter_links_total += 1
            counter_weight += c_sc
            if c_ev.code:
                counter_codes.append(c_ev.code)

        old_conf = float(claim.confidence or claim.prior_confidence or 0.5)
        if counter_weight > 0.0:
            ratio = counter_weight / max(0.45, support_weight)
            penalty_logit = min(0.95, 0.52 * ratio)
            new_conf = round(_sigmoid(_logit(old_conf) - penalty_logit), 4)
            claim.confidence = max(0.08, new_conf)

            if ratio >= 0.45 or claim.n_evidences < 3 or claim.n_sources < 2:
                claim.red_team_status = "challenged"
                challenged_cnt += 1
                if claim.status == "accepted" and (ratio >= 0.65 or claim.confidence < 0.68):
                    claim.status = "hypothesis"
                if claim.kind == "client_hypothesis" and counter_weight > support_weight:
                    claim.verdict = "refuted"
                claim.red_team_notes = (
                    f"Contestado por {len(counter_codes)} contra-evidência(s) ({', '.join(counter_codes)}): "
                    f"força contrária {counter_weight:.2f} vs suporte {support_weight:.2f}."
                )
            else:
                claim.red_team_status = "survived"
                survived_cnt += 1
                claim.red_team_notes = (
                    f"Sobreviveu ao Red Team apesar de {len(counter_codes)} nuance(s) ({', '.join(counter_codes)}): "
                    f"suporte dominante ({support_weight:.2f} vs {counter_weight:.2f})."
                )
        else:
            if claim.status == "accepted" and int(claim.n_evidences or 0) >= 3 and int(claim.n_sources or 0) >= 2:
                claim.red_team_status = "survived"
                survived_cnt += 1
                claim.red_team_notes = (
                    f"Sobreviveu ao Red Team sem contra-evidências diretas ({claim.n_evidences} sinais em {claim.n_sources} fontes)."
                )
            else:
                claim.red_team_status = "hypothesis_untested"
                untested_cnt += 1
                claim.red_team_notes = (
                    "Mantido como hipótese explícita por amostra abaixo do limiar de aceite (>=3 sinais e >=2 fontes)."
                )

        meta = dict(claim.metadata_json or {})
        meta["counter_evidence_codes"] = counter_codes
        meta["red_team_support_weight"] = round(support_weight, 3)
        meta["red_team_counter_weight"] = round(counter_weight, 3)
        meta["red_team_notes"] = claim.red_team_notes
        claim.metadata_json = meta

    db.flush()

    critical_tested = survived_cnt + challenged_cnt
    survival_rate = round(survived_cnt / critical_tested, 4) if critical_tested > 0 else 1.0
    return {
        "total_evaluated": len(claim_rows),
        "survived_count": survived_cnt,
        "challenged_count": challenged_cnt,
        "hypothesis_untested_count": untested_cnt,
        "counter_links_created": counter_links_total,
        "survival_rate": survival_rate,
    }


def audit_claims_support(
    db: Session,
    *,
    study_ids: Optional[Sequence[int]] = None,
    claims: Optional[Sequence[PrismaClaim]] = None,
    sample_limit: int = 50,
) -> Dict[str, Any]:
    """
    Auditoria formal de até `sample_limit` (padrão 50) claims:
    Verifica se cada afirmação do dossiê respeita:
    1. Rastreabilidade física em `prisma_claim_evidence` (`role='support'`) com trechos reais não vazios;
    2. Regra de ouro: nenhum claim está marcado `accepted` sem `>= 3` evidências e `>= 2` fontes independentes;
    3. Coerência Red Team: nenhum claim com contra-evidência majoritária permanece `accepted`.
    Meta de aceite do S7: `supported_rate >= 0.92` (>= 92%).
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    if claims is not None:
        pool = list(claims)[:sample_limit]
    else:
        q = db.query(PrismaClaim)
        if study_ids:
            q = q.filter(PrismaClaim.study_id.in_(list(study_ids)))
        pool = q.order_by(PrismaClaim.id.desc()).limit(sample_limit).all()

    if not pool:
        return {
            "audited_count": 0,
            "supported_count": 0,
            "supported_rate": 1.0,
            "passed_92pct_gate": True,
            "violations": [],
        }

    supported_cnt = 0
    violations: List[Dict[str, Any]] = []

    for c in pool:
        sup_rows = (
            db.query(PrismaClaimEvidence, PrismaEvidence)
            .join(PrismaEvidence, PrismaEvidence.id == PrismaClaimEvidence.evidence_id)
            .filter(PrismaClaimEvidence.claim_id == c.id, PrismaClaimEvidence.role == "support")
            .all()
        )
        cnt_rows = (
            db.query(PrismaClaimEvidence)
            .filter(PrismaClaimEvidence.claim_id == c.id, PrismaClaimEvidence.role == "counter")
            .all()
        )

        valid_excerpts = [ev for _lk, ev in sup_rows if ev.excerpt and len(ev.excerpt.strip()) >= 12]
        distinct_platforms = {ev.platform for ev in valid_excerpts if ev.platform}
        sup_w = sum(float(lk.weight or 0.5) for lk, _ev in sup_rows)
        cnt_w = sum(float(lk.weight or 0.5) for lk in cnt_rows)

        reasons: List[str] = []
        if c.status == "accepted":
            if len(valid_excerpts) < 3:
                reasons.append(f"Marcado 'accepted' com apenas {len(valid_excerpts)} evidência(s) verificada(s) (<3).")
            if len(distinct_platforms) < 2:
                reasons.append(f"Marcado 'accepted' com apenas {len(distinct_platforms)} fonte(s) independente(s) (<2).")
            if cnt_w > sup_w and cnt_w > 0:
                reasons.append("Marcado 'accepted' mesmo com peso de contra-evidência superior ao suporte.")
        elif c.status == "hypothesis":
            # Hipóteses explicitamente rotuladas são epistemicamente honestas desde que tenham texto íntegro
            if not (c.text and len(c.text.strip()) >= 8):
                reasons.append("Hipótese com enunciado vazio ou truncado.")

        if reasons:
            violations.append({"claim_id": c.id, "code": c.code, "study_id": c.study_id, "reasons": reasons})
        else:
            supported_cnt += 1

    rate = round(supported_cnt / len(pool), 4)
    return {
        "audited_count": len(pool),
        "supported_count": supported_cnt,
        "supported_rate": rate,
        "passed_92pct_gate": rate >= 0.92,
        "violations": violations,
    }
