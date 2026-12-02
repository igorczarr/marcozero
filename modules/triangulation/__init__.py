"""
MARCO ZERO - Motor de Triangulação Autoral (Fase 2).

Une os 3 ativos proprietários do Marco Zero:
1. Estudo de Persona por Evidência Real (VoC)
2. Radar Vivo Verificável (zero dados sintéticos)
3. Swipe File Proprietário (526+ estruturas clássicas)
+ Avaliador STEPPS (Jonah Berger) + Memória de Voz (Style Memory / Delta de Edição).
"""
from modules.triangulation.engine import TriangulationEngine, generate_triangulated_piece
from modules.triangulation.stepps_evaluator import evaluate_stepps_and_slop
from modules.triangulation.style_memory import StyleMemoryStore
from modules.triangulation.swipe_indexer import SwipeBlueprintIndexer

__all__ = [
    "TriangulationEngine",
    "generate_triangulated_piece",
    "evaluate_stepps_and_slop",
    "StyleMemoryStore",
    "SwipeBlueprintIndexer",
]
