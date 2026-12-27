"""
PRISMA 2.4 · Construtor do Livro Executivo Aplicável + Módulo 7 Modelado no Swipe File Real.

Transforma o estudo auditado em duas entregas claras (ADR-08, ADR-04 zero "dossiê"):
- Módulos 1–6: Persona, Branding/Tom de Voz, Mercado, Concorrentes, Oferta/Economia e Editorial/Growth em texto corrido fluido.
- Módulo 7: Central de Ativação (Ganchos, Temas, Calendário, Linha Argumentativa, Oferta, Garantia, VSL, LSL, Anúncios,
  Quebra de Status Quo e Comunidade) modelada na carta real mais aderente do `swipefile_catalog.json`.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import time
from typing import Any, Dict, Optional, Sequence
import unicodedata

from openai import OpenAI

from modules.library.manifest import CURATED_CATALOG_PATH
from modules.prisma_engine.full_book_synthesizer import _llm_json_call, _scrub_forbidden
from modules.prisma_engine.governance_facts import build_governance_facts, enforce_governance_in_markdown

_EXEC_SYSTEM_PROMPT = (
    "Você é o Diretor de Estratégia, Produto e Copywriting B2B da VRTICE.\n"
    "Escreva em português brasileiro claro, fluido, executivo e diretamente aplicável por equipe comercial, produto e marketing.\n"
    "REGRAS INVIOLÁVEIS:\n"
    "- NUNCA use a palavra proibida 'doss...' ou 'dossiê'; use 'estudo' ou 'playbook'.\n"
    "- NUNCA invente percentuais, números de amostra, ticket validado ou resultados de clientes inexistentes.\n"
    "- NUNCA use citações de concorrentes (ex.: Total Soluções / Google Business E-016) como estudo de caso da VRTICE.\n"
    "- NUNCA ataque planilhas (proibido 'pare de usar planilhas', 'abandone as planilhas', 'chega de planilhas').\n"
    "- Método canônico tem exatamente 4 Fases (1. Diagnóstico -> 2. 1 Processo Crítico -> 3. Expansão -> 4. Gestão); NUNCA cite 5 etapas ou Fase 5.\n"
    "- NUNCA prometa 'migração sem riscos', 'sem interrupção garantida' ou '48 horas'.\n"
    "- Diferencie com naturalidade o que já é sinal observado no mercado vs o que é hipótese para validar nos 3–5 pilotos pagos.\n"
    "- NUNCA copie métricas de auditoria cruas nem placeholders `{{gov:*}}` para o texto final.\n"
)


def _norm_swipe(text: Any) -> str:
    s = unicodedata.normalize("NFKD", str(text or ""))
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower()


def select_best_swipe_letter_for_study(
    briefing: Dict[str, Any],
    findings: Optional[Sequence[Dict[str, Any]]] = None,
    catalog_path: str | Path = CURATED_CATALOG_PATH,
) -> Dict[str, Any]:
    """Seleciona deterministicamente a carta real mais aderente do Swipe File curado."""
    path = Path(catalog_path)
    if not path.exists():
        return {
            "id": "wsj_fallback",
            "title": "The Wall Street Journal Letter (Letter #1): O Conto dos Dois Homens",
            "author": "Martin Conroy",
            "category": "Hall da Fama",
            "framework": "1. Gancho & Contraste -> 2. Desenvolvimento -> 3. Ponte Mecanismo -> 4. Oferta -> 5. Fechamento",
            "big_idea": "Dois profissionais idênticos terminam em patamares opostos por causa do método de estruturação e decisão.",
            "reusable_big_idea": "Contraste entre esforço manual contínuo e estrutura profissional assistida.",
            "hook": "Em um dia bonito de primavera, dois empreendedores abriram empresas parecidas...",
            "hook_variations": [],
            "unique_mechanism": "Método de Implantação Progressiva",
            "framework_stages": [],
            "key_lessons": ["Contraste narrativo gera identificação sem atacar o esforço do leitor."],
            "fit_reason": "Fallback canônico de contraste B2B.",
        }

    catalog = json.loads(path.read_text(encoding="utf-8"))
    context_txt = " ".join(
        [
            str(briefing.get("oferta") or briefing.get("business_description") or ""),
            str(briefing.get("mecanismo") or briefing.get("unique_mechanism") or ""),
            str(briefing.get("dor_principal") or ""),
            " ".join(str(f.get("statement") or "") for f in (findings or []) if isinstance(f, dict)),
        ]
    ).lower()
    ctx_tokens = set(re.findall(r"[a-z0-9]{4,}", _norm_swipe(context_txt)))
    b2b_bonus_terms = (
        "decis", "gest", "controle", "risco", "prevenc", "estrutur", "processo",
        "negoci", "empres", "autoridade", "contraste", "metodo", "sistema", "dois homens",
    )
    b2b_consultative_signals = (
        "wall street journal", "economist", "rolls-royce", "ogilvy", "bob bly",
        "american express", "b2b", "corporativ", "especificidade", "profissionais",
        "decisoes", "dois homens", "branding", "estrateg",
    )
    off_model_terms = (
        "dutch auction", "name your own price", "inventory liquidation", "liquidacao",
        "empiricus", "renda fixa", "acoes", "dividendos", "cripto", "trader",
        "sobrevivencialismo", "tabaco", "pesca", "carne", "grapefruit", "gourmet",
        "medo", "promessa",
    )
    off_model_categories = ("medo", "promessa", "oferta", "carta de vendas", "sistema")

    best_entry: Dict[str, Any] = catalog[0]
    best_score = -1000.0
    for entry in catalog:
        if not isinstance(entry, dict):
            continue
        hay = _norm_swipe(" ".join(
            str(entry.get(k) or "")
            for k in ("title", "category", "niche", "framework", "big_idea", "reusable_big_idea", "unique_mechanism", "hook")
        ))
        cat_norm = _norm_swipe(entry.get("category"))
        entry_tokens = set(re.findall(r"[a-z0-9]{4,}", hay))
        overlap = len(ctx_tokens & entry_tokens)
        b2b_hits = sum(2.0 for t in b2b_bonus_terms if t in hay)
        consult_hits = min(30.0, sum(6.0 for t in b2b_consultative_signals if t in hay))
        off_penalty = -50.0 if (any(t in hay for t in off_model_terms) or cat_norm in off_model_categories or cat_norm.startswith("financas pessoais")) else 0.0
        cat_bonus = 3.0 if "hall da fama" in cat_norm else 0.0
        curated_bonus = 2.0 if entry.get("has_curated_study") else 0.0
        stages_bonus = 1.5 if entry.get("framework_stages") else 0.0
        score = overlap * 1.2 + b2b_hits + consult_hits + off_penalty + cat_bonus + curated_bonus + stages_bonus
        if score > best_score:
            best_score = score
            best_entry = entry

    return {
        "id": best_entry.get("id"),
        "title": best_entry.get("title"),
        "author": best_entry.get("original_author") or best_entry.get("author") or "Acervo Clássico",
        "category": best_entry.get("category") or "Hall da Fama",
        "niche": best_entry.get("niche") or "Negócios & Decisão",
        "framework": best_entry.get("framework") or "",
        "big_idea": best_entry.get("big_idea") or "",
        "reusable_big_idea": best_entry.get("reusable_big_idea") or best_entry.get("big_idea") or "",
        "hook": best_entry.get("hook") or "",
        "hook_variations": list(best_entry.get("hook_variations") or [])[:5],
        "unique_mechanism": best_entry.get("unique_mechanism") or "",
        "framework_stages": list(best_entry.get("framework_stages") or [])[:6],
        "key_lessons": list(best_entry.get("key_lessons") or [])[:5],
        "fit_reason": f"Selecionada entre {len(catalog)} cartas curadas (score={best_score:.1f}) por alinhamento B2B consultivo (autoridade, contraste operacional e prevenção de risco, excluindo leilão/urgência varejista).",
    }


def _sanitize_playbook_obj(obj: Any, gov_facts: Any) -> Any:
    cleaned = _scrub_forbidden(obj)
    if isinstance(cleaned, str):
        txt, _ = enforce_governance_in_markdown(cleaned, gov_facts)
        return txt
    if isinstance(cleaned, list):
        return [_sanitize_playbook_obj(x, gov_facts) for x in cleaned]
    if isinstance(cleaned, dict):
        return {k: _sanitize_playbook_obj(v, gov_facts) for k, v in cleaned.items()}
    return cleaned


def build_executive_playbook_content(
    study_id: int,
    bundle: Dict[str, Any],
    output_json: Dict[str, Any],
    quality_gate: Dict[str, Any],
    swipe_letter: Dict[str, Any],
    *,
    checkpoint_dir: Optional[str] = None,
    model: str = "gpt-4o",
) -> Dict[str, Any]:
    """Gera em 2 passes estruturados (com checkpoints) o conteúdo executivo da Peça 1."""
    ckpt_root = Path(checkpoint_dir) if checkpoint_dir else None
    if ckpt_root is not None:
        ckpt_root.mkdir(parents=True, exist_ok=True)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    client = OpenAI(api_key=api_key, timeout=120.0, max_retries=1) if (api_key and os.getenv("PRISMA_SYNTHESIS_PROVIDER", "auto").lower() != "gemini") else None

    compact_context = {
        "study_id": study_id,
        "research_charter": bundle.get("research_charter"),
        "findings": output_json.get("findings") or [],
        "competitor_dossiers": bundle.get("competitor_dossiers") or [],
        "three_progressions": quality_gate.get("three_progressions") or {},
        "gate_level": quality_gate.get("gate_level") or "G1_EXPLORATORY",
        "offer_constraints": {
            "brand_thesis": "Arquitetura Operacional Assistida — Organize sua operação. Estruture seus processos. Cresça com clareza.",
            "editorial_thesis": "Sua empresa cresceu. Seus controles conseguem acompanhar?",
            "brand_voice": "Automatize o que é repetitivo. Tenha especialistas quando sua operação precisar.",
            "canonical_4_phases": ["1. Diagnóstico", "2. 1 Processo Crítico", "3. Expansão", "4. Gestão"],
            "ticket_hypothesis": "R$ 800 (hipótese não validada sujeita a 3–5 pilotos pagos medindo Margem de Contribuição = Receita - Custos Variáveis de Entrega)",
        },
        "sample_evidences_direct": [
            {"id": e["evidence_id"], "source": e["source_name"], "excerpt": e["text_excerpt"][:220]}
            for e in (bundle.get("evidence_records") or [])[:25]
        ],
    }

    p1_path = ckpt_root / "exec_pass_1.json" if ckpt_root else None
    part1: Optional[Dict[str, Any]] = None
    if p1_path and p1_path.exists():
        loaded_p1 = json.loads(p1_path.read_text(encoding="utf-8"))
        if isinstance(loaded_p1, dict) and loaded_p1.get("modules"):
            print("[PASS] Reusing executive checkpoint exec_pass_1.json")
            part1 = loaded_p1
        else:
            print("[WARN] Ignoring invalid/empty exec_pass_1.json; regenerating...")
    if part1 is None:
        print("[PASS] Generating Executive Playbook Modules 1..6...")
        prompt_1 = (
            "Gere JSON estrito para a Peça 1 (Livro Executivo Aplicável para cliente e equipe) cobrindo os Módulos 1 a 6 em TEXTO CORRIDO fluido (com tabelas Markdown objetivas onde ajudar), sem jargão técnico de auditoria:\n"
            'Schema JSON: {"executive_summary": str, "modules": ['
            '{"module_id": "M1", "title": "Persona, Compradores B2B & Unidade de Decisão", "markdown": str}, '
            '{"module_id": "M2", "title": "Branding, Posicionamento & Tom de Voz", "markdown": str}, '
            '{"module_id": "M3", "title": "Mercado & Dinâmica Regional", "markdown": str}, '
            '{"module_id": "M4", "title": "Concorrentes & Alternativas Reais", "markdown": str}, '
            '{"module_id": "M5", "title": "Produto, Oferta Modular & Economia de Piloto", "markdown": str}, '
            '{"module_id": "M6", "title": "Linha Editorial, Narrativa & Plano de Validação", "markdown": str}]}\n'
            "Exigências por módulo:\n"
            "- M1: trate o ICP (5–20 colaboradores, serviços/comércio) explicitamente como hipótese de recrutamento; diferencie papel decisório vs pessoa real (em PME o dono acumula papéis); deixe claro o que já apareceu nos sinais digitais vs o que precisa das 12 entrevistas.\n"
            "- M2: apresente a tese 'Arquitetura Operacional Assistida', separe diretrizes escolhidas pela marca vs percepção ainda não medida, classifique ativos operacionais em [PROPOSTO / EM CONSTRUÇÃO / IMPLEMENTADO].\n"
            "- M3: apresente fatos observados no mercado sem preencher PESTEL/Porter no chute; transforme lacunas em perguntas objetivas de campo.\n"
            "- M4: separe claramente ERPs (Bling/Omie/Conta Azul), Gestão de Tarefas (ClickUp), Consultorias e Controles Manuais; não generalize defeitos de um concorrente a todos; trate diferenciação como hipótese (sem declarar vantagem sustentável comprovada).\n"
            "- M5: detalhe 3 pacotes (Essencial 1 processo / Integrado 2–3 / Estruturação Completa) com limites objetivos (usuários, bases, horas, integrações, critério de aceite, responsabilidade do cliente), as 4 fases canônicas (sem Fase 5), Garantia de Escopo e Marcos, liberdade diagnóstica remunerável e Margem de Contribuição por piloto.\n"
            "- M6: tese 'Sua empresa cresceu. Seus controles conseguem acompanhar?', sem atacar planilhas, medindo leads qualificados/agendamentos/pilotos além de CTR.\n"
            f"CONTEXTO DO ESTUDO:\n{json.dumps(compact_context, ensure_ascii=False)[:18000]}"
        )
        part1 = _llm_json_call(client, model, _EXEC_SYSTEM_PROMPT, prompt_1, max_tokens=10240)
        if not isinstance(part1, dict) or not part1.get("modules"):
            raise RuntimeError("Executive playbook pass 1 returned empty modules")
        if p1_path:
            p1_path.write_text(json.dumps(part1, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(2)

    p2_path = ckpt_root / "exec_pass_2.json" if ckpt_root else None
    part2: Optional[Dict[str, Any]] = None
    if p2_path and p2_path.exists():
        loaded_p2 = json.loads(p2_path.read_text(encoding="utf-8"))
        if isinstance(loaded_p2, dict) and loaded_p2.get("hooks"):
            print("[PASS] Reusing executive checkpoint exec_pass_2.json")
            part2 = loaded_p2
        else:
            print("[WARN] Ignoring invalid/empty exec_pass_2.json; regenerating...")
    if part2 is None:
        print("[PASS] Generating Executive Playbook Module 7 (Swipe File Activation)...")
        prompt_2 = (
            "Com base na CARTA-MODELO DO SWIPE FILE abaixo e na estratégia dos Módulos 1–6, gere JSON estrito do Módulo 7 (Respostas Prontas para Teste & Ativação Comercial, não perguntas):\n"
            'Schema JSON: {"swipe_adaptation_rationale": str, "hooks": [{"awareness": str, "hook": str, "angle": str}], '
            '"editorial_themes": [{"theme": str, "objective": str, "proof_angle": str}], '
            '"editorial_calendar_4_weeks": [{"week": str, "channel": str, "format": str, "theme": str, "hook": str, "cta": str, "kpi": str}], '
            '"argumentative_line": [str], "status_quo_break": str, "community_architecture": str, '
            '"offer_and_guarantee_copy": str, "vsl_script": {"title": str, "estimated_minutes": int, "sections": [{"stage": str, "script": str}]}, '
            '"lsl_blueprint": {"headline": str, "subheadline": str, "lead": str, "body_blocks": [str], "offer_stack": str, "guarantee_box": str, "faq": [{"q": str, "a": str}], "cta": str}, '
            '"ads_pack": [{"ad_id": str, "channel": str, "target_role": str, "hook": str, "primary_text": str, "cta": str, "primary_metric": str}]}\n'
            "Exigências:\n"
            "- 10 hooks (variando Inconsciente/Problema/Solução/Produto), 6 temas editoriais, 8 peças no calendário (4 semanas), 7 etapas na linha argumentativa, 5 anúncios B2B completos.\n"
            "- O roteiro de VSL deve ter parágrafos falados completos por seção (mínimo 40 palavras por bloco, nunca esqueletos de 1 linha), e a LSL deve seguir explicitamente os estágios e a Big Idea da CARTA-MODELO DO SWIPE FILE adaptados à realidade de PMEs B2B.\n"
            "- Como o estudo está em gate exploratório (`G0_BLOCKED` ou `G1_EXPLORATORY`), trate toda a copy como hipótese para teste qualitativo pós-entrevistas Classe A e pilotos pagos Classe B.\n"
            "- PROIBIDO atacar planilhas ('pare de usar planilhas', 'abandone as planilhas'), inventar estudos de caso de terceiros como se fossem da VRTICE, prometer 'migração sem riscos' ou prometer prazo de '48h'.\n"
            f"CARTA-MODELO DO SWIPE FILE:\n{json.dumps(swipe_letter, ensure_ascii=False)}\n\n"
            f"RESUMO MÓDULOS 1..6:\n{json.dumps(part1, ensure_ascii=False)[:10000]}"
        )
        part2 = _llm_json_call(client, model, _EXEC_SYSTEM_PROMPT, prompt_2, max_tokens=10240)
        if not isinstance(part2, dict) or not part2.get("hooks"):
            raise RuntimeError("Executive playbook pass 2 returned empty hooks")
        if p2_path:
            p2_path.write_text(json.dumps(part2, ensure_ascii=False, indent=2), encoding="utf-8")

    gov_facts = build_governance_facts(quality_gate, bundle)
    merged = {
        "study_id": study_id,
        "swipe_letter": swipe_letter,
        "executive_summary": part1.get("executive_summary") or "",
        "modules": list(part1.get("modules") or []),
        "module_7": part2,
    }
    return _sanitize_playbook_obj(merged, gov_facts)
