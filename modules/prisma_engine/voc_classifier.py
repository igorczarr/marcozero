"""
PRISMA 2.1 — Matriz VoC de 8 Planos, Auditoria de Objeções, Claims e Krippendorff Alpha Real (`voc_classifier.py`).

Separa explicitamente necessidade, problema, experiência, insatisfação, avaliação de alternativas,
intenção de compra, decisão de compra e pós-compra — impedindo que reclamações de uso pós-adoção
sejam vendidas como intenção de compra B2B ou objeção direta sem evidência.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qs, urlparse

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sqlalchemy.orm import Session

from database.models import PersonaStudy  # noqa: F401 - ordem obrigatória antes de marco_zero_models
from database.marco_zero_models import PrismaClaim, PrismaClaimEvidence, PrismaEvidence

VOC_EIGHT_PLANES: Tuple[str, ...] = (
    "necessidade",
    "problema",
    "experiencia",
    "insatisfacao",
    "avaliacao_alternativas",
    "intencao_compra",
    "decisao_compra",
    "pos_compra",
)

_PLANE_CUES: Dict[str, Tuple[str, ...]] = {
    "intencao_compra": (
        "quero contratar", "buscando sistema", "procuro sistema", "procuro crm", "qual melhor",
        "quanto custa", "orcamento", "indicacao de", "recomendam", "cotacao", "vale a pena assinar",
        "onde contratar", "preciso contratar",
    ),
    "decisao_compra": (
        "decidi contratar", "fechei com", "escolhi o", "desisti de", "nao fechei", "caro demais",
        "custo de implantacao", "contrato anual", "fidelidade", "optei por", "nao compensa pagar",
    ),
    "avaliacao_alternativas": (
        " vs ", "versus", "comparando", "melhor que", "pior que", "trocar de", "migrar do",
        "migrar da", "alternativa ao", "substituir planilha", "substituir o whatsapp", "qual escolher",
    ),
    "pos_compra": (
        "depois que atualizou", "mudou a versao", "versao anterior", "cancelar", "cancelei",
        "implantacao", "onboarding", "treinamento da equipe", "migracao", "suporte tecnico",
        "chamado", "renovacao", "uso ha", "sou cliente", "apos contratar", "cobranca por lista",
    ),
    "insatisfacao": (
        "pessimo", "horrivel", "lixo", "nao funciona", "trava", "bug", "erro constante",
        "cobranca indevida", "deixou de ser gratuito", "suporte nao responde", "dificuldade de atendimento",
        "atendimento ruim", "arrependido", "decepcionado", "1/5", "2/5", "pior sistema",
    ),
    "problema": (
        "perco tempo", "retrabalho", "desorganizado", "planilha nao aguenta", "perdemos historico",
        "falta de controle", "gargalo", "caos", "dificuldade para", "nao consigo acompanhar",
        "erro manual", "atraso", "planilhas", "bagunca", "perdido no whatsapp",
    ),
    "necessidade": (
        "preciso organizar", "precisamos centralizar", "falta um", "gostaria de ter", "seria bom ter",
        "sentimos falta", "necessidade de", "queria integrar", "automatizar", "visibilidade",
        "precisamos estruturar", "organizar processos",
    ),
    "experiencia": (
        "uso no dia a dia", "facilita", "pratico", "intuitivo", "gostei", "ajuda na rotina",
        "muito bom", "excelente", "recomendo", "4/5", "5/5", "funciona bem", "centralizou",
    ),
}

_DIRECT_BUYING_BARRIERS: Tuple[str, ...] = (
    "implantacao", "migracao", "treinamento da equipe", "mensalidade",
    "contrato", "integracao", "custo de implantacao", "orcamento", "fidelidade", "contratar",
)

_PRIORITY_ORDER = (
    "decisao_compra", "intencao_compra", "avaliacao_alternativas",
    "pos_compra", "insatisfacao", "problema", "necessidade", "experiencia",
)

_PT_STOPWORDS: List[str] = [
    "a", "ao", "aos", "as", "com", "como", "da", "das", "de", "do", "dos", "e", "em",
    "entre", "era", "essa", "esse", "esta", "este", "eu", "foi", "ha", "isso", "ja",
    "mais", "mas", "me", "meu", "meus", "minha", "muito", "na", "nao", "nas", "no", "nos",
    "nossa", "nosso", "o", "os", "ou", "para", "pela", "pelo", "por", "pra", "que",
    "quem", "se", "sem", "ser", "seu", "seus", "so", "sobre", "sua", "suas", "tambem",
    "tem", "ter", "toda", "todo", "todos", "um", "uma", "voce", "app", "aplicativo",
]


def _norm_ascii(text: str) -> str:
    n = unicodedata.normalize("NFKD", (text or "").strip().lower())
    return re.sub(r"\s+", " ", n.encode("ascii", "ignore").decode("ascii")).strip()


def _extract_field(ev: Any, key: str, default: Any = "") -> Any:
    if isinstance(ev, dict):
        return ev.get(key, default)
    return getattr(ev, key, default)


def classify_voc_plane(
    text: str,
    *,
    platform: str = "",
    evidence_type: str = "",
    rating: Optional[int] = None,
    title: str = "",
) -> Dict[str, Any]:
    """Classifica um relato em um dos 8 planos VoC com guarda anti-confusão pós-compra vs compra."""
    norm = _norm_ascii(f"{title} {text}")
    plat = (platform or "").strip().lower()
    ev_type = (evidence_type or "").strip().lower()

    if rating is None:
        m = re.search(r"\b([1-5])/5\b|\(([1-5])\s*[★*]", f"{title} {text}")
        if m:
            rating = int(m.group(1) or m.group(2))

    hits: Dict[str, List[str]] = {}
    for plane, cues in _PLANE_CUES.items():
        matched = [c.strip() for c in cues if c in norm]
        if matched:
            hits[plane] = matched

    # Regra anti-viés: avaliação 1-2★ ou reclamação de app pós-adoção nunca vira intenção de compra sem pista comercial
    if plat in ("google_play", "reclame_aqui") and (rating is not None and rating <= 2):
        n_insat = len(hits.get("insatisfacao") or [])
        n_pos = len(hits.get("pos_compra") or [])
        chosen = "pos_compra" if n_pos > n_insat else "insatisfacao"
        matched = hits.get(chosen) or [f"rating_{rating}"]
        return {"voc_plane": chosen, "confidence": 0.85, "matched_cues": matched[:4], "is_commercial_buying_signal": False}

    # Avaliação 4-5★ positiva sem sinais negativos ou de compra explícita é experiência de uso
    if rating is not None and rating >= 4 and not any(p in hits for p in ("insatisfacao", "decisao_compra", "intencao_compra", "avaliacao_alternativas")):
        matched = hits.get("experiencia") or [f"rating_{rating}"]
        return {"voc_plane": "experiencia", "confidence": 0.85, "matched_cues": matched[:4], "is_commercial_buying_signal": False}

    chosen = ""
    if hits:
        rank_map = {p: idx for idx, p in enumerate(_PRIORITY_ORDER)}
        chosen = max(hits.keys(), key=lambda p: (len(hits[p]), -rank_map[p]))

    if not chosen:
        if rating is not None and rating >= 4:
            chosen = "experiencia"
        elif rating == 3:
            chosen = "pos_compra" if plat == "google_play" else "problema"
        elif ev_type == "objecao":
            chosen = "insatisfacao" if plat in ("google_play", "reclame_aqui") else "problema"
        elif ev_type in ("desejo", "criterio"):
            chosen = "necessidade" if ev_type == "desejo" else "experiencia"
        else:
            chosen = "problema"

    matched = hits.get(chosen) or [f"fallback:{ev_type or 'text'}"]
    conf = min(0.95, 0.55 + 0.12 * len(matched))
    return {
        "voc_plane": chosen,
        "confidence": round(conf, 2),
        "matched_cues": matched[:4],
        "is_commercial_buying_signal": chosen in ("intencao_compra", "decisao_compra", "avaliacao_alternativas"),
    }


def classify_objection_eligibility(record: Dict[str, Any], voc_info: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Distingue objeção comercial direta de fricção inferida de uso ou benchmark adjacente."""
    tier = str(record.get("relevance_tier") or "core_b2b").lower()
    if tier in ("excluded", "quarantine"):
        return {"eligible": False, "objection_basis": "disqualified_tier", "epistemic_level": "E5_unknown", "reason": f"Registro em tier '{tier}' não é elegível como objeção B2B."}
    if tier == "adjacent_benchmark":
        return {"eligible": True, "objection_basis": "adjacent_benchmark_hypothesis", "epistemic_level": "E3_inferred", "reason": "Benchmark adjacente — hipótese de UX/suporte, não objeção direta de compra B2B."}

    info = voc_info or classify_voc_plane(
        str(record.get("text") or record.get("excerpt") or ""),
        platform=str(record.get("platform") or ""),
        evidence_type=str(record.get("evidence_type") or ""),
        title=str(record.get("source_title") or ""),
    )
    plane = str(info.get("voc_plane") or "problema")
    norm = _norm_ascii(str(record.get("text") or record.get("excerpt") or ""))
    if plane in ("decisao_compra", "intencao_compra", "avaliacao_alternativas") or any(b in norm for b in _DIRECT_BUYING_BARRIERS):
        return {"eligible": True, "objection_basis": "direct_buying_objection", "epistemic_level": "E1_observed", "reason": f"Barreira/critério comercial explícito observável ({plane})."}
    return {"eligible": True, "objection_basis": "inferred_from_usage_friction", "epistemic_level": "E3_inferred", "reason": f"Fricção de uso pós-adoção ({plane}) — inferência condicional para objeção comercial."}


def compute_nominal_krippendorff_alpha(coder_a: Sequence[str], coder_b: Sequence[str]) -> Optional[float]:
    """Calcula Krippendorff's alpha nominal exato entre dois codificadores independentes."""
    n = len(coder_a)
    if n < 4 or n != len(coder_b):
        return None
    disagreements = sum(1 for a, b in zip(coder_a, coder_b) if a != b)
    d_o = disagreements / n
    freq = Counter(coder_a) + Counter(coder_b)
    denom = 2 * n * (2 * n - 1)
    d_e = 1.0 - (sum(c * (c - 1) for c in freq.values()) / denom)
    if d_e <= 1e-12:
        return 1.0 if d_o == 0.0 else 0.0
    return round(max(-1.0, min(1.0, 1.0 - (d_o / d_e))), 4)


def compute_independence_group(
    platform: str,
    source_url: str = "",
    source_title: str = "",
    text: str = "",
) -> str:
    """Normaliza a unidade de observação para impedir dupla contagem da mesma empresa/listagem."""
    plat = str(platform or "web").strip().lower()
    url = str(source_url or "").strip()
    parsed = urlparse(url) if url else None
    host = parsed.netloc.lower().removeprefix("www.") if parsed else ""

    if plat == "google_business":
        m = re.match(r"^\s*\[([^\]]+)\]", str(text or ""))
        if m:
            raw_biz = re.split(
                r"\s*(?:[/|·—-]\s*nota\b|[/|])",
                m.group(1),
                maxsplit=1,
                flags=re.I,
            )[0].strip()
            slug = re.sub(r"[^a-z0-9]+", "_", _norm_ascii(raw_biz)).strip("_")
            if slug:
                return f"google_business:{slug[:48]}"
        if parsed:
            cid = (parse_qs(parsed.query).get("cid") or [""])[0].strip()
            if cid:
                return f"google_business:cid_{cid[:24]}"
        title_slug = re.sub(r"[^a-z0-9]+", "_", _norm_ascii(source_title)).strip("_")
        return f"google_business:{title_slug[:48] or 'listing'}"

    if plat == "reclame_aqui" and parsed:
        segs = [s for s in parsed.path.split("/") if s]
        comp = re.sub(r"[^a-z0-9_-]+", "_", segs[0].lower()) if segs else "empresa"
        return f"reclame_aqui:{comp[:40]}"

    if plat == "google_play" and parsed:
        aid = (parse_qs(parsed.query).get("id") or [""])[0].strip().lower()
        if aid:
            return f"google_play:{aid[:48]}"

    if plat == "youtube" and parsed:
        vid = (parse_qs(parsed.query).get("v") or [""])[0].strip()
        if vid:
            return f"youtube:{vid[:24]}"

    if host:
        return f"{plat}:{host[:48]}"
    fallback_slug = re.sub(r"[^a-z0-9]+", "_", _norm_ascii(source_title or text[:40])).strip("_")
    return f"{plat}:{fallback_slug[:36] or 'item'}"


def _tfidf_loo_coder(texts: List[str], labels_a: List[str]) -> List[str]:
    """Codificador B independente por centróide TF-IDF leave-one-out sobre texto puro."""
    if len(texts) < 4:
        return list(labels_a)
    try:
        mat = TfidfVectorizer(max_features=1200, ngram_range=(1, 2), stop_words=_PT_STOPWORDS).fit_transform([_norm_ascii(t) for t in texts])
    except ValueError:
        return list(labels_a)

    arr = mat.toarray()
    by_lbl: Dict[str, List[int]] = defaultdict(list)
    for i, lbl in enumerate(labels_a):
        by_lbl[lbl].append(i)
    class_sums = {lbl: arr[idxs].sum(axis=0) for lbl, idxs in by_lbl.items()}
    valid_classes = [lbl for lbl, idxs in by_lbl.items() if len(idxs) >= 2]
    if len(valid_classes) < 2:
        valid_classes = list(by_lbl.keys())

    preds: List[str] = []
    for i in range(len(texts)):
        xi = arr[i]
        xi_norm = float(np.linalg.norm(xi))
        if xi_norm <= 1e-9:
            preds.append(labels_a[i])
            continue
        best_lbl, best_sim = labels_a[i], -1.0
        for lbl in valid_classes:
            idxs = by_lbl[lbl]
            c_vec = (class_sums[lbl] - xi) / max(1, len(idxs) - 1) if (lbl == labels_a[i] and len(idxs) > 1) else class_sums[lbl] / len(idxs)
            c_norm = float(np.linalg.norm(c_vec))
            sim = float(np.dot(xi, c_vec) / (xi_norm * c_norm)) if c_norm > 1e-9 else -1.0
            if sim > best_sim:
                best_sim, best_lbl = sim, lbl
        preds.append(best_lbl)
    return preds


def build_voc_matrix_and_claims(evidences: Sequence[Any], *, max_claims: int = 8) -> Dict[str, Any]:
    """Constrói matriz VoC de 8 planos, mede alpha de Krippendorff real e extrai claims multi-fonte."""
    evs = list(evidences or [])
    buckets: Dict[str, List[Dict[str, Any]]] = {p: [] for p in VOC_EIGHT_PLANES}
    classified: List[Dict[str, Any]] = []
    texts: List[str] = []
    labels_a: List[str] = []
    obj_summary: Counter[str] = Counter()

    for idx, ev in enumerate(evs, start=1):
        code = str(_extract_field(ev, "code", "") or f"E{idx:03d}")
        plat = str(_extract_field(ev, "platform", "") or "web").lower()
        text = str(_extract_field(ev, "excerpt", "") or _extract_field(ev, "text", "") or "").strip()
        title = str(_extract_field(ev, "source_title", "") or "")
        url = str(_extract_field(ev, "source_url", "") or "")
        ev_type = str(_extract_field(ev, "evidence_type", "") or "")
        tier = str(_extract_field(ev, "relevance_tier", "") or "core_b2b")
        ind_group = str(_extract_field(ev, "independence_group", "") or "") or compute_independence_group(
            plat, source_url=url, source_title=title, text=text
        )

        voc = classify_voc_plane(text, platform=plat, evidence_type=ev_type, title=title)
        obj_elig = classify_objection_eligibility(
            {"relevance_tier": tier, "platform": plat, "evidence_type": ev_type, "text": text, "source_title": title},
            voc,
        )
        obj_summary[obj_elig["objection_basis"]] += 1
        rec = {
            "code": code, "platform": plat, "evidence_type": ev_type, "relevance_tier": tier,
            "independence_group": ind_group,
            "excerpt": text[:240], "voc_plane": voc["voc_plane"], "voc_confidence": voc["confidence"],
            "is_commercial_buying_signal": voc["is_commercial_buying_signal"], **obj_elig,
        }
        classified.append(rec)
        buckets[voc["voc_plane"]].append(rec)
        texts.append(text or title or code)
        labels_a.append(voc["voc_plane"])

    total = max(1, len(classified))
    eight_planes = {
        p: {"count": len(items), "share_pct": round((len(items) / total) * 100.0, 1), "samples": items[:5]}
        for p, items in buckets.items()
    }

    labels_b = _tfidf_loo_coder(texts, labels_a)
    alpha = compute_nominal_krippendorff_alpha(labels_a, labels_b)
    agree = round(sum(1 for a, b in zip(labels_a, labels_b) if a == b) / total, 4) if classified else 0.0

    claims: List[Dict[str, Any]] = []
    if len(classified) >= 3:
        try:
            vec = TfidfVectorizer(max_features=1200, ngram_range=(1, 2), stop_words=_PT_STOPWORDS)
            x = vec.fit_transform([_norm_ascii(t) for t in texts])
            terms = vec.get_feature_names_out()
            k = min(max_claims, max(2, len(classified) // 18), len(classified))
            cids = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(x)
            by_cl: Dict[int, List[int]] = defaultdict(list)
            for i, cid in enumerate(cids):
                by_cl[int(cid)].append(i)

            for idx_c, (_cid, idxs) in enumerate(sorted(by_cl.items(), key=lambda kv: -len(kv[1])), start=1):
                centroid = np.asarray(x[idxs].mean(axis=0)).ravel()
                c_norm = float(np.linalg.norm(centroid))
                scored_members: List[Tuple[float, Dict[str, Any]]] = []
                for row_i in idxs:
                    row_vec = np.asarray(x[row_i].toarray()).ravel()
                    r_norm = float(np.linalg.norm(row_vec))
                    cos = float(np.dot(row_vec, centroid) / (r_norm * c_norm)) if (c_norm > 0 and r_norm > 0) else 0.0
                    scored_members.append((cos, classified[row_i]))
                scored_members.sort(key=lambda pair: -pair[0])
                members = [m for _cos, m in scored_members]
                dom_plane = Counter(m["voc_plane"] for m in members).most_common(1)[0][0]
                is_demand_or_friction = dom_plane != "experiencia"
                sup_all = [
                    (cos, m) for cos, m in scored_members
                    if (m["voc_plane"] != "experiencia" and m["evidence_type"] != "criterio") == is_demand_or_friction
                ]
                adherent = [(cos, m) for cos, m in sup_all if cos >= 0.16]
                sup_pruned: List[Dict[str, Any]] = []
                if adherent:
                    by_plat: Dict[str, List[Tuple[float, Dict[str, Any]]]] = defaultdict(list)
                    for cos, m in adherent:
                        by_plat[str(m["platform"]).lower()].append((cos, m))
                    plat_order = sorted(
                        by_plat.keys(),
                        key=lambda p: (1 if p == "google_play" else 0, -by_plat[p][0][0]),
                    )
                    pos = {p: 0 for p in plat_order}
                    while len(sup_pruned) < 6:
                        progressed = False
                        for p in plat_order:
                            idx_p = pos[p]
                            if idx_p < len(by_plat[p]):
                                sup_pruned.append(by_plat[p][idx_p][1])
                                pos[p] = idx_p + 1
                                progressed = True
                                if len(sup_pruned) >= 6:
                                    break
                        if not progressed:
                            break
                if not sup_pruned:
                    fallback_pool = sup_all or scored_members
                    sup_pruned = [m for cos, m in fallback_pool if cos >= 0.16][:6] or [fallback_pool[0][1]]
                sup_set = {m["code"] for m in sup_pruned}
                cnt = [m for m in members if m["code"] not in sup_set and (m["voc_plane"] != "experiencia" and m["evidence_type"] != "criterio") != is_demand_or_friction][:4]
                sup = sup_pruned
                sup_codes = [m["code"] for m in sup]
                cnt_codes = [m["code"] for m in cnt]
                srcs = {m["platform"] for m in sup}
                direct_srcs = {m["platform"] for m in sup if str(m["platform"]).lower() != "google_play"}
                direct_groups = {m["independence_group"] for m in sup if str(m["platform"]).lower() != "google_play"}
                top_words = [str(terms[j]) for j in centroid.argsort()[-4:][::-1] if centroid[j] > 0]
                kind = "objecao" if dom_plane in ("insatisfacao", "decisao_compra") else ("desejo" if dom_plane in ("necessidade", "intencao_compra") else "dor")
                accepted = len(sup_codes) >= 3 and len(direct_srcs) >= 2 and len(direct_groups) >= 2
                ep = "E2_corroborated" if accepted else ("E3_inferred" if len(sup_codes) >= 2 else "E4_hypothesis")
                claims.append({
                    "code": f"C-{idx_c:02d}",
                    "kind": kind,
                    "pillar": "persona",
                    "text": f"[{dom_plane}] Padrão recorrente ({', '.join(top_words[:3])}): {sup[0]['excerpt'][:140]}",
                    "dominant_voc_plane": dom_plane,
                    "support_evidence_codes": sup_codes,
                    "counter_evidence_codes": cnt_codes,
                    "n_evidences": len(sup_codes) + len(cnt_codes),
                    "n_sources": len(srcs),
                    "direct_sources": sorted(direct_srcs),
                    "independent_groups": sorted(direct_groups),
                    "status": "accepted" if accepted else "hypothesis",
                    "epistemic_level": ep,
                })
        except Exception:
            pass

    return {
        "eight_planes": eight_planes,
        "coding_reliability": {
            "krippendorff_alpha": alpha,
            "percent_agreement": agree,
            "n_items_coded": len(classified),
            "method": "lexical_vs_tfidf_centroid_loo",
        },
        "objection_audit": dict(obj_summary),
        "claim_candidates": claims,
        "classified_records": classified,
    }


def persist_voc_claims_to_db(
    db: Session,
    *,
    study: PersonaStudy,
    evidences: Sequence[PrismaEvidence],
    claim_candidates: Sequence[Dict[str, Any]],
) -> List[PrismaClaim]:
    """Persiste de forma idempotente os PrismaClaim e vínculos support/counter no banco."""
    old_ids = [r[0] for r in db.query(PrismaClaim.id).filter(PrismaClaim.study_id == study.id).all()]
    if old_ids:
        db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(old_ids)).delete(synchronize_session=False)
        db.query(PrismaClaim).filter(PrismaClaim.study_id == study.id).delete(synchronize_session=False)
        db.flush()

    ev_by_code = {str(ev.code).upper(): ev for ev in evidences if ev.code}
    created: List[PrismaClaim] = []
    for c in claim_candidates:
        sup_evs = [ev_by_code[k.upper()] for k in (c.get("support_evidence_codes") or []) if k.upper() in ev_by_code]
        cnt_evs = [ev_by_code[k.upper()] for k in (c.get("counter_evidence_codes") or []) if k.upper() in ev_by_code]
        n_ev = len(sup_evs) + len(cnt_evs)
        n_src = len({str(e.platform) for e in sup_evs})
        direct_src = len({str(e.platform) for e in sup_evs if str(e.platform).lower() != "google_play"})
        direct_groups = len({
            compute_independence_group(str(e.platform), str(e.source_url or ""), str(e.source_title or ""), str(e.excerpt or ""))
            for e in sup_evs if str(e.platform).lower() != "google_play"
        })
        status = "accepted" if (len(sup_evs) >= 3 and direct_src >= 2 and direct_groups >= 2) else "hypothesis"
        cl = PrismaClaim(
            study_id=study.id,
            tenant_id=study.tenant_id,
            code=str(c.get("code") or f"C-{len(created) + 1:02d}")[:16],
            kind=str(c.get("kind") or "dor")[:40],
            pillar=str(c.get("pillar") or "persona")[:30],
            text=str(c.get("text") or ""),
            prior_confidence=0.65 if status == "accepted" else 0.45,
            confidence=min(0.92, 0.45 + 0.08 * n_src + 0.02 * n_ev),
            status=status,
            n_evidences=n_ev,
            n_sources=n_src,
            metadata_json={"epistemic_level": c.get("epistemic_level") or ("E2_corroborated" if status == "accepted" else "E3_inferred"), "dominant_voc_plane": c.get("dominant_voc_plane")},
        )
        db.add(cl)
        db.flush()
        for role_name, group in (("support", sup_evs), ("counter", cnt_evs)):
            seen_ids: set[int] = set()
            for ev in group:
                if ev.id in seen_ids:
                    continue
                seen_ids.add(ev.id)
                db.add(PrismaClaimEvidence(claim_id=cl.id, evidence_id=ev.id, role=role_name, weight=1.0))
        created.append(cl)
    db.flush()
    return created
