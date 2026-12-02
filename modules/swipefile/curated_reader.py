"""
MARCO ZERO - Leitor, Normalizador e Motor de Abastecimento das Cartas Curadas (Padrão 3 Módulos).

Consome diretamente do banco PostgreSQL (`library_items` + `library_item_studies`) as cartas
curadas no formato canônico enviado na "Atualização de Cartas":
- Ficha Estratégica & Metadados (`metadata_json`, `framework_breakdown`, `key_takeaways`, `actionable_steps`, `target_niches`)
- MÓDULO 1 — Transcrição Integral e Organização Documental da Carta Original (`LibraryItem.body_text`)
- MÓDULO 2 — Debriefing Estratégico & Auditoria das Teses (`LibraryItemStudy.study_text`)
- MÓDULO 3 — Ganchos, Templates, Linha Editorial & Aplicação Prática (`LibraryItemStudy.practical_implementation`)

Abastece de forma unificada:
1. A Biblioteca & Swipe File (`/api/library/items`)
2. O Estúdio Integrado 50/50 (`/api/content/studio-workspace` e `/api/content/apply-template`)
3. O Indexador de Triangulação (`SwipeBlueprintIndexer`)
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session, joinedload

from database.marco_zero_models import LibraryItem, LibraryItemStudy


_HUMAN_KEY_LABELS: Dict[str, str] = {
    "hook": "1. Gancho & Abertura (Hook)",
    "lead": "1. Lead & Captura de Atenção",
    "body": "2. Desenvolvimento & Corpo Argumentativo",
    "bridge": "3. Ponte & Transição para o Mecanismo",
    "pitch": "4. Apresentação da Oferta (Pitch)",
    "offer": "4. Arquitetura da Oferta",
    "offer_stack": "4. Empilhamento de Valor (Offer Stack)",
    "close": "5. Fechamento & Chamada para Ação",
    "ps": "6. P.S. & Reforço de Urgência / Garantia",
    "authority": "Construção de Autoridade & Credibilidade",
    "mechanism": "Mecanismo Único & Tese Central",
    "clinical_mechanism": "Mecanismo Clínico / Técnico",
    "financial_mechanism": "Mecanismo Financeiro / Matemático",
    "concrete_mechanism": "Mecanismo Tangível & Demonstração",
    "antagonist": "Inimigo em Comum & Antagonista",
    "villain": "Vilão / Falso Culpado Desmascarado",
    "risk_reversal": "Reversão de Risco & Garantia",
    "guarantee": "Estrutura de Garantia",
    "guarantees": "Arquitetura de Garantias",
    "double_guarantee": "Dupla Garantia de Performance",
    "arquitetura_garantias": "Arquitetura de Garantias & Reversão de Risco",
    "mecanismo_conversao": "Mecanismo de Conversão & Precificação",
    "pilar_1": "Pilar 01 da Estrutura",
    "pilar_2": "Pilar 02 da Estrutura",
    "pilar_3": "Pilar 03 da Estrutura",
    "movimento_1": "Movimento 01 · Abertura",
    "movimento_2": "Movimento 02 · Conflito & Mecanismo",
    "movimento_3": "Movimento 03 · Resolução & Oferta",
    "P1_Picture": "1. Picture (Imagem Mental & Desejo)",
    "P2_Promise": "2. Promise (Promessa Central)",
    "P3_Proof": "3. Proof (Provas & Demonstração)",
    "P4_Push": "4. Push (Empurrão & Ação Imediata)",
    "core_framework": "Arquitetura Central do Framework",
    "core_concept": "Conceito & Tese Central",
    "conversion_flow": "Fluxo de Conversão",
    "retention_mechanics": "Mecânica de Retenção de Leitura",
    "psychological_drivers": "Gatilhos & Motores Psicológicos",
}


def _humanize_key(raw_key: str) -> str:
    if raw_key in _HUMAN_KEY_LABELS:
        return _HUMAN_KEY_LABELS[raw_key]
    cleaned = re.sub(r"^(etapa|fase|pilar|movimento)_(\d+)_?", r"Etapa \2 · ", raw_key, flags=re.I)
    cleaned = cleaned.replace("_", " ").strip()
    return cleaned[:1].upper() + cleaned[1:] if cleaned else "Etapa da Estrutura"


def normalize_framework_stages(fb: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Converte qualquer formato de `framework_breakdown` salvo nas 71 cartas curadas
    em uma lista padronizada de estágios: `[{"label": str, "summary": str, "elements": List[str]}]`.
    """
    if not fb or not isinstance(fb, dict):
        return []

    stages: List[Dict[str, Any]] = []

    # Caso 1: Contém lista explícita em `stages`
    if isinstance(fb.get("stages"), list):
        for idx, st in enumerate(fb["stages"]):
            if isinstance(st, dict):
                label = (
                    st.get("stage")
                    or st.get("name")
                    or st.get("title")
                    or st.get("step")
                    or f"Etapa {idx + 1}"
                )
                summary = (
                    st.get("purpose")
                    or st.get("description")
                    or st.get("function")
                    or st.get("mechanism")
                    or st.get("action")
                    or ""
                )
                elements: List[str] = []
                for k, v in st.items():
                    if k in {"stage", "name", "title", "step", "purpose", "description", "function"}:
                        continue
                    if isinstance(v, list):
                        elements.extend(str(x) for x in v if x)
                    elif isinstance(v, str) and v.strip():
                        elements.append(v.strip())
                stages.append({
                    "label": str(label).strip(),
                    "summary": str(summary).strip(),
                    "elements": elements,
                })
            elif isinstance(st, str) and st.strip():
                stages.append({"label": f"Etapa {idx + 1}", "summary": st.strip(), "elements": []})

    # Demais chaves do dicionário
    skip_keys = {"stages", "nome", "framework_name"}
    for key, val in fb.items():
        if key in skip_keys or val is None:
            continue
        label = _humanize_key(str(key))
        if isinstance(val, dict):
            sub_name = val.get("nome") or val.get("name") or val.get("title") or ""
            full_label = f"{label}: {sub_name}" if sub_name and sub_name not in label else (sub_name or label)
            summary = val.get("objetivo") or val.get("purpose") or val.get("descricao") or val.get("description") or ""
            elems = val.get("elementos") or val.get("elements") or val.get("steps") or []
            if not isinstance(elems, list):
                elems = [str(elems)] if elems else []
            if not summary and not elems:
                for sk, sv in val.items():
                    if sk not in {"nome", "name", "title"} and sv:
                        elems.append(f"{_humanize_key(str(sk))}: {sv}")
            stages.append({
                "label": str(full_label).strip(),
                "summary": str(summary).strip(),
                "elements": [str(e).strip() for e in elems if str(e).strip()],
            })
        elif isinstance(val, list):
            elems = [str(x).strip() for x in val if str(x).strip()]
            if elems:
                stages.append({
                    "label": label,
                    "summary": elems[0] if len(elems) == 1 else "",
                    "elements": elems if len(elems) > 1 else [],
                })
        elif isinstance(val, str) and val.strip():
            raw_str = val.strip()
            # Se a chave for genérica (ex: pilar_1, etapa_1) e o texto começar com "Título: explicação",
            # extrai o nome real da etapa para nunca mostrar rótulos idênticos entre cartas
            if re.match(r"^(pilar|etapa|fase|movimento|step|stage)[_\s]?\d+$", str(key), flags=re.I):
                m_lbl = re.match(r"^([^:–—\-]{4,65})\s*[:–—\-]\s+(.+)$", raw_str, flags=re.S)
                if m_lbl:
                    label = m_lbl.group(1).strip("* ")
                    raw_str = m_lbl.group(2).strip()
            stages.append({
                "label": label,
                "summary": raw_str,
                "elements": [],
            })

    return stages


def _parse_five_hooks_section(
    hooks_section_text: str,
    full_text: str,
    default_big_idea: str = "",
    default_hook: str = "",
) -> List[Dict[str, str]]:
    """
    Extrai as 5 variações REAIS de gancho do Módulo 3 suportando todos os 5 formatos do banco:
    1) Tabela Markdown na seção de ganchos: | Ângulo | Gancho | Por que funciona |
    2) Linha única com 'Gancho X': - Gancho 01 — Ângulo: Texto... (Mecanismo: ...)
    3) Bloco multi-linha 'Gancho 01 — Ângulo' seguido de frase e 'Mecanismo:'
    4) Lista numerada na seção de ganchos: 01. Texto do gancho...
    """
    target = (hooks_section_text or "").strip()
    hook_variations: List[Dict[str, str]] = []

    if target:
        # Formato 1: Tabela Markdown dentro da seção de ganchos
        for line in target.splitlines():
            s = line.strip()
            if not (s.startswith("|") and s.endswith("|")):
                continue
            cells = [c.strip("* ") for c in s.strip("|").split("|")]
            if len(cells) < 2:
                continue
            first_low = cells[0].lower()
            if (
                "---" in first_low
                or first_low in {"ângulo", "angulo", "tipo", "gancho", "#", "nº", "variação", "variacao"}
            ):
                continue
            cand = cells[1].strip().strip("“”\"'")
            if len(cand) >= 28 and " " in cand:
                why = cells[2].strip() if len(cells) >= 3 else "Mecanismo extraído do Módulo 3."
                hook_variations.append({
                    "angle": cells[0][:75],
                    "hook": cand,
                    "why_it_works": why,
                })
        if len(hook_variations) >= 3:
            return hook_variations[:5]

        # Formato 2 & 3: Blocos iniciados por "Gancho 1", "- Gancho 01 — ...", "GANCHO 01 — ..."
        hook_blocks = re.split(
            r"(?:^|\n)\s*(?:[-*•]\s*)?(?:#{1,4}\s*)?(?:\*\*)?GANCHO\s*0?(\d)\b(?:\*\*)?\s*(?:[—–\-:]\s*)?",
            target,
            flags=re.I,
        )
        # re.split com grupo capturado retorna [prefixo, num1, body1, num2, body2, ...]
        if len(hook_blocks) >= 5:
            hook_variations = []
            for i in range(1, len(hook_blocks) - 1, 2):
                num_str = hook_blocks[i]
                body = hook_blocks[i + 1].strip()
                lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
                if not lines:
                    continue
                angle = f"Gancho 0{num_str}"
                hook_txt = ""
                why_txt = ""

                # Caso single-line: "A mudança de cenário: O mercado muda... (Mecanismo: ...)" ou direto "Você não precisa..."
                first_ln = lines[0].strip("* ")
                mech_paren = re.search(r"\((?:Mecanismo|Por que funciona|Lógica)\s*:\s*([^)]+)\)", body, flags=re.I)
                if mech_paren:
                    why_txt = mech_paren.group(1).strip()

                if len(lines) == 1 or (":" in first_ln and len(first_ln) > 45):
                    clean_first = re.sub(r"\((?:Mecanismo|Por que funciona|Lógica)\s*:[^)]+\)", "", first_ln, flags=re.I).strip()
                    if ":" in clean_first and not clean_first.startswith(("“", "\"")):
                        p_ang, p_hk = clean_first.split(":", 1)
                        if len(p_ang.strip()) <= 48 and len(p_hk.strip()) >= 25:
                            angle = p_ang.strip("* —–-")
                            hook_txt = p_hk.strip().strip("“”\"'")
                        else:
                            hook_txt = clean_first.strip("“”\"'")
                    else:
                        hook_txt = clean_first.strip("“”\"'")
                else:
                    # Caso multi-linha
                    angle = first_ln.strip("* :—–-")[:75]
                    for ln in lines[1:]:
                        low = ln.lower().strip("* ")
                        if low.startswith(("mecanismo:", "por que funciona:", "lógica:", "logica:", "papel:")):
                            if not why_txt:
                                why_txt = re.sub(r"^[^:]+:\s*", "", ln.strip("* ")).strip()
                        elif low.startswith("gancho:"):
                            hook_txt = re.sub(r"^gancho:\s*", "", ln.strip("* "), flags=re.I).strip("“”\"' ")
                        elif not hook_txt and (ln.startswith(("“", "\"")) or len(ln) >= 35):
                            if not low.startswith(("aplicação:", "aplicacao:", "cuidado:", "formato:", "contexto:")):
                                hook_txt = ln.strip("* “”\"'")

                if hook_txt and len(hook_txt) >= 20:
                    hook_variations.append({
                        "angle": angle,
                        "hook": hook_txt,
                        "why_it_works": why_txt or "Variação estratégica extraída do Módulo 3 da carta.",
                    })
            if len(hook_variations) >= 3:
                return hook_variations[:5]

        # Formato 4: Lista numerada simples "01. Texto do gancho..." dentro da seção de ganchos
        num_hooks: List[Dict[str, str]] = []
        for ln in target.splitlines():
            s = ln.strip()
            m = re.match(r"^(?:[-*•]\s*)?(?:\*\*)?0?([1-5])[\.\)]\s+(.+)$", s)
            if m:
                cand = m.group(2).strip().strip("* “”\"'")
                if len(cand) >= 28:
                    num_hooks.append({
                        "angle": f"Variação 0{m.group(1)}",
                        "hook": cand,
                        "why_it_works": "Abertura persuasiva extraída do Módulo 3 da carta.",
                    })
        if len(num_hooks) >= 3:
            return num_hooks[:5]

    # Fallback: citações longas entre aspas no Módulo 3 (ignorando frases curtas ou cabeçalhos)
    if full_text:
        quotes = re.findall(r"[“\"]([^”\"\n]{35,240})[”\"]", full_text)
        seen = set()
        for q in quotes:
            q_clean = q.strip()
            if q_clean.lower() in seen or q_clean == default_big_idea:
                continue
            seen.add(q_clean.lower())
            hook_variations.append({
                "angle": f"Gancho 0{len(hook_variations) + 1}",
                "hook": q_clean,
                "why_it_works": "Extraído do Módulo 3 da carta.",
            })
            if len(hook_variations) >= 5:
                break

    if not hook_variations and default_hook:
        hook_variations.append({
            "angle": "Gancho Principal da Carta",
            "hook": default_hook,
            "why_it_works": "Abertura canônica da peça.",
        })

    return hook_variations[:5]


def extract_module3_intelligence(
    practical_text: Optional[str],
    default_big_idea: str = "",
    default_hook: str = "",
) -> Dict[str, Any]:
    """
    Extrai do MÓDULO 3 (`practical_implementation`) das cartas do Swipe File:
    - `reusable_big_idea`: A Big Idea adaptada para uso contemporâneo.
    - `hook_variations`: Lista das 5 variações reais de gancho do Módulo 3.
    """
    text = (practical_text or "").strip()
    if not text:
        return {
            "reusable_big_idea": default_big_idea,
            "hook_variations": (
                [{"angle": "Gancho Central", "hook": default_hook, "why_it_works": "Abertura clássica da carta."}]
                if default_hook
                else []
            ),
        }

    reusable_big_idea = default_big_idea
    bi_match = re.search(
        r"BIG IDEA(?: REUTILIZÁVEL| ADAPTADA)?\s*[:\-–—]?\s*[“\"']([^”\"'\n|]{25,450})[”\"']",
        text,
        flags=re.I,
    )
    if bi_match:
        reusable_big_idea = bi_match.group(1).strip()

    sections = _split_mod3_sections(text)
    hooks_sec = "\n\n".join(sections.get("five_hooks") or [])
    hook_variations = _parse_five_hooks_section(
        hooks_section_text=hooks_sec,
        full_text=text,
        default_big_idea=reusable_big_idea,
        default_hook=default_hook,
    )

    return {
        "reusable_big_idea": reusable_big_idea,
        "hook_variations": hook_variations,
    }


_DEFAULT_AD_10_STAGES = [
    (1, "Gancho", "Interromper o scroll com contraste, curiosidade ou verdade desconfortável ligada à dor central."),
    (2, "Contextualização", "Situar rapidamente o leitor/espectador no cenário real que ele vive hoje."),
    (3, "Problema", "Nomear o sintoma exato que está travando o resultado do público."),
    (4, "Amplificação", "Mostrar o custo invisível de continuar adiando ou insistindo na abordagem comum."),
    (5, "Quebra de Crença", "Desmontar o falso culpado (inimigo em comum) que o mercado insiste em repetir."),
    (6, "Big Idea", "Apresentar a nova tese central que reorganiza a visão do comprador sobre o tema."),
    (7, "Mecanismo", "Explicar como o mecanismo único proprietário resolve a causa raiz."),
    (8, "Prova", "Apresentar evidência concreta, demonstração verificável ou caso real."),
    (9, "Oferta", "Sintetizar a entrega principal, diferenciais e redução de risco."),
    (10, "CTA", "Chamada para ação clara e de baixa fricção (Direct, diagnóstico ou página)."),
]

_DEFAULT_CAROUSEL_12_SLIDES = [
    (1, "Gancho (Capa)", "Frase de alto contraste para prender atenção e forçar o deslize."),
    (2, "Contexto", "Validação imediata do cenário real do leitor (VoC literal)."),
    (3, "O Problema Real", "Expõe a dor concreta por trás da frustração diária."),
    (4, "Por que o Óbvio Falha", "Ataque elegante ao status quo e ao inimigo em comum."),
    (5, "Quebra de Crença", "Inversão de perspectiva que desmonta o mito do mercado."),
    (6, "Apresentação da Big Idea", "A tese central da carta aplicada ao nicho do cliente."),
    (7, "O Mecanismo Único", "Como o método proprietário opera passo a passo."),
    (8, "Detalhe de Precisão", "Critério técnico visível que separa alto padrão de amadorismo."),
    (9, "Prova / Demonstração", "Exemplo real, dado verificável ou bastidor de cliente."),
    (10, "Implicação Prática", "O que muda nos próximos 30 dias ao aplicar esse critério."),
    (11, "Síntese Salvável", "Resumo estruturado para elevar taxa de salvamentos."),
    (12, "CTA & Direcionamento", "Convite de baixa fricção (palavra-chave no Direct ou diagnóstico)."),
]

_TOPIC_CATEGORIES_CYCLE = [
    ("Atração", "Reels"),
    ("Identificação", "Reels"),
    ("Quebra de Crenças", "Carrossel"),
    ("Autoridade", "Carrossel"),
    ("Demonstração", "Anúncio"),
    ("Desejo", "Carrossel"),
    ("Comerciais", "Carta de Vendas"),
]


def _classify_mod3_heading(heading: str) -> List[str]:
    h = heading.lower()
    if any(k in h for k in ("direção visual", "direcao visual", "tratamento visual", "identidade visual")):
        return ["contemporary_applications"]
    buckets: List[str] = []
    if any(k in h for k in ("carrossel", "12 slides", "slides")):
        buckets.append("carousel_template")
    if any(k in h for k in ("anúncio", "anuncio", "template de ad", "criativo", "peça de anúncio")):
        buckets.append("ad_template")
    if any(k in h for k in ("gancho", "hook")):
        buckets.append("five_hooks")
    if any(k in h for k in ("24 pautas", "calendário", "calendario", "banco de pautas", "pautas")):
        buckets.append("topic_bank_24")
    if any(k in h for k in ("linha editorial", "oito pilares", "8 pilares", "pilares editoriais")):
        buckets.append("editorial_line")
    if any(k in h for k in ("garantia", "redução de risco", "reducao de risco", "reversão de risco", "reversao de risco")):
        buckets.append("guarantee_engineering")
    if any(k in h for k in ("oferta", "empilhamento", "ancoragem", "precificação", "precificacao")):
        buckets.append("offer_engineering")
    if "big idea" in h and not buckets:
        buckets.append("big_idea")
    if not buckets and any(k in h for k in ("aplica", "contempor", "fora do mercado", "nichos", "direção visual", "direcao visual", "adaptação", "adaptacao")):
        buckets.append("contemporary_applications")
    if not buckets and "big idea" in h:
        buckets.append("big_idea")
    return buckets


def _split_mod3_sections(practical_text: str) -> Dict[str, List[str]]:
    """Divide o Módulo 3 nos 9 blocos canônicos preservando 100% do texto real."""
    buckets: Dict[str, List[str]] = {
        "big_idea": [],
        "five_hooks": [],
        "ad_template": [],
        "carousel_template": [],
        "editorial_line": [],
        "topic_bank_24": [],
        "offer_engineering": [],
        "guarantee_engineering": [],
        "contemporary_applications": [],
    }
    text = (practical_text or "").strip()
    if not text:
        return buckets

    lines = text.splitlines()
    current_targets: List[str] = []
    current_buf: List[str] = []

    heading_re = re.compile(r"^(?:#{1,4}\s*)?(?:\*\*)?(?:(\d{1,2})\.\s+)?([^\n]{3,140}?)(?:\*\*)?\s*$")

    def flush() -> None:
        if current_targets and current_buf:
            chunk = "\n".join(current_buf).strip()
            if chunk:
                for t in current_targets:
                    buckets[t].append(chunk)

    for line in lines:
        stripped = line.strip()
        is_heading_candidate = False
        heading_title = ""

        if stripped.startswith("#"):
            is_heading_candidate = True
            heading_title = re.sub(r"^#{1,4}\s*", "", stripped).strip("* ")
        elif re.match(r"^(?:\*\*)?\d{1,2}\.\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]", stripped) and len(stripped) <= 130:
            # Só considera heading top-level se casar com alguma categoria do Módulo 3
            m = heading_re.match(stripped)
            if m:
                cand = m.group(2).strip("* ")
                if _classify_mod3_heading(cand):
                    is_heading_candidate = True
                    heading_title = cand

        if is_heading_candidate:
            matched = _classify_mod3_heading(heading_title)
            if matched:
                flush()
                current_targets = matched
                current_buf = [line]
                continue

        if current_targets:
            current_buf.append(line)

    flush()
    return buckets


def _parse_ad_stages(ad_text: str, big_idea: str, mechanism: str, first_hook: str) -> List[Dict[str, Any]]:
    """
    Extrai as etapas REAIS do Template de Anúncio do Módulo 3 suportando todos os formatos
    presentes no banco PostgreSQL:
    1) Blocos com cabeçalhos em CAIXA ALTA (ex: ABERTURA / GANCHO \\n texto...)
    2) Linhas com rótulo + dois-pontos (ex: - TÍTULO / GANCHO: texto... ou Gancho: texto...)
    3) Tabelas Markdown de 2+ colunas (| Etapa | Texto |) ou callouts 1-coluna (| ABERTURA texto |)
    4) Listas numeradas (1. Etapa: texto...)
    """
    stages: List[Dict[str, Any]] = []
    if not ad_text:
        return [
            {
                "number": num,
                "stage": st_name,
                "guidance": (
                    first_hook if num == 1 and first_hook
                    else big_idea if num == 6 and big_idea
                    else mechanism if num == 7 and mechanism
                    else default_desc
                ),
            }
            for num, st_name, default_desc in _DEFAULT_AD_10_STAGES
        ]

    # Remove linha de título principal "3. Template de anúncio..." e avisos editoriais
    raw_lines = ad_text.splitlines()
    clean_lines: List[str] = []
    for i, ln in enumerate(raw_lines):
        s = ln.strip()
        if i == 0 and re.match(r"^(?:#{1,4}\s*)?(?:\*\*)?\d{1,2}\.\s+template de an", s, flags=re.I):
            continue
        if re.match(r"^\|\s*---\s*(\|\s*---\s*)*\|$", s):
            continue
        if re.match(r"^\|\s*MODELO\b", s, flags=re.I):
            continue
        clean_lines.append(ln)

    cleaned_text = "\n".join(clean_lines).strip()

    # Estratégia A: Cabeçalhos em CAIXA ALTA em linha própria (ex: ABERTURA / GANCHO, IDENTIFICAÇÃO, QUEBRA DE CRENÇA)
    upper_header_re = re.compile(r"^[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9][A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9\s/\-–—·]{2,60}$")
    upper_blocks: List[Dict[str, Any]] = []
    cur_label: Optional[str] = None
    cur_body: List[str] = []
    for ln in clean_lines:
        s = ln.strip().strip("*# ").strip()
        if not s:
            continue
        # Verifica se é um cabeçalho em CAIXA ALTA (sem frases longas com ponto final)
        if upper_header_re.match(s) and not s.endswith(".") and len(s.split()) <= 8 and any(c.isalpha() for c in s):
            if cur_label and cur_body:
                upper_blocks.append({
                    "number": len(upper_blocks) + 1,
                    "stage": cur_label.title(),
                    "guidance": "\n".join(cur_body).strip(),
                })
            cur_label = s
            cur_body = []
        elif cur_label:
            cur_body.append(ln.strip())
    if cur_label and cur_body:
        upper_blocks.append({
            "number": len(upper_blocks) + 1,
            "stage": cur_label.title(),
            "guidance": "\n".join(cur_body).strip(),
        })
    if len(upper_blocks) >= 4:
        return upper_blocks[:12]

    # Estratégia B: Linhas com rótulo + dois-pontos (ex: "- TÍTULO / GANCHO: ..." ou "Gancho: ...")
    colon_blocks: List[Dict[str, Any]] = []
    skip_prefixes = ("estrutura", "nota", "observação", "observacao", "atenção", "atencao", "cuidado", "regra")
    for ln in clean_lines:
        s = ln.strip()
        m = re.match(r"^(?:[-*•]\s*)?(?:\*\*)?([A-Za-zÀ-ÿ0-9/\s\-–—]{3,48})(?:\*\*)?\s*:\s+(.+)$", s)
        if m:
            lbl = m.group(1).strip("* -•")
            val = m.group(2).strip()
            if lbl.lower().startswith(skip_prefixes) or len(val) < 18:
                continue
            colon_blocks.append({
                "number": len(colon_blocks) + 1,
                "stage": lbl[:55],
                "guidance": val,
            })
    if len(colon_blocks) >= 4:
        return colon_blocks[:12]

    # Estratégia C: Tabela Markdown (2+ colunas OU 1 coluna com rótulo em CAIXA ALTA no início da célula)
    table_blocks: List[Dict[str, Any]] = []
    for ln in clean_lines:
        s = ln.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = [c.strip("* ") for c in s.strip("|").split("|")]
        cells = [c for c in cells if c]
        if not cells:
            continue
        first_low = cells[0].lower()
        if first_low in {"etapa", "bloco", "passo", "fase", "#", "seção", "secao", "campo"} or "---" in first_low:
            continue
        if len(cells) >= 2:
            table_blocks.append({
                "number": len(table_blocks) + 1,
                "stage": cells[0][:60],
                "guidance": " — ".join(cells[1:3]).strip(),
            })
        elif len(cells) == 1:
            # Célula única contendo múltiplos blocos separados por CAIXA ALTA (ex: Study #71)
            cell_txt = cells[0]
            parts = re.split(
                r"(?=\b(?:ABERTURA|GANCHO|MANIFESTO|CONTEXTO|CONTRASTE|PROBLEMA|AMPLIFICAÇÃO|QUEBRA|INTERPRETAÇÃO|BIG IDEA|MECANISMO|PROVA|OFERTA|GARANTIA|DECISÃO|CTA)\b(?:\s*/\s*[A-ZÁÉÍÓÚÂÊÔÃÕÇ]+)?)",
                cell_txt,
            )
            for p in parts:
                p_clean = p.strip()
                if len(p_clean) < 20:
                    continue
                pm = re.match(r"^([A-ZÁÉÍÓÚÂÊÔÃÕÇ/\s]{4,36})\s+(.+)$", p_clean)
                if pm:
                    table_blocks.append({
                        "number": len(table_blocks) + 1,
                        "stage": pm.group(1).strip().title()[:55],
                        "guidance": pm.group(2).strip(),
                    })
                else:
                    table_blocks.append({
                        "number": len(table_blocks) + 1,
                        "stage": f"Etapa {len(table_blocks) + 1:02d}",
                        "guidance": p_clean,
                    })
    if len(table_blocks) >= 3:
        return table_blocks[:12]

    # Estratégia D: Lista numerada ou parágrafos reais da própria carta (nunca texto genérico repetido!)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", cleaned_text) if len(p.strip()) >= 25]
    if len(paragraphs) >= 3:
        for idx, para in enumerate(paragraphs[:10], start=1):
            st_name = _DEFAULT_AD_10_STAGES[idx - 1][1] if idx <= len(_DEFAULT_AD_10_STAGES) else f"Bloco {idx:02d}"
            stages.append({
                "number": idx,
                "stage": st_name,
                "guidance": para,
            })
        return stages

    return [
        {
            "number": num,
            "stage": st_name,
            "guidance": (
                first_hook if num == 1 and first_hook
                else big_idea if num == 6 and big_idea
                else mechanism if num == 7 and mechanism
                else default_desc
            ),
        }
        for num, st_name, default_desc in _DEFAULT_AD_10_STAGES
    ]


def _parse_carousel_slides(carousel_text: str, big_idea: str, mechanism: str, first_hook: str) -> List[Dict[str, Any]]:
    """
    Extrai os 12 slides REAIS do Template de Carrossel do Módulo 3 suportando todos os formatos do banco:
    1) Tabela Markdown: | 1. Tese forte | Texto... | ou | 1 | Capa | Texto... |
    2) Linha única por slide: - SLIDE 1 — CAPA: Texto...
    3) Bloco multi-linha por slide: SLIDE 01 — Capa \\n\\n Texto...
    """
    slides: List[Dict[str, Any]] = []
    if carousel_text:
        lines = carousel_text.splitlines()

        # Formato 1: Tabela Markdown (| Slide | Conteúdo | ou | 1 | Capa | Texto |)
        table_slides: List[Dict[str, Any]] = []
        for ln in lines:
            s = ln.strip()
            if not (s.startswith("|") and s.endswith("|")):
                continue
            cells = [c.strip("* ") for c in s.strip("|").split("|")]
            if len(cells) < 2:
                continue
            first_low = cells[0].lower()
            if "---" in first_low or first_low in {"slide", "#", "nº", "número", "numero"}:
                continue
            num_m = re.search(r"\b(\d{1,2})\b", cells[0])
            num = int(num_m.group(1)) if num_m else len(table_slides) + 1
            if not (1 <= num <= 12):
                continue
            if len(cells) >= 3 and cells[2]:
                title = cells[1].strip() or f"Slide {num:02d}"
                guidance = cells[2].strip()
            else:
                # Ex: | 1. Tese forte | “O cenário mudou...” |
                title = re.sub(r"^\d{1,2}[\.\):\-]?\s*", "", cells[0]).strip() or f"Slide {num:02d}"
                guidance = cells[1].strip()
            table_slides.append({
                "slide_number": num,
                "title": title[:95],
                "guidance": guidance,
            })
        if len(table_slides) >= 6:
            table_slides.sort(key=lambda x: x["slide_number"])
            return table_slides[:12]

        # Formato 2 & 3: Parsing linha a linha por cabeçalho de Slide (funciona para single-line e multi-line!)
        slide_header_re = re.compile(
            r"^(?:[-*•]\s*)?(?:#{1,4}\s*)?(?:\*\*)?(?:Slide|SLIDE)\s*(\d{1,2})\b(?:\*\*)?\s*(?:[:—–\-]\s*)?(.*)$"
        )
        cur_num: Optional[int] = None
        cur_title = ""
        cur_body: List[str] = []
        seen_nums = set()

        def flush_slide() -> None:
            if cur_num is not None and cur_num not in seen_nums:
                seen_nums.add(cur_num)
                body_joined = " ".join(x.strip() for x in cur_body if x.strip()).strip()
                final_title = cur_title.strip("* :—–-") or f"Slide {cur_num:02d}"
                final_guidance = body_joined
                # Se for formato single-line "- SLIDE 1 — CAPA: texto do slide..."
                if not final_guidance and ":" in final_title:
                    t_parts = final_title.split(":", 1)
                    final_title = t_parts[0].strip("* :—–-")
                    final_guidance = t_parts[1].strip()
                elif not final_guidance and " — " in final_title:
                    t_parts = final_title.split(" — ", 1)
                    final_title = t_parts[0].strip("* :—–-")
                    final_guidance = t_parts[1].strip()
                slides.append({
                    "slide_number": cur_num,
                    "title": (final_title or f"Slide {cur_num:02d}")[:95],
                    "guidance": final_guidance or final_title,
                })

        for ln in lines:
            s = ln.strip()
            if not s:
                continue
            m = slide_header_re.match(s)
            if m:
                num = int(m.group(1))
                if 1 <= num <= 12:
                    flush_slide()
                    cur_num = num
                    cur_title = (m.group(2) or "").strip()
                    cur_body = []
                    continue
            if cur_num is not None:
                # Para se chegar em outro cabeçalho numerado do Módulo 3
                if re.match(r"^(?:#{1,4}\s*)?\d{1,2}\.\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]", s) and not s.lower().startswith("slide"):
                    break
                cur_body.append(s)
        flush_slide()

    slides.sort(key=lambda x: x["slide_number"])
    if len(slides) < 6:
        slides = [
            {
                "slide_number": num,
                "title": s_title,
                "guidance": (
                    first_hook if num == 1 and first_hook
                    else big_idea if num == 6 and big_idea
                    else mechanism if num == 7 and mechanism
                    else s_desc
                ),
            }
            for num, s_title, s_desc in _DEFAULT_CAROUSEL_12_SLIDES
        ]
    return slides[:12]


def _parse_editorial_pillars(editorial_text: str, key_takeaways: List[str], big_idea: str) -> List[Dict[str, Any]]:
    pillars: List[Dict[str, Any]] = []
    if editorial_text:
        lines = editorial_text.splitlines()
        cur_p: Optional[Dict[str, Any]] = None

        def flush_p() -> None:
            if cur_p and len(pillars) < 8:
                pillars.append(cur_p)

        for line_idx, line in enumerate(lines):
            s = line.strip()
            if not s:
                continue
            if line_idx == 0 and _classify_mod3_heading(s):
                continue
            if re.search(r"(?:24 pautas|calendário editorial|banco de pautas|distribuição de 24)", s, flags=re.I) and (len(pillars) >= 4 or cur_p):
                break

            # Tabela Markdown: | 1. Leitura de cenário | Explicar mudanças... | “O que mudou...” |
            if s.startswith("|") and s.endswith("|"):
                cells = [c.strip("* ") for c in s.strip("|").split("|")]
                if len(cells) >= 2 and "---" not in cells[0] and cells[0].lower() not in {"pilar", "#", "nº", "tema", "território", "territorio"}:
                    p_name = re.sub(r"^\d{1,2}[\.\):\-]?\s*", "", cells[0]).strip()
                    if len(p_name) <= 2 and len(cells) >= 3:
                        p_name = cells[1].strip()
                        p_desc = " — ".join(c for c in cells[2:4] if c)
                    else:
                        p_desc = " — ".join(c for c in cells[1:3] if c)
                    if len(p_name) >= 3 and len(pillars) < 8:
                        pillars.append({
                            "number": len(pillars) + 1,
                            "name": p_name[:95],
                            "description": p_desc[:280] or p_name,
                            "ideas": [],
                        })
                continue

            # Cabeçalho de Pilar: "- Pilar 1 — Nome: Descrição" ou "Pilar 1 — Nome" ou "1. Nome"
            m_pilar = re.match(
                r"^(?:[-*•]\s*)?(?:#{1,4}\s*)?(?:\*\*)?(?:Pilar\s*0?(\d)|0?([1-8])[\.\)])(?:\*\*)?\s*(?:[—–\-:]\s*)?(.+)$",
                s,
                flags=re.I,
            )
            if m_pilar:
                raw_rest = m_pilar.group(3).strip("* :—–-")
                # Se for uma pauta numerada longa dentro de Study #65 (ex: "1. Renda recorrente não é sinônimo..."), não é pilar se já temos cur_p com "Pilar"
                if cur_p and not re.match(r"^(?:[-*•]\s*)?(?:#{1,4}\s*)?(?:\*\*)?Pilar\b", s, flags=re.I) and "pilar" in editorial_text.lower():
                    # Pode ser uma sub-pauta numerada debaixo do pilar (ex: Study #65)
                    if len(raw_rest) >= 18:
                        cur_p.setdefault("ideas", []).append(raw_rest)
                    continue
                flush_p()
                parts = re.split(r"(?:\*\*)?\s*[:—–\-]\s+", raw_rest, maxsplit=1)
                name = parts[0].strip("* ")
                desc = parts[1].strip("* ") if len(parts) > 1 else ""
                cur_p = {
                    "number": len(pillars) + 1,
                    "name": name[:95],
                    "description": desc[:280],
                    "ideas": [],
                }
                continue

            if cur_p:
                low = s.lower().strip("* -•")
                if low.startswith(("objetivo:", "papel:", "função:", "funcao:")):
                    obj_val = re.sub(r"^[^:]+:\s*", "", s.strip("* -•")).strip()
                    cur_p["description"] = (f"{cur_p['description']} {obj_val}".strip())[:280]
                elif low.startswith(("ideias de conteúdo:", "ideias de conteudo:", "pautas:", "exemplos de pautas:", "temas:")):
                    ideas_raw = re.sub(r"^[^:]+:\s*", "", s.strip("* -•")).strip()
                    for idea in re.split(r"\s*;\s*|\s*\|\s*", ideas_raw):
                        ic = idea.strip(". ")
                        if len(ic) >= 10:
                            cur_p["ideas"].append(ic)
                elif not cur_p["description"] and len(s) >= 15 and not s.startswith("#"):
                    cur_p["description"] = s[:280]

        flush_p()

    for p in pillars:
        if not p.get("description"):
            p["description"] = p["name"]

    if len(pillars) < 4:
        base_names = [
            ("Leitura de Cenário & Mudança", f"Mostrar o que mudou no mercado a partir da tese: {big_idea[:110]}"),
            ("Quebra de Crenças do Comprador", "Questionar com evidências o conselho padrão que trava a persona."),
            ("Critérios & Sinais de Decisão", "Ensinar a persona a separar métrica real de ruído superficial."),
            ("Mecanismo & Método na Prática", "Abrir como o processo funciona em etapas claras e verificáveis."),
            ("Estudos de Caso & Bastidores", "Mostrar ponto de partida, intervenção e limites reais sem exagero."),
            ("Comparação de Alternativas", "Comparar custos, riscos e retorno entre o caminho antigo e o novo."),
            ("Objeções & Perguntas Frequentes", "Responder com transparência às dúvidas que travam a decisão."),
            ("Oferta, Garantia & Próximo Passo", "Apresentar como funciona o acompanhamento e a redução de risco."),
        ]
        pillars = [
            {"number": idx, "name": nm, "description": ds, "ideas": []}
            for idx, (nm, ds) in enumerate(base_names, start=1)
        ]
    return pillars[:8]


def _infer_topic_category(text: str, idx: int) -> tuple[str, str]:
    low = text.lower()
    if any(k in low for k in ("oferta", "garantia", "preço", "preco", "vaga", "convite", "diagnóstico", "comercial", "cta", "comprar", "assinatura", "programa")):
        return "Comerciais", "Carta de Vendas"
    if any(k in low for k in ("mito", "mentira", "erro", "verdade", "crença", "crenca", "pare de", "por que", "falso", "sinônimo", "sinonimo", "não é")):
        return "Quebra de Crenças", "Carrossel"
    if any(k in low for k in ("como funciona", "passo", "mecanismo", "demonstra", "bastidor", "teste", "raio-x", "revisão", "revisao", "por dentro")):
        return "Demonstração", "Anúncio"
    if any(k in low for k in ("caso", "prova", "autoridade", "estudo", "número", "numero", "critério", "criterio", "diferença", "diferenca", "comparação", "comparacao")):
        return "Autoridade", "Carrossel"
    if any(k in low for k in ("desejo", "resultado", "futuro", "conquistar", "liberdade", "previsib", "cenário", "cenario")):
        return "Desejo", "Reels"
    if any(k in low for k in ("você", "voce", "sente", "cansa", "dor", "frustra", "trava", "custo")):
        return "Identificação", "Reels"
    return _TOPIC_CATEGORIES_CYCLE[idx % len(_TOPIC_CATEGORIES_CYCLE)]


def _normalize_format_label(raw_fmt: str, fallback: str = "Carrossel") -> str:
    low = (raw_fmt or "").lower()
    if any(k in low for k in ("reel", "vídeo", "video", "curto")):
        return "Reels"
    if any(k in low for k in ("carrossel", "slide", "estudo de caso", "tutorial", "comparativo")):
        return "Carrossel"
    if any(k in low for k in ("anúncio", "anuncio", "ad", "tráfego", "trafego")):
        return "Anúncio"
    if any(k in low for k in ("carta", "vsl", "página", "pagina", "oferta")):
        return "Carta de Vendas"
    if any(k in low for k in ("story", "stories", "q&a", "caixinha", "enquete")):
        return "Stories"
    if any(k in low for k in ("post", "estático", "estatico", "texto", "thread")):
        return "Post Estático"
    return fallback


def _parse_topic_bank_24(
    topic_text: str,
    big_idea: str,
    hook_variations: List[Dict[str, str]],
    key_takeaways: List[str],
    actionable_steps: List[str],
    title: str,
    editorial_pillars: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """
    Extrai as 24 Pautas REAIS do Módulo 3 suportando todos os 6 formatos das cartas no banco:
    A) Tabela 4 colunas: | Nº | Pilar | Formato | Tema | (ex: Study #68)
    B) Tabela 3 colunas: | Nº | Pilar | Pauta | (ex: Study #70)
    C) Tabela 3 colunas: | Semana | Pauta | Formato | (ex: Study #71)
    D) Blocos 'Publicação 1: "..." \\n Formato: ... \\n Objetivo: ...' (ex: Studies #30..#40)
    E) Lista numerada 1..24 sob os 8 pilares (ex: Study #65)
    F) Ideias de conteúdo / Pautas separadas por ';' dentro dos 8 pilares (ex: Studies #24..#29, #48, #67)
    NUNCA mistura `actionable_steps` ou `key_takeaways` técnicos como se fossem pautas.
    """
    topics: List[Dict[str, Any]] = []
    current_cat: Optional[str] = None
    format_keywords = {"carrossel", "reel", "reels", "post", "post salvável", "estudo de caso", "tutorial", "stories", "stories/q&a", "bastidores", "vídeo", "video", "anúncio", "anuncio"}

    if topic_text:
        # 1) Formato D: Blocos "Publicação X: ..." (Studies #30..#40)
        pub_matches = list(
            re.finditer(
                r"Publica[çc][ãa]o\s*(\d{1,2})\s*:\s*[“\"']?([^\n”\"']+)[”\"']?(?:\s*\n\s*Formato\s*:\s*([^\n\.]+)\.?)?(?:\s*\n\s*Objetivo\s*:\s*([^\n]+))?",
                topic_text,
                flags=re.I,
            )
        )
        if len(pub_matches) >= 6:
            for m in pub_matches[:24]:
                t_title = m.group(2).strip("“”\"' .")
                raw_fmt = (m.group(3) or "").strip()
                t_obj = (m.group(4) or "").strip()
                cat, def_fmt = _infer_topic_category(f"{t_title} {t_obj}", len(topics))
                topics.append({
                    "number": len(topics) + 1,
                    "title": t_title[:180],
                    "category": cat,
                    "objective": t_obj[:220] or f"Pauta extraída do calendário editorial da carta.",
                    "suggested_format": _normalize_format_label(raw_fmt, def_fmt),
                })
            return topics[:24]

        # 2) Formatos A, B, C (Tabelas Markdown) e Formato E (Lista numerada 1..24)
        for line in topic_text.splitlines():
            s = line.strip()
            if not s:
                continue
            # Detecta cabeçalho de Pilar (ex: "- Pilar 1 — Fundamentos:")
            m_pil = re.match(r"^(?:[-*•]\s*)?(?:#{1,4}\s*)?(?:\*\*)?Pilar\s*0?\d\s*[—–\-:]\s*(.+)$", s, flags=re.I)
            if m_pil:
                current_cat = m_pil.group(1).strip("* :—–-")[:45]
                continue

            if s.startswith("|") and s.endswith("|"):
                cells = [c.strip("* ") for c in s.strip("|").split("|")]
                if len(cells) < 2 or "---" in cells[0]:
                    continue
                c0_low = cells[0].lower()
                if c0_low in {"#", "nº", "no", "pauta", "tema", "dia", "semana", "pilar", "categoria"}:
                    continue
                # Ignora tabelas de resumo de distribuição (ex: "| Dependência financeira | 3 | Conscientização |")
                if len(cells) >= 3 and re.match(r"^\d{1,2}$", cells[1]):
                    continue

                t_title = ""
                t_cat = current_cat or ""
                t_fmt = ""
                t_obj = ""

                if len(cells) >= 4 and re.match(r"^\d{1,2}$", cells[0]):
                    # Formato A: | 1 | Crenças | Carrossel | Aluguel é jogar dinheiro fora?... |
                    t_cat = cells[1]
                    if cells[2].lower() in format_keywords or len(cells[3]) > len(cells[2]):
                        t_fmt = cells[2]
                        t_title = cells[3]
                        t_obj = cells[4] if len(cells) >= 5 else ""
                    else:
                        t_title = cells[2]
                        t_obj = cells[3]
                elif len(cells) == 3 and re.match(r"^\d{1,2}$", cells[0]):
                    # Formato B: | 01 | Fora do radar | Por que uma ação pouco negociada... |
                    if len(cells[2]) > len(cells[1]):
                        t_cat = cells[1]
                        t_title = cells[2]
                    else:
                        t_title = cells[1]
                        t_fmt = cells[2]
                elif len(cells) >= 3 and cells[0].lower().startswith("semana"):
                    # Formato C: | Semana 1 | O que mudou no cenário... | Carrossel |
                    t_cat = cells[0]
                    t_title = cells[1]
                    t_fmt = cells[2]
                    t_obj = cells[3] if len(cells) >= 4 else ""
                else:
                    # Escolhe a célula mais longa como título da pauta
                    longest = max(cells, key=len)
                    t_title = longest

                t_title = t_title.strip("“”\"' ")
                if len(t_title) >= 12:
                    inf_cat, inf_fmt = _infer_topic_category(f"{t_cat} {t_title} {t_obj}", len(topics))
                    topics.append({
                        "number": len(topics) + 1,
                        "title": t_title[:180],
                        "category": t_cat or inf_cat,
                        "objective": t_obj[:220] or f"Pauta do eixo '{t_cat or inf_cat}' derivada da carta.",
                        "suggested_format": _normalize_format_label(t_fmt, inf_fmt),
                    })
            else:
                # Formato E: Lista numerada "1. Renda recorrente não é sinônimo..."
                m = re.match(r"^(?:[-*•]\s*)?(?:\*\*)?(\d{1,2})[\.\)]\s+(.+)$", s)
                if m:
                    num = int(m.group(1))
                    raw_body = m.group(2).strip()
                    # Ignora se for um cabeçalho de Pilar ("1. Dependência de uma única fonte de renda" curto sem verbo/pontuação quando há pilares separados)
                    if _classify_mod3_heading(raw_body) and len(raw_body) < 65:
                        continue
                    if 1 <= num <= 30 and len(raw_body) >= 18:
                        parts = re.split(r"\s+[—–]\s+", raw_body, maxsplit=1)
                        t_title = parts[0].strip("* “”\"'")
                        t_obj = parts[1].strip("* ") if len(parts) > 1 else ""
                        inf_cat, inf_fmt = _infer_topic_category(f"{current_cat or ''} {t_title} {t_obj}", len(topics))
                        topics.append({
                            "number": len(topics) + 1,
                            "title": t_title[:180],
                            "category": current_cat or inf_cat,
                            "objective": t_obj[:220] or f"Pauta do eixo '{current_cat or inf_cat}' derivada da carta.",
                            "suggested_format": inf_fmt,
                        })
            if len(topics) >= 24:
                break

    # 3) Formato F: Extrai das 'ideas' (Ideias de conteúdo / Pautas) presentes dentro dos 8 Pilares!
    if len(topics) < 12 and editorial_pillars:
        for pl in editorial_pillars:
            p_name = pl.get("name") or "Pilar Editorial"
            for idea in pl.get("ideas") or []:
                if len(topics) >= 24:
                    break
                inf_cat, inf_fmt = _infer_topic_category(f"{p_name} {idea}", len(topics))
                topics.append({
                    "number": len(topics) + 1,
                    "title": idea[:180],
                    "category": p_name[:45],
                    "objective": pl.get("description", "")[:220],
                    "suggested_format": inf_fmt,
                })

    # 4) Se a carta for do lote inicial (#1..#13) sem 24 pautas explícitas, gera 24 pautas centradas na PERSONA
    # a partir dos 8 pilares e dos 5 ganchos da carta (SEM usar actionable_steps ou key_takeaways técnicos!)
    if len(topics) < 12:
        pillars_src = editorial_pillars or []
        angle_templates = [
            ("Quebra de Crença", "Carrossel", "O mito que faz seu cliente errar ao tentar decidir sobre"),
            ("Critério Prático", "Reels", "3 perguntas simples para o seu cliente avaliar antes de escolher"),
            ("Bastidor & Prova", "Carrossel", "O que realmente acontece na prática quando aplicamos"),
        ]
        for p_idx, pl in enumerate(pillars_src[:8]):
            p_name = pl.get("name") or f"Pilar 0{p_idx + 1}"
            p_desc = (pl.get("description") or "").rstrip(".")
            for a_cat, a_fmt, a_prefix in angle_templates:
                if len(topics) >= 24:
                    break
                t_cand = f"{p_name}: {p_desc}" if len(p_desc) > 15 and p_desc != p_name else f"{a_prefix} {p_name.lower()}"
                topics.append({
                    "number": len(topics) + 1,
                    "title": t_cand[:180],
                    "category": p_name[:45],
                    "objective": f"Educar e preparar a persona no pilar '{p_name}'.",
                    "suggested_format": a_fmt,
                })

    return topics[:24]


def _derive_reels_from_ad(ad_stages: List[Dict[str, Any]], first_hook: str) -> List[Dict[str, Any]]:
    """
    Deriva o roteiro de Reels (45–60s) diretamente das etapas REAIS do Anúncio desta carta,
    mantendo fidelidade total à tese e progressão argumentativa da peça.
    """
    if not ad_stages:
        return []
    n = len(ad_stages)

    def _join_slice(start: int, end: int) -> str:
        return "\n".join((st.get("guidance") or "").strip() for st in ad_stages[start:end] if (st.get("guidance") or "").strip()).strip()

    def _titles_slice(start: int, end: int) -> str:
        return " + ".join(st.get("stage", "") for st in ad_stages[start:end] if st.get("stage"))[:75]

    if n >= 5:
        s1_end = 1
        s2_end = max(2, n // 3)
        s3_end = max(s2_end + 1, (2 * n) // 3)
        s4_end = max(s3_end + 1, n - 1)
        slices = [
            ("00:00–00:04", "Gancho (Interrupção)", 0, s1_end),
            ("00:04–00:15", _titles_slice(s1_end, s2_end) or "Contexto & Dor", s1_end, s2_end),
            ("00:15–00:30", _titles_slice(s2_end, s3_end) or "Quebra de Crença & Big Idea", s2_end, s3_end),
            ("00:30–00:46", _titles_slice(s3_end, s4_end) or "Mecanismo & Prova", s3_end, s4_end),
            ("00:46–00:58", _titles_slice(s4_end, n) or "Oferta & CTA", s4_end, n),
        ]
    else:
        timings = ["00:00–00:04", "00:04–00:18", "00:18–00:35", "00:35–00:50", "00:50–00:58"]
        slices = [
            (timings[min(i, len(timings) - 1)], st.get("stage") or f"Cena {i + 1}", i, i + 1)
            for i, st in enumerate(ad_stages)
        ]

    scenes: List[Dict[str, Any]] = []
    for idx, (timing, label, a, b) in enumerate(slices, start=1):
        script = _join_slice(a, b)
        if idx == 1 and not script and first_hook:
            script = first_hook
        if script:
            scenes.append({
                "scene_number": idx,
                "timing": timing,
                "title": label,
                "script": script,
            })
    return scenes


def parse_module3_deliverables(
    practical_text: Optional[str],
    title: str,
    big_idea: str,
    reusable_big_idea: str,
    unique_mechanism: str,
    hook_variations: List[Dict[str, str]],
    framework_stages: List[Dict[str, Any]],
    key_takeaways: List[str],
    actionable_steps: List[str],
) -> Dict[str, Any]:
    """
    Separa e categoriza o MÓDULO 3 de cada carta curada nos 9 entregáveis oficiais:
    1. big_idea
    2. five_hooks
    3. ad_template (10 etapas)
    4. carousel_template (12 slides)
    5. editorial_line (8 pilares)
    6. topic_bank_24 (24 pautas categorizadas)
    7. offer_engineering
    8. guarantee_engineering
    9. contemporary_applications
    """
    sections = _split_mod3_sections(practical_text or "")
    first_hook = hook_variations[0]["hook"] if hook_variations else ""

    big_idea_text = "\n\n".join(sections["big_idea"]).strip()
    hooks_text = "\n\n".join(sections["five_hooks"]).strip()
    ad_text = "\n\n".join(sections["ad_template"]).strip()
    carousel_text = "\n\n".join(sections["carousel_template"]).strip()
    editorial_text = "\n\n".join(sections["editorial_line"]).strip()
    topic_text = "\n\n".join(sections["topic_bank_24"]).strip()
    offer_text = "\n\n".join(sections["offer_engineering"]).strip()
    guarantee_text = "\n\n".join(sections["guarantee_engineering"]).strip()
    apps_text = "\n\n".join(sections["contemporary_applications"]).strip()

    # Extrai ganchos priorizando a seção dedicada de five_hooks
    parsed_hooks = hook_variations
    if hooks_text:
        dedicated_intel = extract_module3_intelligence(hooks_text, default_big_idea=reusable_big_idea, default_hook=first_hook)
        if dedicated_intel["hook_variations"]:
            parsed_hooks = dedicated_intel["hook_variations"][:5]

    ad_stages = _parse_ad_stages(ad_text, reusable_big_idea or big_idea, unique_mechanism, first_hook)
    reels_scenes = _derive_reels_from_ad(ad_stages, first_hook)
    carousel_slides = _parse_carousel_slides(carousel_text, reusable_big_idea or big_idea, unique_mechanism, first_hook)
    editorial_pillars = _parse_editorial_pillars(editorial_text, key_takeaways, reusable_big_idea or big_idea)
    topic_items = _parse_topic_bank_24(
        topic_text or editorial_text,
        reusable_big_idea or big_idea,
        parsed_hooks,
        key_takeaways,
        actionable_steps,
        title,
        editorial_pillars=editorial_pillars,
    )

    # Fallbacks ancorados no framework real da carta para estudos mais antigos sem subseção textual explícita
    if not offer_text:
        offer_stages = [
            f"• {st['label']}: {st['summary']} {' '.join(st.get('elements', [])[:3])}".strip()
            for st in framework_stages
            if any(k in (st.get("label", "") + " " + st.get("summary", "")).lower() for k in ("ofert", "pitch", "stack", "preç", "prec", "convers"))
        ]
        offer_text = (
            "\n".join(offer_stages)
            if offer_stages
            else (
                f"Arquitetura de Oferta derivada de '{title}':\n"
                f"• Mecanismo central: {unique_mechanism}\n"
                f"• Big Idea da oferta: {reusable_big_idea or big_idea}\n"
                f"• Empilhamento de valor: combine o entregável principal com diagnóstico inicial, checklist de execução e acompanhamento de implementação."
            )
        )

    if not guarantee_text:
        guar_stages = [
            f"• {st['label']}: {st['summary']} {' '.join(st.get('elements', [])[:3])}".strip()
            for st in framework_stages
            if any(k in (st.get("label", "") + " " + st.get("summary", "")).lower() for k in ("garant", "risco", "risk"))
        ]
        guarantee_text = (
            "\n".join(guar_stages)
            if guar_stages
            else (
                "Modelos de Reversão de Risco aplicáveis a esta carta:\n"
                "• Garantia de Satisfação (Incondicional): devolução integral dentro da janela de avaliação sem burocracia.\n"
                "• Garantia Condicional de Implementação: se o cliente aplicar o mecanismo e não atingir o marco acordado, recebe sessão extra de ajuste.\n"
                "• Garantia de Acompanhamento: suporte próximo na fase crítica de implementação para eliminar risco percebido."
            )
        )

    if not apps_text and actionable_steps:
        apps_text = "\n".join(f"• {step}" for step in actionable_steps)

    return {
        "big_idea": {
            "label": "Extração da Big Idea",
            "reusable_big_idea": reusable_big_idea or big_idea,
            "content": big_idea_text or (reusable_big_idea or big_idea),
            "extracted": bool(big_idea_text),
        },
        "five_hooks": {
            "label": "Cinco Variações de Ganchos",
            "items": parsed_hooks[:5],
            "content": hooks_text,
            "extracted": bool(hooks_text),
        },
        "ad_template": {
            "label": "Template de Anúncio",
            "stages": ad_stages,
            "content": ad_text,
            "extracted": bool(ad_text),
        },
        "reels_template": {
            "label": "Template de Reels (Derivado do Anúncio)",
            "scenes": reels_scenes,
            "extracted": bool(ad_text),
        },
        "carousel_template": {
            "label": "Template de Carrossel (12 Slides)",
            "slides": carousel_slides,
            "content": carousel_text,
            "extracted": bool(carousel_text),
        },
        "editorial_line": {
            "label": "Linha Editorial (8 Pilares)",
            "pillars": editorial_pillars,
            "content": editorial_text,
            "extracted": bool(editorial_text),
        },
        "topic_bank_24": {
            "label": "Banco de 24 Pautas",
            "items": topic_items,
            "content": topic_text,
            "extracted": bool(topic_text),
        },
        "offer_engineering": {
            "label": "Engenharia da Oferta",
            "content": offer_text,
            "extracted": bool(sections["offer_engineering"]),
        },
        "guarantee_engineering": {
            "label": "Engenharia da Garantia",
            "content": guarantee_text,
            "extracted": bool(sections["guarantee_engineering"]),
        },
        "contemporary_applications": {
            "label": "Aplicações Contemporâneas",
            "content": apps_text or "Aplicável a negócios de alto valor, serviços especializados, infoprodutos e consultorias.",
            "extracted": bool(sections["contemporary_applications"]),
        },
    }


def serialize_curated_item(
    item: LibraryItem,
    is_locked: bool = False,
    access_mode: str = "full",
    limited_quota: int = 20,
) -> Dict[str, Any]:
    """
    Serializa um `LibraryItem` + `LibraryItemStudy` no modelo completo de 3 Módulos
    para consumo pela Biblioteca, pelo Estúdio e pelo Indexador.
    """
    meta = dict(item.metadata_json or {})
    study: Optional[LibraryItemStudy] = item.study
    study_meta = dict(study.metadata_json or {}) if study and study.metadata_json else {}

    raw_mod1 = item.body_text or ""
    raw_mod2 = (study.study_text if study else None) or meta.get("commented_study") or ""
    raw_mod3 = (study.practical_implementation if study else None) or meta.get("practical_implementation") or ""

    raw_fb = (study.framework_breakdown if study and study.framework_breakdown else None) or meta.get("framework_breakdown") or {}
    framework_stages = normalize_framework_stages(raw_fb)

    raw_fw_name = (
        (raw_fb.get("nome") if isinstance(raw_fb, dict) else None)
        or (raw_fb.get("framework_name") if isinstance(raw_fb, dict) else None)
        or meta.get("framework")
        or ""
    ).strip()

    # Se o framework for genérico (ex: "AIDA", "Arquitetura Clássica..."), deriva a arquitetura REAL
    # da própria carta a partir dos estágios de framework_breakdown ou do mecanismo único real
    if not raw_fw_name or raw_fw_name.upper() in {"AIDA", "PAS", "STORY-LESSON-PITCH", "PROBLEM-SOLUTION"} or "clássica de resposta direta" in raw_fw_name.lower():
        if framework_stages:
            stage_chain = " → ".join(st["label"] for st in framework_stages[:4] if st.get("label"))
            framework_name = stage_chain if stage_chain else (meta.get("unique_mechanism") or item.title)
        elif meta.get("unique_mechanism"):
            framework_name = str(meta["unique_mechanism"])[:110]
        else:
            framework_name = raw_fw_name or "Estrutura Persuasiva Proprietária"
    else:
        framework_name = raw_fw_name

    big_idea = (
        meta.get("big_idea")
        or item.description
        or (raw_fb.get("core_concept") if isinstance(raw_fb, dict) else None)
        or item.title
    )
    default_hook = (
        meta.get("hook")
        or (raw_fb.get("hook") if isinstance(raw_fb, dict) and isinstance(raw_fb.get("hook"), str) else None)
        or big_idea
    )

    mod3_intel = extract_module3_intelligence(raw_mod3, default_big_idea=str(big_idea), default_hook=str(default_hook))
    primary_hook = (
        mod3_intel["hook_variations"][0]["hook"]
        if (not meta.get("hook") and mod3_intel["hook_variations"])
        else str(default_hook)
    )

    key_takeaways: List[str] = []
    if study and isinstance(study.key_takeaways, list) and study.key_takeaways:
        key_takeaways = [str(x).strip() for x in study.key_takeaways if str(x).strip()]
    elif isinstance(meta.get("key_lessons"), list):
        key_takeaways = [str(x).strip() for x in meta["key_lessons"] if str(x).strip()]

    actionable_steps: List[str] = []
    if study and isinstance(study.actionable_steps, list) and study.actionable_steps:
        actionable_steps = [str(x).strip() for x in study.actionable_steps if str(x).strip()]

    module_3_deliverables = (
        {}
        if is_locked
        else parse_module3_deliverables(
            practical_text=raw_mod3,
            title=item.title,
            big_idea=str(big_idea),
            reusable_big_idea=mod3_intel["reusable_big_idea"],
            unique_mechanism=str(meta.get("unique_mechanism") or framework_name),
            hook_variations=mod3_intel["hook_variations"],
            framework_stages=framework_stages,
            key_takeaways=key_takeaways,
            actionable_steps=actionable_steps,
        )
    )
    final_hooks = (
        module_3_deliverables.get("five_hooks", {}).get("items")
        or mod3_intel["hook_variations"]
    )

    target_niches: List[str] = []
    if study and isinstance(study.target_niches, list) and study.target_niches:
        target_niches = [str(x).strip() for x in study.target_niches if str(x).strip()]
    elif isinstance(meta.get("target_niches"), list):
        target_niches = [str(x).strip() for x in meta["target_niches"] if str(x).strip()]

    study_number = study_meta.get("study_number") or (study.id if study else None)
    letter_number = study_meta.get("letter_number") or meta.get("letter_number")
    original_author = (
        item.original_author
        or study_meta.get("author")
        or meta.get("author")
        or meta.get("original_author")
        or "Acervo Clássico Marco Zero"
    )
    source_file = (
        study_meta.get("source_pdf")
        or study_meta.get("original_file")
        or study_meta.get("source_file")
        or meta.get("source_file")
        or ""
    )
    original_product = (
        study_meta.get("original_product")
        or meta.get("product_name")
        or meta.get("product_type")
        or "Carta de Vendas Clássica"
    )

    if is_locked:
        if access_mode == "limited":
            lock_notice = (
                "[ACERVO INTEGRAL EXCLUSIVO DA CONSULTORIA ANUAL]\n\n"
                f"Sua Assinatura inclui acesso integral às {limited_quota} cartas essenciais do Swipe File. "
                "O dossiê completo em 3 Módulos de todo o Swipe File é exclusivo do Pacote Anual de Consultoria Marco Zero."
            )
            preview = raw_mod1[:160] + ("..." if len(raw_mod1) > 160 else "") + " [Exclusivo Consultoria Anual]"
        else:
            lock_notice = (
                "[CONTEÚDO BLOQUEADO NO TESTE GRATUITO]\n\n"
                "Este dossiê em 3 Módulos do Swipe File está disponível nos planos ativos do Marco Zero."
            )
            preview = raw_mod1[:160] + ("..." if len(raw_mod1) > 160 else "") + " [Restrito no Trial]"
        mod1_out = lock_notice
        mod2_out = lock_notice
        mod3_out = lock_notice
    else:
        preview = raw_mod1[:280] + ("..." if len(raw_mod1) > 280 else "")
        mod1_out = raw_mod1
        mod2_out = raw_mod2
        mod3_out = raw_mod3

    enriched_meta = {
        **meta,
        "study_id": study.id if study else meta.get("study_id"),
        "study_title": study.title if study else meta.get("study_title"),
        "study_number": study_number,
        "letter_number": letter_number,
        "author": original_author,
        "source_file": source_file,
        "original_product": original_product,
        "framework": framework_name,
        "big_idea": str(big_idea),
        "reusable_big_idea": mod3_intel["reusable_big_idea"],
        "hook": primary_hook,
        "hook_variations": final_hooks,
        "key_lessons": key_takeaways,
        "actionable_steps": actionable_steps,
        "target_niches": target_niches,
        "framework_stages": framework_stages,
        "module_3_deliverables": module_3_deliverables,
    }

    return {
        "id": item.id,
        "study_id": study.id if study else None,
        "study_title": (study.title if study else None) or f"Dossiê: {item.title}",
        "study_number": study_number,
        "letter_number": letter_number,
        "has_curated_study": study is not None or bool(raw_mod2),
        "title": item.title,
        "category": item.category or "Hall da Fama",
        "item_type": item.item_type or "letter",
        "description": item.description or str(big_idea),
        "original_author": original_author,
        "original_product": original_product,
        "source_file": source_file,
        "niche": meta.get("niche") or (target_niches[0] if target_niches else "Negócios & Copywriting"),
        "product_type": meta.get("product_type") or original_product,
        "offer_type": meta.get("offer_type") or "Resposta Direta & Aquisição",
        "awareness_level": meta.get("awareness_level") or "Problem Aware / Solution Aware",
        "framework": framework_name,
        "primary_emotion": meta.get("primary_emotion") or "Ambição & Clareza Estratégica",
        "big_idea": str(big_idea),
        "reusable_big_idea": mod3_intel["reusable_big_idea"],
        "hook": primary_hook,
        "hook_variations": final_hooks,
        "unique_mechanism": meta.get("unique_mechanism") or framework_name,
        "unique_mechanism_type": meta.get("unique_mechanism_type") or "Desmistificação Tática",
        "big_idea_type": meta.get("big_idea_type") or "Oportunidade Oculta",
        "preview_text": preview,
        "full_text": mod1_out,
        "commented_study": mod2_out,
        "practical_implementation": mod3_out,
        "module_1_letter": mod1_out,
        "module_2_debriefing": mod2_out,
        "module_3_application": mod3_out,
        "module_3_deliverables": module_3_deliverables,
        "framework_breakdown": raw_fb if not is_locked else {},
        "framework_stages": framework_stages if not is_locked else [],
        "actionable_steps": actionable_steps if not is_locked else [],
        "key_takeaways": key_takeaways,
        "target_niches": target_niches,
        "is_locked": is_locked,
        "tags": item.tags or [],
        "rights_status": item.rights_status,
        "source_url": item.source_url,
        "metadata": enriched_meta,
        "created_at": item.created_at.isoformat() if item.created_at else None,
    }


def fetch_curated_letters_from_db(db: Session, limit: int = 200) -> List[Dict[str, Any]]:
    """
    Carrega do banco todas as cartas curadas com estudo em 3 Módulos (`LibraryItemStudy`),
    ordenadas pela ordem canônica dos estudos.
    """
    items = (
        db.query(LibraryItem)
        .join(LibraryItemStudy, LibraryItemStudy.library_item_id == LibraryItem.id)
        .options(joinedload(LibraryItem.study))
        .filter(LibraryItem.is_active.is_(True))
        .order_by(LibraryItemStudy.id.asc())
        .limit(limit)
        .all()
    )
    return [serialize_curated_item(it, is_locked=False, access_mode="full") for it in items]
