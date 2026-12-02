"""
MARCO ZERO - Estúdio de Roteiros (integra Central de Oportunidades + dados do cliente + Swipe File).

Fluxo:
    1. build_client_context  -> o que o sistema SABE do cliente (tenant, brand equity, dossiê, briefing local).
    2. select_swipe_references -> peças do Swipe File mais úteis para o sinal escolhido (por nicho, tema e objetivo).
    3. generate_script -> Gemini escreve o roteiro usando SOMENTE esses insumos.

Integridade: o prompt proíbe inventar números, depoimentos ou resultados. Quando faltar dado do cliente,
o roteiro deve usar marcadores [PREENCHER: ...] em vez de fabricar prova.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

from modules.radar.feeds import _cached, _norm, tokens_of

load_dotenv()

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
GEMINI_MODELS = [m for m in (os.getenv("GEMINI_MODEL"), "gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash",
                                   "gemini-3.5-flash", "gemini-3.1-flash-lite") if m]
SWIPE_PATH = Path(__file__).resolve().parents[2] / "frontend" / "public" / "data" / "swipefile_catalog.json"

# Quais ganchos/frameworks do Swipe File combinam com cada objetivo de conteúdo.
PILLAR_AFFINITY = {
    "seguidores": ["curiosidade", "dado", "pergunta", "segredo"],
    "engajamento": ["pergunta", "historia", "identificacao"],
    "autoridade": ["dado", "estatistic", "estudo", "autoridade"],
    "narrativa": ["noticia", "alerta", "urgencia", "inimigo"],
    "viral": ["curiosidade", "choque", "segredo", "contraintuitivo"],
    "modelagem": ["sucesso", "mecanismo", "grande_ideia", "historia", "autoridade"],
}


# ----------------------------------------------------------------------------- contexto do cliente
def _clip(v: Any, n: int = 600) -> Any:
    if isinstance(v, str):
        return v[:n]
    if isinstance(v, (list, tuple)):
        return [_clip(x, 200) for x in v[:8]]
    if isinstance(v, dict):
        return {k: _clip(x, 300) for k, x in list(v.items())[:12]}
    return v


def build_client_context(db, tenant, hint: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Reúne tudo o que se sabe do cliente. Campos vazios são omitidos (nada é inventado)."""
    ctx: Dict[str, Any] = {
        "marca": tenant.name,
        "nicho": tenant.niche,
        "palavras_chave": tenant.keywords,
        "falsa_crenca_do_mercado": tenant.falsa_crenca,
        "maior_medo_do_publico": tenant.maior_medo,
        "transformacao_prometida": tenant.transformacao_desejada,
        "concorrentes": tenant.competitors,
        "tags_estrategicas": tenant.strategic_tags,
    }
    try:
        be = tenant.brand_equity
        if be:
            ctx["posicionamento"] = {
                "medo_sombra": be.shadow_fear, "rival_mimetico": be.mimetic_rival,
                "mediador": be.mimetic_mediator, "vocabulario_tribal": be.lexicon_tribal,
                "palavras_proibidas": be.lexicon_taboo, "visao_da_categoria": be.category_pov,
            }
    except Exception:
        pass
    try:
        bd = tenant.brand_dossier
        if bd:
            ctx["dossie"] = {"persona": bd.persona_profile, "marca_culto": bd.cult_branding,
                             "errc": bd.errc_matrix, "funil": bd.funnel_strategy}
    except Exception:
        pass
    # Briefing preenchido no front (marco_zero_business_profile_v2 / estudo) quando enviado.
    if hint:
        ctx["briefing_do_cliente"] = hint
    return {k: _clip(v) for k, v in ctx.items() if v not in (None, "", [], {})}


# ----------------------------------------------------------------------------- swipe file
def _load_swipe() -> List[Dict[str, Any]]:
    def load():
        return json.loads(SWIPE_PATH.read_text(encoding="utf-8"))
    try:
        data, _ = _cached("swipe:catalog", load, ttl=3600)
        return data
    except Exception:
        return []


def select_swipe_references(item: Dict[str, Any], niche: str, k: int = 3) -> List[Dict[str, Any]]:
    """Ranking simples e explicável: nicho + sobreposição de termos + afinidade com o objetivo."""
    catalog = _load_swipe()
    if not catalog:
        return []
    query = tokens_of(" ".join([item.get("title", ""), niche or "", " ".join(item.get("matched_terms", []))]))
    niche_n = _norm(niche or "")
    prefs = PILLAR_AFFINITY.get(item.get("pillar", ""), [])
    scored = []
    for s in catalog:
        hay = " ".join([s.get("title", ""), s.get("big_idea", "") or "", s.get("unique_mechanism", "") or "",
                        " ".join(s.get("tags", []) or [])])
        overlap = len(query & tokens_of(hay))
        score = overlap * 3
        sn = _norm(s.get("niche", "") or "")
        if sn and niche_n and (sn[:5] in niche_n or niche_n[:5] in sn):
            score += 4
        ht = _norm(s.get("hook_type", "") or "")
        if any(p in ht for p in prefs):
            score += 2
        if s.get("estimated_revenue_tier"):
            try:
                score += min(int(s["estimated_revenue_tier"]), 10) / 10
            except Exception:
                pass
        scored.append((score, s))
    scored.sort(key=lambda x: x[0], reverse=True)
    out = []
    for score, s in scored[:k]:
        text = re.sub(r"\s+", " ", s.get("full_text", "") or "")[:700]
        out.append({
            "titulo": s.get("title"), "nicho": s.get("niche"), "framework": s.get("framework"),
            "tipo_de_gancho": s.get("hook_type"), "grande_ideia": s.get("big_idea"),
            "mecanismo_unico": s.get("unique_mechanism"), "emocao": s.get("primary_emotion"),
            "gatilhos": s.get("psychological_triggers"), "licoes": (s.get("key_lessons") or [])[:3],
            "trecho_de_abertura": text,
        })
    return out


# ----------------------------------------------------------------------------- Gemini
SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "tese": {"type": "STRING"},
        "inimigo_comum": {"type": "STRING"},
        "formato_recomendado": {"type": "STRING"},
        "por_que_este_formato": {"type": "STRING"},
        "gancho": {"type": "STRING"},
        "ganchos_alternativos": {"type": "ARRAY", "items": {"type": "STRING"}},
        "roteiro": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "etapa": {"type": "STRING"}, "texto": {"type": "STRING"}, "direcao_visual": {"type": "STRING"}},
            "required": ["etapa", "texto"]}},
        "legenda": {"type": "STRING"},
        "chamada_para_acao": {"type": "STRING"},
        "referencias_do_swipe": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "titulo": {"type": "STRING"}, "como_foi_usada": {"type": "STRING"}}}},
        "lacunas_de_dados": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["tese", "formato_recomendado", "gancho", "roteiro", "legenda", "chamada_para_acao"],
}

SYSTEM = (
    "Você é o diretor de narrativa do Marco Zero: um estrategista de comunicação política e de marca. "
    "Escreve em português do Brasil, em primeira pessoa do cliente, com a estrutura de campanha eleitoral de alto alcance: "
    "GANCHO (verdade incômoda) -> INIMIGO COMUM (tensão e identificação) -> PROVA -> VIRADA (tese autoral) -> VISÃO (futuro) -> CHAMADO. "
    "Regras inegociáveis: (1) use APENAS os dados fornecidos (sinal, cliente, swipe file); "
    "(2) NUNCA invente estatísticas, depoimentos, clientes, preços ou resultados — se faltar, escreva [PREENCHER: o que falta] e liste em lacunas_de_dados; "
    "(3) use o vocabulário tribal do cliente e evite suas palavras proibidas; "
    "(4) inspire-se na ESTRUTURA e no mecanismo das referências do swipe file, nunca copie o texto; "
    "(5) nada de promessa de viralização ou de ganho garantido; "
    "(6) escolha o formato (Reel, Carrossel, Story ou Feed) mais adequado ao objetivo e ao sinal e justifique."
)


def _call_gemini(prompt: str) -> Dict[str, Any]:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY não configurada.")
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.8, "responseMimeType": "application/json",
                             "responseSchema": SCHEMA},
    }
    last = "sem resposta"
    for model in GEMINI_MODELS:  # sobrecarga é transitória: cai rápido para o próximo modelo
        try:
            r = requests.post(f"{GEMINI_BASE}/{model}:generateContent", json=body,
                              headers={"x-goog-api-key": key}, timeout=40)
        except requests.RequestException as exc:
            last = f"{model}: {type(exc).__name__}"
            continue
        if r.ok:
            try:
                parts = r.json()["candidates"][0]["content"]["parts"]
                data = json.loads("".join(p.get("text", "") for p in parts))
                data["_model"] = model
                return data
            except Exception:
                last = f"{model}: resposta inválida"
                continue
        last = f"{model}: HTTP {r.status_code}"
    raise RuntimeError(f"Gemini indisponível ({last}).")


def generate_script(item: Dict[str, Any], client: Dict[str, Any], swipe: List[Dict[str, Any]]) -> Dict[str, Any]:
    signal = {k: item.get(k) for k in ("title", "pillar", "kind", "format", "analytics", "matched_terms")}
    signal["fonte"] = (item.get("source") or {}).get("name")
    signal["conexao_com_negocio"] = (item.get("detail") or {}).get("business_link")
    prompt = (
        "## SINAL (dado real capturado agora)\n" + json.dumps(signal, ensure_ascii=False, indent=1) +
        "\n\n## DADOS DO CLIENTE\n" + json.dumps(client, ensure_ascii=False, indent=1) +
        "\n\n## REFERÊNCIAS DO SWIPE FILE (use a lógica, não o texto)\n" + json.dumps(swipe, ensure_ascii=False, indent=1) +
        "\n\nObjetivo do conteúdo: " + str(item.get("pillar")) +
        ". Produza o roteiro completo, pronto para gravar/diagramar."
    )
    out = _call_gemini(prompt)
    out["modelo"] = out.pop("_model", None)
    out["insumos"] = {"campos_do_cliente": sorted(client.keys()), "referencias_do_swipe": [s["titulo"] for s in swipe]}
    return out
