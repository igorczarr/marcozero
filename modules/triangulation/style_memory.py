"""
MARCO ZERO - Style Memory & Captura de Delta de Edição (Fase 2 — Data Moat por Tenant).

Toda vez que o cliente edita ou aprova uma peça gerada pela IA no Estúdio, o sistema
registra o par `(rascunho_ia -> versao_final_cliente)` e extrai automaticamente:
- Termos que o cliente tende a REMOVER (vocabulário rejeitado)
- Termos/expressões que o cliente tende a ADICIONAR (léxico próprio da voz)
- Exemplos recentes aprovados para injeção em few-shot nas próximas gerações.

Portável entre LLMs (não depende de fine-tuning preso a um único provedor).
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_MEMORY_DIR = os.path.join(BASE_DIR, "data", "style_memory")

_STOPWORDS = {
    "para", "como", "mais", "com", "que", "uma", "por", "dos", "das", "nos", "nas",
    "seu", "sua", "seus", "suas", "voce", "eles", "elas", "isso", "esse", "essa",
    "esta", "este", "aqui", "onde", "quando", "sobre", "entre", "muito", "pode",
    "fazer", "tudo", "cada", "sempre", "apenas", "porque", "pelo", "pela", "nao",
    "sim", "sao", "foi", "ser", "ter", "tem", "slide", "gancho", "cta", "roteiro",
}


def _extract_terms(text: str) -> Counter:
    norm = unicodedata.normalize("NFKD", (text or "").lower())
    norm = norm.encode("ascii", "ignore").decode("ascii")
    words = re.findall(r"[a-z]{4,}", norm)
    return Counter(w for w in words if w not in _STOPWORDS)


class StyleMemoryStore:
    """Persistência atômica por tenant dos pares de edição e perfil de voz aprendido."""

    def __init__(self, memory_dir: Optional[str] = None):
        self.memory_dir = memory_dir or DEFAULT_MEMORY_DIR
        os.makedirs(self.memory_dir, exist_ok=True)

    def _path(self, tenant_id: int) -> str:
        return os.path.join(self.memory_dir, f"tenant_{tenant_id}.json")

    def has_local_state(self, tenant_id: int) -> bool:
        """Indica se já existe arquivo de memória local em disco para o tenant."""
        return os.path.exists(self._path(tenant_id))

    @staticmethod
    def _empty_state(tenant_id: int) -> Dict[str, Any]:
        return {
            "tenant_id": tenant_id,
            "updated_at": None,
            "edits": [],
            "preferred_terms": {},
            "avoided_terms": {},
        }

    def _load(self, tenant_id: int) -> Dict[str, Any]:
        path = self._path(tenant_id)
        if not os.path.exists(path):
            return self._empty_state(tenant_id)
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return self._empty_state(tenant_id)

    def _save(self, tenant_id: int, data: Dict[str, Any]) -> None:
        path = self._path(tenant_id)
        tmp = f"{path}.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, path)

    @staticmethod
    def _apply_edit_delta(
        state: Dict[str, Any],
        piece_id: Optional[Any],
        format_type: str,
        ai_draft: str,
        client_final: str,
        hook_final: str = "",
        recorded_at: Optional[str] = None,
    ) -> bool:
        draft_clean = (ai_draft or "").strip()
        final_clean = (client_final or "").strip()
        if not final_clean:
            return False

        draft_terms = _extract_terms(draft_clean)
        final_terms = _extract_terms(final_clean)

        added = [w for w, _ in (final_terms - draft_terms).most_common(12)]
        removed = [w for w, _ in (draft_terms - final_terms).most_common(12)]

        pref = state.setdefault("preferred_terms", {})
        avoid = state.setdefault("avoided_terms", {})
        for w in added:
            pref[w] = int(pref.get(w, 0)) + 1
        for w in removed:
            avoid[w] = int(avoid.get(w, 0)) + 1

        timestamp = recorded_at or datetime.now(timezone.utc).isoformat()
        record = {
            "piece_id": piece_id,
            "format": format_type,
            "changed": draft_clean != final_clean,
            "recorded_at": timestamp,
            "hook_final": (hook_final or "")[:240],
            "ai_draft_excerpt": draft_clean[:400],
            "client_final_excerpt": final_clean[:600],
            "added_terms": added[:8],
            "removed_terms": removed[:8],
        }

        edits: List[Dict[str, Any]] = state.setdefault("edits", [])
        edits.append(record)
        state["edits"] = edits[-40:]
        state["updated_at"] = timestamp
        return True

    def record_edit_delta(
        self,
        tenant_id: int,
        piece_id: Optional[Any],
        format_type: str,
        ai_draft: str,
        client_final: str,
        hook_final: str = "",
    ) -> Dict[str, Any]:
        """Registra um par de edição e atualiza termos preferidos/evitados do cliente."""
        state = self._load(tenant_id)
        if self._apply_edit_delta(
            state=state,
            piece_id=piece_id,
            format_type=format_type,
            ai_draft=ai_draft,
            client_final=client_final,
            hook_final=hook_final,
        ):
            self._save(tenant_id, state)
        return self.get_profile(tenant_id)

    def rehydrate_from_records(
        self,
        tenant_id: int,
        records: List[Dict[str, Any]],
        force: bool = False,
    ) -> Dict[str, Any]:
        """Reconstrói o cache JSON em disco a partir de registros persistidos no PostgreSQL."""
        if self.has_local_state(tenant_id) and not force:
            return self.get_profile(tenant_id)

        state = self._empty_state(tenant_id)
        applied = False
        for item in records:
            ok = self._apply_edit_delta(
                state=state,
                piece_id=item.get("piece_id"),
                format_type=str(item.get("format_type") or "reels"),
                ai_draft=str(item.get("ai_draft") or ""),
                client_final=str(item.get("client_final") or ""),
                hook_final=str(item.get("hook_final") or ""),
                recorded_at=item.get("recorded_at"),
            )
            applied = applied or ok

        if applied:
            self._save(tenant_id, state)
        return self.get_profile(tenant_id)

    def get_profile(self, tenant_id: int) -> Dict[str, Any]:
        """Retorna resumo acionável da Memória de Voz do tenant para o motor de geração e UI."""
        state = self._load(tenant_id)
        edits = state.get("edits", [])
        pref = state.get("preferred_terms", {})
        avoid = state.get("avoided_terms", {})

        top_preferred = [k for k, _ in sorted(pref.items(), key=lambda x: x[1], reverse=True)[:10]]
        top_avoided = [k for k, _ in sorted(avoid.items(), key=lambda x: x[1], reverse=True)[:10]]
        recent_examples = [
            {
                "format": e.get("format"),
                "hook_final": e.get("hook_final"),
                "excerpt": e.get("client_final_excerpt", "")[:260],
                "recorded_at": e.get("recorded_at"),
            }
            for e in edits[-3:]
            if e.get("client_final_excerpt")
        ]

        return {
            "tenant_id": tenant_id,
            "learned_edits_count": len(edits),
            "preferred_terms": top_preferred,
            "avoided_terms": top_avoided,
            "recent_approved_examples": recent_examples,
            "updated_at": state.get("updated_at"),
            "voice_notes": (
                f"Memória ativa com {len(edits)} edição(ões) real(is) do fundador."
                if edits
                else "Memória inicial pronta: cada edição ou aprovação no Estúdio calibrará sua voz automaticamente."
            ),
        }
