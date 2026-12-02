"""
MARCO ZERO - Cofre de Prova Social por Objeção (Fase 3 · LGPD-Compliant).

Fundamentação:
- Spiegel Research Center (Northwestern) & Nielsen Global Trust: provas reais reduzem
  incerteza percebida e multiplicam intenção de compra em serviços de maior ticket.
- LGPD: somente provas com `lgpd_consent` em {"autorizado_escrito", "anonimizado"}
  são elegíveis para injeção automática nos roteiros do Estúdio de Conteúdo.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_VAULT_DIR = os.path.join(BASE_DIR, "data", "proof_vault")

OBJECTION_CATALOG = {
    "preco": "Preço / Investimento ('está caro')",
    "tempo": "Falta de Tempo ('não tenho tempo para executar')",
    "confianca": "Confiança / Credibilidade ('como sei que funciona?')",
    "funciona_para_mim": "Adequação ('funciona para o meu nicho/porte?')",
    "ja_tentei_antes": "Trauma Anterior ('já tentei agência/curso e não deu certo')",
}

ALLOWED_CONSENTS = {"autorizado_escrito", "anonimizado", "pendente"}
PUBLISHABLE_CONSENTS = {"autorizado_escrito", "anonimizado"}


def _norm(text: str) -> str:
    s = unicodedata.normalize("NFKD", (text or "").lower())
    s = s.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9\s]+", " ", s).strip()


class ProofVaultStore:
    """Persistência atômica por tenant do Cofre de Prova Social por Objeção."""

    def __init__(self, vault_dir: Optional[str] = None):
        self.vault_dir = vault_dir or DEFAULT_VAULT_DIR
        os.makedirs(self.vault_dir, exist_ok=True)

    def _path(self, tenant_id: int) -> str:
        return os.path.join(self.vault_dir, f"tenant_{tenant_id}.json")

    def _load(self, tenant_id: int) -> List[Dict[str, Any]]:
        path = self._path(tenant_id)
        if not os.path.exists(path):
            return []
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save(self, tenant_id: int, items: List[Dict[str, Any]]) -> None:
        path = self._path(tenant_id)
        tmp = f"{path}.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(items, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, path)

    def list_proofs(
        self,
        tenant_id: int,
        objection_tag: Optional[str] = None,
        only_publishable: bool = False,
    ) -> List[Dict[str, Any]]:
        items = self._load(tenant_id)
        if objection_tag:
            tag_n = objection_tag.strip().lower()
            items = [i for i in items if (i.get("objection_tag") or "").lower() == tag_n]
        if only_publishable:
            items = [i for i in items if i.get("lgpd_consent") in PUBLISHABLE_CONSENTS]
        return items

    def add_proof(
        self,
        tenant_id: int,
        title: str,
        quote: str,
        objection_tag: str = "confianca",
        client_context: str = "",
        result_metric: str = "",
        proof_format: str = "depoimento",
        lgpd_consent: str = "anonimizado",
        source_url: str = "",
    ) -> Dict[str, Any]:
        consent = lgpd_consent if lgpd_consent in ALLOWED_CONSENTS else "pendente"
        tag = objection_tag if objection_tag in OBJECTION_CATALOG else "confianca"
        now = datetime.now(timezone.utc).isoformat()

        entry = {
            "id": f"prf_{uuid.uuid4().hex[:10]}",
            "tenant_id": tenant_id,
            "title": title.strip(),
            "quote": quote.strip(),
            "objection_tag": tag,
            "objection_label": OBJECTION_CATALOG[tag],
            "client_context": client_context.strip() or "Cliente verificado",
            "result_metric": result_metric.strip(),
            "proof_format": proof_format.strip() or "depoimento",
            "lgpd_consent": consent,
            "publishable": consent in PUBLISHABLE_CONSENTS,
            "source_url": source_url.strip(),
            "usage_count": 0,
            "created_at": now,
            "updated_at": now,
        }

        items = self._load(tenant_id)
        items.insert(0, entry)
        self._save(tenant_id, items)
        return entry

    def update_proof(
        self,
        tenant_id: int,
        proof_id: str,
        updates: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        items = self._load(tenant_id)
        updated: Optional[Dict[str, Any]] = None
        for item in items:
            if item.get("id") == proof_id:
                for key in ("title", "quote", "client_context", "result_metric", "proof_format", "source_url"):
                    if key in updates and updates[key] is not None:
                        item[key] = str(updates[key]).strip()
                if "objection_tag" in updates and updates["objection_tag"] in OBJECTION_CATALOG:
                    item["objection_tag"] = updates["objection_tag"]
                    item["objection_label"] = OBJECTION_CATALOG[updates["objection_tag"]]
                if "lgpd_consent" in updates and updates["lgpd_consent"] in ALLOWED_CONSENTS:
                    item["lgpd_consent"] = updates["lgpd_consent"]
                    item["publishable"] = updates["lgpd_consent"] in PUBLISHABLE_CONSENTS
                item["updated_at"] = datetime.now(timezone.utc).isoformat()
                updated = item
                break
        if updated is not None:
            self._save(tenant_id, items)
        return updated

    def delete_proof(self, tenant_id: int, proof_id: str) -> bool:
        items = self._load(tenant_id)
        new_items = [i for i in items if i.get("id") != proof_id]
        if len(new_items) == len(items):
            return False
        self._save(tenant_id, new_items)
        return True

    def match_proof_for_context(
        self,
        tenant_id: int,
        text_hint: str = "",
        objection_tag: Optional[str] = None,
        increment_usage: bool = False,
    ) -> Optional[Dict[str, Any]]:
        """
        Seleciona a prova social AUTORIZADA (LGPD) mais aderente à objeção/dor da peça.
        Provas com lgpd_consent == 'pendente' nunca são retornadas aqui.
        """
        publishable = self.list_proofs(tenant_id, only_publishable=True)
        if not publishable:
            return None

        hint_norm = _norm(text_hint)
        inferred_tag = objection_tag
        if not inferred_tag:
            if any(w in hint_norm for w in ("caro", "preco", "valor", "desconto", "investimento", "orcamento")):
                inferred_tag = "preco"
            elif any(w in hint_norm for w in ("tempo", "corrido", "ocupado", "rotina", "horas")):
                inferred_tag = "tempo"
            elif any(w in hint_norm for w in ("agencia", "tentei", "curso", "social media", "frustracao")):
                inferred_tag = "ja_tentei_antes"
            elif any(w in hint_norm for w in ("nicho", "porte", "serve", "funciona para")):
                inferred_tag = "funciona_para_mim"

        best: Optional[Dict[str, Any]] = None
        best_score = -1.0
        hint_tokens = {t for t in hint_norm.split() if len(t) >= 4}

        for item in publishable:
            score = 0.0
            if inferred_tag and item.get("objection_tag") == inferred_tag:
                score += 6.0
            hay_tokens = {t for t in _norm(f"{item.get('title','')} {item.get('quote','')}").split() if len(t) >= 4}
            score += float(len(hint_tokens & hay_tokens) * 2.0)
            if item.get("result_metric"):
                score += 1.5
            if score > best_score:
                best_score = score
                best = item

        if best and increment_usage:
            all_items = self._load(tenant_id)
            for it in all_items:
                if it.get("id") == best.get("id"):
                    it["usage_count"] = int(it.get("usage_count", 0)) + 1
                    best = dict(it)
                    break
            self._save(tenant_id, all_items)

        return best

    def coverage_summary(self, tenant_id: int) -> Dict[str, Any]:
        """Mostra cobertura de provas autorizadas por objeção para guiar coleta do cliente."""
        all_items = self._load(tenant_id)
        by_objection = {}
        for key, label in OBJECTION_CATALOG.items():
            total = sum(1 for i in all_items if i.get("objection_tag") == key)
            pub = sum(
                1 for i in all_items
                if i.get("objection_tag") == key and i.get("lgpd_consent") in PUBLISHABLE_CONSENTS
            )
            by_objection[key] = {"label": label, "total": total, "publishable": pub}
        return {
            "total_proofs": len(all_items),
            "publishable_proofs": sum(1 for i in all_items if i.get("lgpd_consent") in PUBLISHABLE_CONSENTS),
            "pending_consent": sum(1 for i in all_items if i.get("lgpd_consent") == "pendente"),
            "by_objection": by_objection,
        }
