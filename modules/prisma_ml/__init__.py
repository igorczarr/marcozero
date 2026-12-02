"""
MARCO ZERO — Pacote de Machine Learning e Modelagem Quantitativa do PRISMA v3 (`modules/prisma_ml/`).
"""
import database.models  # noqa: F401

from .annotation_tool import export_classifier_dataset, review_annotation, seed_annotations_for_study
from .brand_guard import (
    BrandGuardClassifier,
    build_verifiable_brand_system,
    evaluate_brand_guard,
    project_brand_system_to_legacy_tables,
    sanitize_piece_with_brand_guard,
)
from .clustering_odi import (
    build_voice_bank_and_awareness,
    cluster_subpersonas,
    compute_persona_validation_metrics,
    compute_quantitative_odi,
    estimate_psychometrics_with_ci,
)
from .emotions import (
    analyze_corpus_emotions,
    extract_jtbd_narrative_arcs,
    mine_unspoken_thoughts,
    score_signal_emotions,
)
from .engine import PERSONA_ML_VERSION, PersonaMLEngine
from .lexicon import extract_distinctive_lexicon, extract_status_vocabulary
from .ltr_hooks import HookLTRModel, build_copy_conditioning_matrix, extract_hook_features
from .swipe_profiler import audit_swipe_profiles_sample, build_and_persist_swipe_profiles
from .synthetic_persona import SyntheticPersonaPanel
from .validation_annex import (
    build_annex_h_report,
    compute_krippendorff_alpha,
    compute_saturation_curve,
    evaluate_annotation_agreement,
)
from .flywheel import (
    compute_prisma_integration_kpis,
    get_flywheel_status_summary,
    recalibrate_claims_from_feedback,
    retrain_ltr_and_promote_champion,
    run_flywheel_retraining_cycle,
    sync_swipe_performance_from_telemetry,
)

__all__ = [
    "PERSONA_ML_VERSION",
    "PersonaMLEngine",
    "analyze_corpus_emotions",
    "build_voice_bank_and_awareness",
    "cluster_subpersonas",
    "compute_persona_validation_metrics",
    "compute_quantitative_odi",
    "estimate_psychometrics_with_ci",
    "extract_distinctive_lexicon",
    "extract_jtbd_narrative_arcs",
    "extract_status_vocabulary",
    "mine_unspoken_thoughts",
    "score_signal_emotions",
]
