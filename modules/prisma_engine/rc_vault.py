"""Cofre criptografado AES-256-GCM para snapshots brutos (rc_source_snapshots) com trilha de auditoria."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

_SCHEME = "rc-vault://"
_DEFAULT_VAULT_DIR = Path(__file__).resolve().parents[2] / "storage" / "rc_vault"
_SAFE_REL_RE = re.compile(r"^t\d+/p\d+/[a-f0-9]{64}\.bin$")


def _resolve_vault_root(vault_root: Optional[Path] = None) -> Path:
    if vault_root is not None:
        return Path(vault_root)
    env_dir = os.getenv("PRISMA_VAULT_DIR", "").strip()
    return Path(env_dir) if env_dir else _DEFAULT_VAULT_DIR


def _derive_aes256_key(vault_key: Optional[str] = None) -> bytes:
    raw = (vault_key if vault_key is not None else os.getenv("PRISMA_VAULT_KEY", "")).strip()
    if not raw:
        raise RuntimeError("PRISMA_VAULT_KEY_MISSING: defina PRISMA_VAULT_KEY para criptografar snapshots brutos.")
    return hashlib.sha256(raw.encode("utf-8")).digest()


def _append_audit(root: Path, *, action: str, artifact_uri: str, actor_id: str, extra: Optional[dict] = None) -> None:
    root.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "artifact_uri": artifact_uri,
        "actor_id": str(actor_id or "system")[:80],
    }
    if extra:
        entry.update(extra)
    with (root / "_audit_log.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _resolve_artifact_path(root: Path, artifact_uri: str) -> Path:
    if not str(artifact_uri or "").startswith(_SCHEME):
        raise ValueError("INVALID_ARTIFACT_URI: esquema deve ser rc-vault://")
    rel = str(artifact_uri)[len(_SCHEME):]
    if ".." in rel or not _SAFE_REL_RE.match(rel):
        raise ValueError("INVALID_ARTIFACT_URI: caminho de snapshot invalido ou inseguro.")
    target = (root / rel).resolve()
    root_resolved = root.resolve()
    if root_resolved not in target.parents:
        raise ValueError("INVALID_ARTIFACT_URI: tentativa de path traversal detectada.")
    return target


def write_snapshot_artifact(
    raw_bytes: bytes,
    *,
    tenant_id: int,
    project_id: int,
    content_sha256: str,
    actor_id: str = "system",
    vault_root: Optional[Path] = None,
    vault_key: Optional[str] = None,
) -> str:
    """Criptografa bytes brutos com AES-256-GCM e grava no cofre privado auditado."""
    if not re.match(r"^[a-f0-9]{64}$", str(content_sha256 or "").lower()):
        raise ValueError("INVALID_CONTENT_SHA256")
    key = _derive_aes256_key(vault_key)
    root = _resolve_vault_root(vault_root)
    rel = f"t{int(tenant_id)}/p{int(project_id)}/{content_sha256.lower()}.bin"
    artifact_uri = f"{_SCHEME}{rel}"
    target = _resolve_artifact_path(root, artifact_uri)
    target.parent.mkdir(parents=True, exist_ok=True)
    nonce = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(nonce, raw_bytes, artifact_uri.encode("utf-8"))
    target.write_bytes(nonce + ciphertext)
    _append_audit(root, action="write", artifact_uri=artifact_uri, actor_id=actor_id, extra={"byte_len": len(raw_bytes)})
    return artifact_uri


def read_snapshot_artifact(
    artifact_uri: str,
    *,
    actor_id: str,
    purpose: str,
    vault_root: Optional[Path] = None,
    vault_key: Optional[str] = None,
) -> bytes:
    """Le e descriptografa artefato bruto do cofre registrando finalidade em trilha auditavel."""
    key = _derive_aes256_key(vault_key)
    root = _resolve_vault_root(vault_root)
    target = _resolve_artifact_path(root, artifact_uri)
    blob = target.read_bytes()
    if len(blob) < 13:
        raise ValueError("CORRUPT_VAULT_ARTIFACT")
    plaintext = AESGCM(key).decrypt(blob[:12], blob[12:], artifact_uri.encode("utf-8"))
    _append_audit(root, action="read", artifact_uri=artifact_uri, actor_id=actor_id, extra={"purpose": str(purpose)[:120]})
    return plaintext


def erase_snapshot_artifact(
    artifact_uri: Optional[str],
    *,
    actor_id: str,
    reason: str = "lgpd_revocation",
    vault_root: Optional[Path] = None,
) -> bool:
    """Sobrescreve e apaga fisicamente o artefato bruto no cofre (eliminacao LGPD)."""
    if not artifact_uri:
        return False
    root = _resolve_vault_root(vault_root)
    target = _resolve_artifact_path(root, artifact_uri)
    existed = target.exists()
    if existed:
        size = target.stat().st_size
        target.write_bytes(b"\x00" * size)
        target.unlink()
    _append_audit(root, action="erase", artifact_uri=artifact_uri, actor_id=actor_id, extra={"reason": str(reason)[:120], "existed": existed})
    return existed
