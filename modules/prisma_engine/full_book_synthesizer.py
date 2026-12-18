"""
PRISMA 2.2 — Síntese Completa em 4 Passos (S01..S15), Regras de Independência por Entidade,
Teto Epistêmico de Decisões e Fichas Competitivas Estruturadas (`full_book_synthesizer.py`).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import time
from typing import Any, Dict, List, Optional

import httpx
from openai import OpenAI

from modules.exports.prisma_complete_book_renderer import render_complete_audit_book_md_and_pdf  # noqa: F401
from modules.prisma_engine.governance_facts import build_governance_facts, enforce_governance_in_markdown, governance_prompt_block
from modules.prisma_engine.voc_classifier import compute_independence_group

_EPI_RANK = {"E1_OBSERVED": 1, "E2_CORROBORATED": 2, "E3_INFERRED": 3, "E4_HYPOTHESIS": 4, "E5_UNKNOWN": 5}
_RANK_TO_EPI = {v: k for k, v in _EPI_RANK.items()}


def _scrub_forbidden(obj: Any) -> Any:
    if isinstance(obj, str):
        s = re.sub(r"dossi[eê]", "estudo", obj, flags=re.IGNORECASE)
        s = re.sub(r"barreira de sa[ií]da emocional", "vínculo de confiança operacional", s, flags=re.IGNORECASE)
        s = re.sub(r"\bPorto Seguro\b", "Arquitetura Operacional Assistida", s, flags=re.IGNORECASE)
        s = re.sub(r"amadorismo das planilhas", "limites de controles manuais em crescimento", s, flags=re.IGNORECASE)
        s = re.sub(r"30 dias zero risco", "Garantia de Escopo e Marcos de Entrega", s, flags=re.IGNORECASE)
        s = re.sub(r"20%\s+dos\s+(?:dados|controles).{0,40}80%[^\n.]*", "controles prioritários de maior impacto operacional", s, flags=re.IGNORECASE)
        return re.sub(r"migra[cç][aã]o gratuita em 48\s*horas?", "migração padrão condicionada à base validada", s, flags=re.IGNORECASE)
    if isinstance(obj, list):
        return [_scrub_forbidden(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _scrub_forbidden(v) for k, v in obj.items()}
    return obj


def _parse_llm_json(raw: str) -> Dict[str, Any]:
    """Parseia resposta JSON de LLM, tolerando texto extra ou múltiplos blocos JSON concatenados."""
    clean = (raw or "").strip()
    if clean.startswith("```"):
        clean = re.sub(r"^```(?:json)?\s*|\s*```$", "", clean, flags=re.IGNORECASE | re.DOTALL).strip()
    clean = re.sub(r"\\u(?![0-9a-fA-F]{4})", r"\\\\u", clean)
    clean = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", clean)
    try:
        parsed = json.loads(clean, strict=False)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError as first_exc:
        dec = json.JSONDecoder(strict=False)
        objs: List[Dict[str, Any]] = []
        pos = 0
        while True:
            idx = clean.find("{", pos)
            if idx < 0:
                break
            try:
                obj, end = dec.raw_decode(clean, idx)
                if isinstance(obj, dict):
                    objs.append(obj)
                pos = end
            except json.JSONDecodeError:
                pos = idx + 1
        if len(objs) == 1:
            return objs[0]
        if len(objs) > 1:
            if any("sections" in o for o in objs):
                merged = [s for o in objs for s in (o.get("sections") or []) if isinstance(s, dict)]
                return {"sections": merged}
            if any("section_id" in o for o in objs):
                return {"sections": [o for o in objs if o.get("section_id")]}
            return objs[0]
        raise first_exc
    return {}


def _llm_json_call(client: Optional[OpenAI], model: str, system_prompt: str, user_prompt: str, max_tokens: int = 8192) -> Dict[str, Any]:
    provider = os.getenv("PRISMA_SYNTHESIS_PROVIDER", "auto").strip().lower()
    if client is not None and provider != "gemini":
        msgs = [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
        for attempt in range(2):
            try:
                resp = client.chat.completions.create(model=model, response_format={"type": "json_object"}, temperature=0.15, max_tokens=max_tokens, messages=msgs)
                return json.loads(resp.choices[0].message.content or "{}")
            except Exception as exc:
                if "credit_balance_exhausted" in str(exc) or "insufficient_quota" in str(exc) or attempt == 1:
                    break
                msgs.append({"role": "user", "content": f"JSON inválido ({exc}). Retorne APENAS JSON estrito completo."})

    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    g_model = os.getenv("PRISMA_GEMINI_SYNTH_MODEL", "gemini-3-flash-preview")
    model_pool = [g_model] + [m for m in ("gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-flash-latest") if m != g_model]
    prompt_cur = user_prompt
    backoffs = (4, 8, 15, 25, 25)
    for attempt in range(5):
        m_name = model_pool[attempt % len(model_pool)]
        cfg: Dict[str, Any] = {"responseMimeType": "application/json", "temperature": 0.15, "maxOutputTokens": max(24576, max_tokens)}
        if "gemini-3" in m_name and "lite" not in m_name:
            cfg["thinkingConfig"] = {"thinkingBudget": 1024}
        try:
            resp = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m_name}:generateContent",
                headers={"x-goog-api-key": gemini_key, "Content-Type": "application/json"},
                json={"systemInstruction": {"parts": [{"text": system_prompt}]}, "contents": [{"parts": [{"text": prompt_cur}]}], "generationConfig": cfg},
                timeout=210.0,
            )
        except httpx.TimeoutException as exc:
            print(f"[WARN] Gemini {m_name} timeout (attempt {attempt + 1}/5): {exc}; rotating/retrying...")
            if attempt == 4:
                raise
            time.sleep(backoffs[attempt])
            continue
        if resp.status_code in (429, 503, 504):
            print(f"[WARN] Gemini {m_name} HTTP {resp.status_code} (attempt {attempt + 1}/5); rotating/retrying...")
            if attempt == 4:
                resp.raise_for_status()
            time.sleep(backoffs[attempt])
            continue
        if resp.status_code == 404 and attempt < 4:
            print(f"[WARN] Gemini {m_name} HTTP 404 (attempt {attempt + 1}/5); rotating model...")
            continue
        resp.raise_for_status()
        cand = resp.json()["candidates"][0]
        parts = cand.get("content", {}).get("parts") or []
        raw = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
        try:
            return _parse_llm_json(raw)
        except json.JSONDecodeError as exc:
            print(f"[WARN] Gemini full_book JSON attempt {attempt + 1}/5 failed ({cand.get('finishReason')}): {exc}")
            if attempt == 4:
                raise
            prompt_cur = f"{user_prompt}\n\nATENÇÃO: JSON anterior inválido ({exc}). Escape quebras de linha como \\n e evite aspas duplas dentro de strings. Retorne apenas JSON válido."
    return {}


def _compact_bundle_for_prompt(bundle: Dict[str, Any], limit_ev: int = 125) -> Dict[str, Any]:
    evs = [e for e in (bundle.get("evidence_records") or []) if e.get("relevance_to_study") == "DIRECT"]
    adj = [e for e in (bundle.get("evidence_records") or []) if e.get("relevance_to_study") != "DIRECT"]
    keep_evs = (evs + adj)[:limit_ev]
    compact = dict(bundle)
    compact["evidence_records"] = [
        {
            "evidence_id": e["evidence_id"],
            "source_name": e["source_name"],
            "independence_group": e.get("independence_group") or compute_independence_group(e.get("source_name", ""), e.get("source_url") or "", "", e.get("text_excerpt") or ""),
            "relevance_to_study": e["relevance_to_study"],
            "text_excerpt": e["text_excerpt"][:280],
            "codes": e.get("codes"),
        }
        for e in keep_evs
    ]
    return compact


def normalize_sections_and_findings(
    out: Dict[str, Any],
    bundle: Dict[str, Any],
    quality_gate: Optional[Dict[str, Any]] = None,
    corpus_manifest: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Garante independência por entidade, consistência com Quality Gate, teto de decisões e higiene PRISMA 2.3."""
    out = _scrub_forbidden(out)
    ev_map = {e["evidence_id"]: e for e in (bundle.get("evidence_records") or [])}
    valid_eids = set(ev_map.keys())
    ce_ids = [c["evidence_id"] for c in (bundle.get("counterevidence") or []) if c.get("evidence_id") in valid_eids]
    findings = out.get("findings") or []
    finding_epi: Dict[str, int] = {}

    for f in findings:
        f["evidence_ids"] = [e for e in (f.get("evidence_ids") or []) if e in valid_eids]
        f["counterevidence_ids"] = [e for e in (f.get("counterevidence_ids") or []) if e in valid_eids]
        direct_eligible = [ev_map[e] for e in f["evidence_ids"] if ev_map[e].get("relevance_to_study") == "DIRECT" and ev_map[e].get("source_rights_status") == "approved"]
        direct_srcs = {e["source_name"] for e in direct_eligible}
        direct_groups = {
            str(e.get("independence_group") or compute_independence_group(e.get("source_name", ""), e.get("source_url") or "", "", e.get("text_excerpt") or ""))
            for e in direct_eligible
        }
        if f.get("epistemic_class") == "E1_OBSERVED" and "e5_unknown" in str(f.get("statement") or "").lower():
            f["epistemic_class"] = "E5_UNKNOWN"
        if f.get("epistemic_class") == "E2_CORROBORATED" and (len(direct_srcs) < 2 or len(direct_groups) < 2):
            f["epistemic_class"] = "E3_INFERRED"
        f["source_mix"] = sorted({ev_map[e]["source_name"] for e in f["evidence_ids"]})
        if f.get("finding_id"):
            finding_epi[f["finding_id"]] = _EPI_RANK.get(str(f.get("epistemic_class")), 4)

    if findings and ce_ids:
        used_ce = {e for f in findings for e in f.get("counterevidence_ids", [])}
        for missing_ce in [c for c in ce_ids if c not in used_ce]:
            findings[0]["counterevidence_ids"].append(missing_ce)

    audit = out.setdefault("audit", {})
    for k in ("unsupported_claims", "missing_citations", "contradictions_unresolved", "excluded_evidence_ids", "quarantined_evidence_ids", "human_review_required"):
        audit.setdefault(k, [])
    existing_contra = " ".join(str(x) for x in audit["contradictions_unresolved"])
    for missing_ce in [c for c in ce_ids if c not in existing_contra]:
        audit["contradictions_unresolved"].append(f"{missing_ce}: contra-evidência não resolvida registrada para adjudicação.")

    valid_fids = set(finding_epi.keys())
    valid_exp_ids = [str(e.get("experiment_id")) for e in (bundle.get("experiments") or []) if isinstance(e, dict) and e.get("experiment_id")]
    fallback_exp_id = "PILOT-01" if "PILOT-01" in valid_exp_ids else (valid_exp_ids[0] if valid_exp_ids else "PILOT-01")
    for dec in out.get("decisions") or []:
        links = [fid for fid in (dec.get("linked_findings") or []) if fid in valid_fids] or ([findings[0]["finding_id"]] if findings else [])
        dec["linked_findings"] = links
        if links:
            best_linked_rank = min(finding_epi[fid] for fid in links)
            cur_rank = _EPI_RANK.get(str(dec.get("evidence_status")), 4)
            if cur_rank < best_linked_rank:
                dec["evidence_status"] = _RANK_TO_EPI[max(2, best_linked_rank)]
        if dec.get("evidence_status") in ("E3_INFERRED", "E4_HYPOTHESIS", "E5_UNKNOWN") and not dec.get("experiment_id"):
            dec["experiment_id"] = fallback_exp_id

    dims = {str(d.get("dimension") or ""): d for d in list((quality_gate or {}).get("dimensions") or []) if isinstance(d, dict)}
    cons_failed = bool(dims.get("consistencia")) and not bool(dims["consistencia"].get("passed"))
    gov_facts = build_governance_facts(quality_gate, bundle, corpus_manifest=corpus_manifest)
    if isinstance(out.get("executive_summary"), str):
        out["executive_summary"], _ = enforce_governance_in_markdown(out["executive_summary"], gov_facts)
    for dec in out.get("decisions") or []:
        if isinstance(dec, dict) and isinstance(dec.get("statement"), str):
            dec["statement"], _ = enforce_governance_in_markdown(dec["statement"], gov_facts)
    _valid_sec_keys = ("section_id", "title", "status", "content_markdown", "finding_ids", "citation_ids")
    cleaned_secs = []
    for sec in out.get("sections") or []:
        if not isinstance(sec, dict):
            continue
        sec["finding_ids"] = [fid for fid in (sec.get("finding_ids") or []) if fid in valid_fids]
        inline_ids = set(re.findall(r"\bE-[A-Z0-9_-]+\b", sec.get("content_markdown") or ""))
        if inline_ids - valid_eids:
            for bad in (inline_ids - valid_eids):
                sec["content_markdown"] = sec["content_markdown"].replace(bad, "E-REF")
        sec["citation_ids"] = [c for c in dict.fromkeys(list(sec.get("citation_ids") or []) + sorted(inline_ids & valid_eids)) if c in valid_eids]
        if cons_failed and str(sec.get("section_id") or "") in ("S04", "S05", "S12"):
            sec["status"] = "PARTIAL"
        sec["content_markdown"], _ = enforce_governance_in_markdown(str(sec.get("content_markdown") or ""), gov_facts)
        cleaned_secs.append({k: sec[k] for k in _valid_sec_keys if k in sec})
    out["sections"] = cleaned_secs
    return out


def synthesize_complete_book_output(
    bundle: Dict[str, Any],
    domain2_dict: Dict[str, Any],
    extra_context: Dict[str, Any],
    system_prompt: str,
    output_schema: Dict[str, Any],
    *,
    quality_gate: Optional[Dict[str, Any]] = None,
    model: str = "gpt-4o",
    checkpoint_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Executa síntese em 4 passes (Core + S01..S05 + S06..S10 + S11..S15) atendendo auditoria PRISMA 2.3."""
    ckpt_root = Path(checkpoint_dir) if checkpoint_dir else None
    if ckpt_root is not None:
        ckpt_root.mkdir(parents=True, exist_ok=True)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    client = OpenAI(api_key=api_key, timeout=150.0, max_retries=1) if (api_key and os.getenv("PRISMA_SYNTHESIS_PROVIDER", "auto").lower() != "gemini") else None
    compact = _compact_bundle_for_prompt(bundle, limit_ev=125)
    d2_compact = {k: v for k, v in domain2_dict.items() if k != "audit_report"}
    target_study_id = str((bundle.get("study_metadata") or {}).get("study_id") or "296")

    rules_block = (
        "REGRAS INVIOLÁVEIS PRISMA 2.3:\n"
        "- NUNCA use aspas duplas (\"...\" ou “...”) em textos; use **negrito** ou crases (`termo`).\n"
        "- NUNCA invente números com %, R$, n=, mil ou CAGR fora do STUDY_BUNDLE.\n"
        "- NUNCA use palavras causais/absolutas ('garante', 'comprovado cientificamente', 'causa aumento', '100% de sucesso', 'líder de mercado').\n"
        "- NUNCA afirme 'saturação de mercado', 'vácuo de confiança' ou 'personas validadas' sem Classe A: use `E4_HYPOTHESIS` e 'arquétipos exploratórios'.\n"
        "- PROIBIDO: 'Porto Seguro', 'amadorismo das planilhas', '30 dias zero risco', 'migração gratuita em 48h', '5 fluxos em 10 horas', '20% dos dados geram 80%', 'barreira de saída emocional', 'suporte humano sempre vence a IA', ou 'doss...'.\n"
        "- Use Opção C **Arquitetura Operacional Assistida — Organize sua operação. Estruture seus processos. Cresça com clareza**, *Método de Implantação Progressiva*, e *Garantia de Escopo e Marcos de Entrega*.\n"
        "- `E2_CORROBORATED` exige >= 2 evidências `DIRECT` (não-`google_play` e não-`amazon`) com `source_name` E `independence_group` distintos.\n"
        "- Em cada finding, cite 2 a 4 evidências cirúrgicas onde `text_excerpt` sustente literalmente o `statement` (sem misturar finanças pessoais nem E1_OBSERVED + E5_UNKNOWN).\n"
    ) + governance_prompt_block(build_governance_facts(quality_gate, bundle))
    prompt_a = (
        f"OUTPUT_JSON_SCHEMA:\n{json.dumps(output_schema, ensure_ascii=False)}\n\n{rules_block}\n"
        f"PASSO A (Core): gere `study_id='{target_study_id}'`, `study_version='2.1'`, `quality_gate='G1_EXPLORATORY'`, "
        "`methodology_summary`, `findings` (6 a 10 achados precisos cobrindo cancelamento/suporte, concorrência pública, não-consumo em planilhas, consultoria/processos e limites mobile), "
        "`decisions` (4 a 6 decisões com `evidence_status` coerente com os findings ligados), `unknowns_and_limitations`, `audit` completo e `sections` placeholder `[{\"section_id\":\"S01\",\"title\":\"Brief\",\"status\":\"READY\",\"content_markdown\":\"Placeholder de passo A.\",\"finding_ids\":[],\"citation_ids\":[]}]`.\n"
        f"CONTEXTO EXTRA:\n{json.dumps(extra_context, ensure_ascii=False)[:9500]}\n"
        f"DOMÍNIO II:\n{json.dumps(d2_compact, ensure_ascii=False)[:8500]}\n"
        f"STUDY_BUNDLE:\n{json.dumps(compact, ensure_ascii=False)}"
    )
    ckpt_a = ckpt_root / "pass_a_core.json" if ckpt_root else None
    if ckpt_a and ckpt_a.exists():
        print("[PASS] Reusing checkpoint pass_a_core.json")
        core = json.loads(ckpt_a.read_text(encoding="utf-8"))
    else:
        print("[PASS] Generating Core...")
        core = _llm_json_call(client, model, system_prompt, prompt_a, max_tokens=8192)
        if ckpt_a:
            ckpt_a.write_text(json.dumps(core, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(5)

    def _gen_sections(sec_range: str, spec_txt: str, ckpt_name: str) -> List[Dict[str, Any]]:
        ckpt_p = ckpt_root / ckpt_name if ckpt_root else None
        if ckpt_p and ckpt_p.exists():
            print(f"[PASS] Reusing checkpoint {ckpt_name}")
            return list(json.loads(ckpt_p.read_text(encoding="utf-8")))
        print(f"[PASS] Generating {sec_range}...")
        prompt_s = (
            f"{rules_block}\nGere JSON {{\"sections\": [...]}} para as seções {sec_range} conforme `sections[*]`.\n"
            "Cada seção deve ter `status='READY'`, `finding_ids` válidos de CORE_FINDINGS, `citation_ids` com TODOS os `E-xxx` citados em `content_markdown`, e **profundidade executiva prática** (350–650 palavras com tabelas Markdown, zero jargão vazio).\n"
            f"ESPECIFICAÇÃO OBRIGATÓRIA:\n{spec_txt}\n\n"
            f"CORE:\n{json.dumps({'findings': core.get('findings'), 'decisions': core.get('decisions')}, ensure_ascii=False)}\n"
            f"DOMÍNIO II:\n{json.dumps(d2_compact, ensure_ascii=False)[:6500]}\n"
            f"EXTRA (Concorrentes 10D, D07, D09, D10-D15):\n{json.dumps(extra_context, ensure_ascii=False)[:9500]}\n"
            f"EVIDÊNCIAS:\n{json.dumps(compact['evidence_records'], ensure_ascii=False)[:14000]}"
        )
        secs = list(_llm_json_call(client, model, system_prompt, prompt_s, max_tokens=10240).get("sections") or [])
        if ckpt_p:
            ckpt_p.write_text(json.dumps(secs, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(2)
        return secs

    section_blocks = (
        ("S01..S03", "pass_b1_s01_s03.json",
         "S01 Executive Intelligence Brief: decisões G1, consequência de negócio e alerta explícito de que o livro orienta hipóteses/pilotos (não validação comercial final sem Classe A).\n"
         "S02 Methodology and Quality Gate: 8 dimensões, Krippendorff, agrupamento por `independence_group` (explicando bloqueio não-compensatório quando consistência reprova).\n"
         "S03 Market and Category Intelligence: PESTEL, Porter e tabela comparando grupos investigados vs lacunas, mantendo saturação/vácuo de confiança como E4_HYPOTHESIS."),
        ("S04..S05", "pass_b2_s04_s05.json",
         "S04 Human and Customer Intelligence (status PARTIAL se alpha<0.667): ICP em 5 blocos + tabela das 10 perguntas comerciais (E5_UNKNOWN) + Unidade de Decisão B2B em 5 papéis (Comprador Econômico, Usuário Principal, Influenciador, Responsável Operacional, Aprovador) + 3 Arquétipos Exploratórios (`E4_HYPOTHESIS`, NUNCA 'personas validadas') detalhados nos 8 blocos (Contexto, Responsabilidade, Problema, Consequência, Gatilho, Alternativas, Critério, Economia).\n"
         "S05 Brand Identity and Brand Equity (status PARTIAL se alpha<0.667): 11 construtos D07, CBBE E5_UNKNOWN, 8 ativos de execução acumulada e narrativa 'Automatize o que é repetitivo. Tenha especialistas quando sua operação precisar'."),
        ("S06..S08", "pass_c1_s06_s08.json",
         "S06 Competitive Intelligence: fichas nas 10 dimensões por categoria comparável usando `competitor_dossiers` (domínios oficiais, marcando E5_unknown onde não houver dado) + análise específica de Não-Consumo (planilhas, WhatsApp, cadernos).\n"
         "S08 Opportunity and Positioning Alternatives: ERRC e comparativo Opção A vs Opção B vs Opção C recomendada (Arquitetura Operacional Assistida — Organize sua operação. Estruture seus processos. Cresça com clareza)."),
        ("S07", "pass_c1_s07.json",
         "S07 Product, Offer and Mechanism Evidence Ledger: oferta em 3 pacotes modulares por complexidade (Essencial 1 processo / Integrado 2-3 / Estruturação), jornada Diagnóstico -> 1 Processo Crítico -> Expansão -> Gestão, Método de Implantação Progressiva (sem 80/20 quantitativo), separação Migração Padrão vs Higienização vs Complexa (sem 48h), Garantia de Escopo e Marcos de Entrega (sem 30 dias zero risco), tabela com os 8 componentes de custo (diagnóstico, configuração, migração, capacitação, acompanhamento, infraestrutura, gestão, manutenção) + alerta explícito de que R$ 800 é hipótese não validada sujeita a 3-5 pilotos + liberdade diagnóstica para recomendar NÃO contratar software quando processo estiver desorganizado."),
        ("S09..S10", "pass_c2_s09_s10.json",
         "S09 Narrative and Community Architecture: tese unificada 'Sua empresa cresceu. Seus controles conseguem acompanhar?', 10 blocos narrativos e linha argumentativa em 7 etapas sem atacar planilhas nem generalizar contra IA.\n"
         "S10 Go-to-Market Strategy: funil e playbooks separados para PMEs estruturando operação vs triagem/diagnóstico de margem e hora-técnica."),
        ("S11..S13", "pass_d1_s11_s13.json",
         "S11 Integrated Marketing Execution Blueprint: separar aquisição de PMEs estabelecidas vs educação para novos empreendedores; PROIBIDO citar avaliação de concorrente/Google Business como prova social ou depoimento da VRTICE; 3 campanhas nos 12 campos + Arquitetura Editorial em 8 territórios + Calendário Editorial Operacional de 4 semanas com 8 peças completas (semana, território, formato, tema, evidência, objetivo, CTA, indicador) rotulado E4_HYPOTHESIS + mixes 60/40 e 50/50 como `experimental_initial_parameter`.\n"
         "S12 Measurement, Experimentation and Foresight (status PARTIAL se alpha<0.667): 3-5 pilotos comerciais pagos medindo horas reais e margem antes de escalar R$ 800 + Experimento Controlado vs Pilot Test + Radar 12/24/36m.\n"
         "S13 Evidence and Methodology Annex: inventário do corpus (base B2B elegível vs Amazon `adjacent_benchmark` vs exclusões IBGE geodesia/pessoal), `independence_group` e trilha de auditoria."),
        ("S14..S15", "pass_d2_s14_s15.json",
         "S14 Decision Register: registro de decisões, donos, KPIs e próximos passos.\n"
         "S15 Unknowns, Risks and Required Research: plano Classe A (12 entrevistas 4x3) + MaxDiff + Premortem 10 riscos."),
    )
    by_sid: Dict[str, Dict[str, Any]] = {}
    for rng, ckpt_name, spec in section_blocks:
        for sec in _gen_sections(rng, spec, ckpt_name):
            if isinstance(sec, dict) and sec.get("section_id"):
                by_sid[str(sec["section_id"])] = sec
    core["sections"] = [by_sid[k] for k in sorted(by_sid.keys())]
    return normalize_sections_and_findings(core, bundle, quality_gate=quality_gate)


def repair_flagged_findings(bundle: Dict[str, Any], output: Dict[str, Any], flagged: List[Dict[str, Any]], system_prompt: str, quality_gate: Optional[Dict[str, Any]] = None, model: str = "gpt-4o") -> Dict[str, Any]:
    """Executa no máximo 1 passe cirúrgico ajustando apenas citações/findings ou seções sinalizadas."""
    if not flagged:
        return output
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    client = OpenAI(api_key=api_key, timeout=120.0, max_retries=1) if (api_key and os.getenv("PRISMA_SYNTHESIS_PROVIDER", "auto").lower() != "gemini") else None
    cit_flags = [f for f in flagged if f.get("finding_id") or f.get("evidence_id")]
    err_flags = [f for f in flagged if f.get("error") or f.get("code")]

    if cit_flags:
        ev_map = {e["evidence_id"]: e for e in (bundle.get("evidence_records") or [])}
        cited_eids = {f_item.get("evidence_id") for f_item in cit_flags if f_item.get("evidence_id") in ev_map}
        prompt_f = (
            "Corrija de forma CIRÚRGICA os achados listados em FLAGGED_ITEMS que falharam na revisão semântica.\n"
            "Estreite o `statement` ao que o trecho citado literalmente prova OU remova `evidence_id` não suportado; preserve contra-evidências e nunca use aspas duplas.\n"
            f"FLAGGED_ITEMS:\n{json.dumps(cit_flags, ensure_ascii=False)}\n"
            f"EVIDÊNCIAS:\n{json.dumps([ev_map[e] for e in cited_eids], ensure_ascii=False)}\n"
            f"FINDINGS:\n{json.dumps(output.get('findings'), ensure_ascii=False)}\n"
            'Retorne EXCLUSIVAMENTE JSON: {"findings": [...]} mantendo os mesmos `finding_id`.'
        )
        fixed_f = _llm_json_call(client, model, system_prompt, prompt_f, max_tokens=6000)
        if isinstance(fixed_f.get("findings"), list) and fixed_f["findings"]:
            output["findings"] = fixed_f["findings"]

    if err_flags:
        locs = {str(e.get("location") or "") for e in err_flags if e.get("location")}
        tokens = re.findall(r"'([^']+)'", json.dumps(err_flags, ensure_ascii=False))
        bad_secs = [
            s for s in (output.get("sections") or [])
            if str(s.get("section_id") or "") in locs or any(tok in (s.get("content_markdown") or "") for tok in tokens)
        ] or list(output.get("sections") or [])[:3]
        prompt_s = (
            "Corrija de forma CIRÚRGICA apenas as seções em TARGET_SECTIONS para eliminar os erros apontados em VALIDATOR_ERRORS.\n"
            "Regras: REMOVA números inventados ausentes do bundle, aspas duplas não literais e expressões proibidas (Porto Seguro, 30 dias zero risco, 48h, 5 fluxos em 10h, personas validadas, prova de terceiros como própria) preservando tabelas.\n"
            f"VALIDATOR_ERRORS:\n{json.dumps(err_flags, ensure_ascii=False)}\n"
            f"TARGET_SECTIONS:\n{json.dumps(bad_secs, ensure_ascii=False)}\n"
            'Retorne EXCLUSIVAMENTE JSON: {"sections": [...]} mantendo os mesmos `section_id`.'
        )
        fixed_s = _llm_json_call(client, model, system_prompt, prompt_s, max_tokens=7000)
        repl = {s["section_id"]: s for s in (fixed_s.get("sections") or []) if isinstance(s, dict) and s.get("section_id")}
        output["sections"] = [repl.get(s.get("section_id"), s) for s in (output.get("sections") or [])]

    return normalize_sections_and_findings(output, bundle, quality_gate=quality_gate)
