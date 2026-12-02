"""
MARCO ZERO - Avaliador Científico STEPPS (Jonah Berger) & Guardrail Anti-AI-Slop (Fase 2).

Fundamentação:
- Jonah Berger, *Contagious* (2013) e Berger & Milkman (2012, *Journal of Marketing Research*).
- Avalia cada peça em 6 vetores (0–100):
  1. Social Currency (Moeda Social)
  2. Triggers (Gatilhos de Rotina / Contexto)
  3. Emotion (Ativação Emocional)
  4. Public (Visibilidade / Comportamento Observável)
  5. Practical Value (Valor Prático / Acionabilidade)
  6. Stories (Narrativa / Contraste / Vivência)
- Penaliza explicitamente clichês sintéticos de IA ("AI Slop") e verifica presença de
  espaços de assinatura autoral (`[SEU TOQUE AUTORAL]` ou exemplo concreto).
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List

AI_SLOP_PHRASES = (
    "no mundo atual",
    "no cenario atual",
    "no mundo cada vez mais",
    "mergulhe fundo",
    "mergulhar fundo",
    "revolucione sua jornada",
    "desbloqueie o potencial",
    "desbloqueie todo o seu",
    "eleve seu nivel",
    "descubra os segredos",
    "neste artigo vamos explorar",
    "em suma",
    "em conclusao",
    "nao e segredo que",
    "voce ja parou para pensar",
    "na era digital de hoje",
    "jornada transformadora",
)

_STEPPS_LEXICONS = {
    "moeda_social": (
        "contraintuitivo", "mito", "erro", "ninguem conta", "bastidor", "metodo",
        "mecanismo", "pesquisa", "estudo", "doi", "evidencia", "comparacao", "diferenca",
        "referencia", "autoridade", "padrao", "dado", "verdade",
    ),
    "gatilhos": (
        "toda semana", "segunda", "reuniao", "cliente", "orcamento", "proposta",
        "whatsapp", "direct", "dm", "feed", "perfil", "atendimento", "quando voce",
        "antes de", "na hora de", "dia a dia",
    ),
    "emocao": (
        "frustracao", "medo", "cansado", "perde", "custa caro", "invisivel", "orgulho",
        "liberdade", "clareza", "virada", "choque", "alerta", "injusto", "respeito",
        "confianca", "decisao", "coragem",
    ),
    "publico": (
        "comente", "salve", "envie", "compartilhe", "mostre", "print", "estudo de caso",
        "movimento", "tribo", "comunidade", "juntos", "nosso", "palavra", "direct",
    ),
    "valor_pratico": (
        "passo", "1.", "2.", "3.", "slide", "roteiro", "estrutura", "checklist",
        "como fazer", "regra", "exercicio", "diagnostico", "pratica", "aplique",
        "cta", "script", "exemplo",
    ),
    "historias": (
        "dois", "cliente", "semana passada", "caso real", "historia", "antes", "depois",
        "aconteceu", "conversa", "bastidor", "toque autoral", "experiencia", "cenario",
    ),
}


def _norm(text: str) -> str:
    s = unicodedata.normalize("NFKD", (text or "").lower())
    s = s.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s).strip()


def evaluate_stepps_and_slop(
    hook: str,
    body: str,
    cta: str = "",
    has_persona_evidence: bool = False,
    has_radar_signal: bool = False,
) -> Dict[str, Any]:
    """
    Avalia deterministicamente uma peça quanto a STEPPS (Jonah Berger),
    presença de espaço para a identidade do nicho (método 50/50) e ausência de clichês de IA.
    """
    full_text = f"{hook}\n{body}\n{cta}".strip()
    norm_text = _norm(full_text)
    words = norm_text.split()
    word_count = len(words)

    # 1. Detector Anti-AI-Slop
    slop_flags = [phrase for phrase in AI_SLOP_PHRASES if phrase in norm_text]

    # 2. Pontuação dos 6 vetores STEPPS
    breakdown_scores: Dict[str, int] = {}
    for axis, terms in _STEPPS_LEXICONS.items():
        hits = sum(1 for t in terms if t in norm_text)
        # Base 52 + ganho progressivo por evidência textual
        base = 52 + min(42, hits * 9)
        if axis == "moeda_social" and (has_persona_evidence or has_radar_signal):
            base += 6
        if axis == "valor_pratico" and word_count >= 60:
            base += 4
        if axis == "publico" and cta and len(cta.strip()) >= 15:
            base += 6
        if axis == "historias" and "[seu toque autoral" in norm_text:
            base += 8
        breakdown_scores[axis] = max(25, min(99, base - len(slop_flags) * 6))

    # 3. Qualidade do gancho (primeiros 2 segundos)
    hook_clean = (hook or "").strip()
    hook_ok = 20 <= len(hook_clean) <= 220
    has_author_slot = "[seu toque autoral" in norm_text or "[preencher" in norm_text

    raw_avg = sum(breakdown_scores.values()) / len(breakdown_scores)
    penalty = len(slop_flags) * 8 + (0 if hook_ok else 6) + (0 if has_author_slot else 4)
    overall = max(20, min(98, int(round(raw_avg - penalty))))

    suggestions: List[str] = []
    if slop_flags:
        suggestions.append(
            f"Remova clichês sintéticos detectados: {', '.join(slop_flags[:3])}."
        )
    if not hook_ok:
        suggestions.append(
            "Ajuste o gancho para 1 frase direta e provocativa (entre 20 e 220 caracteres)."
        )
    if not has_author_slot:
        suggestions.append(
            "Inclua ao menos 1 marcador [SEU TOQUE AUTORAL] para o especialista inserir um caso ou vivência real."
        )
    if breakdown_scores["publico"] < 75:
        suggestions.append(
            "Reduza a fricção do CTA (Modelo Fogg): peça uma palavra-chave nos comentários para abrir conversa no DM."
        )
    if breakdown_scores["moeda_social"] < 75:
        suggestions.append(
            "Traga uma citação literal da Persona ou dado verificável do Radar Vivo para elevar a moeda social."
        )

    labels = {
        "moeda_social": "Moeda Social",
        "gatilhos": "Gatilhos",
        "emocao": "Emoção / Ativação",
        "publico": "Visibilidade / CTA",
        "valor_pratico": "Valor Prático",
        "historias": "Narrativa / Autoria",
    }

    return {
        "score": overall,
        "passed_quality_gate": overall >= 80 and len(slop_flags) == 0,
        "has_author_slot": has_author_slot,
        "ai_slop_flags": slop_flags,
        "word_count": word_count,
        "breakdown": [
            {"id": k, "label": labels[k], "value": v}
            for k, v in breakdown_scores.items()
        ],
        "rewrite_suggestions": suggestions,
    }
