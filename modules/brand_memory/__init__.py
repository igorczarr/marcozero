"""Pacote Brand Memory Governada (Sprint T2 — Marco Zero 2.0)."""
from modules.brand_memory.governance import (
    CANONICAL_BLOCKS,
    VALID_CONFIDENCE,
    VALID_ORIGINS,
    VALID_STATUSES,
    assert_workspace_permission,
    get_entry_revisions,
    list_entries,
    propose_inferred_entry,
    review_entry,
    serialize_entry,
    upsert_declared_entry,
)
from modules.brand_memory.sufficiency import compute_sufficiency

__all__ = [
    "CANONICAL_BLOCKS",
    "VALID_CONFIDENCE",
    "VALID_ORIGINS",
    "VALID_STATUSES",
    "assert_workspace_permission",
    "compute_sufficiency",
    "get_entry_revisions",
    "list_entries",
    "propose_inferred_entry",
    "review_entry",
    "serialize_entry",
    "upsert_declared_entry",
]
