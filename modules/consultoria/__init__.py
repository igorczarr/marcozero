"""
Módulo de Consultoria Estratégica Marco Zero v2.1.
Gerencia a entrega dos 4 Dossiês (Persona, Branding, Linha Editorial, Copywriting),
o Deck de Apresentação em Slides e a Reunião com Estrategista para o Pacote Anual.
"""
from modules.consultoria.meeting_store import MeetingStore
from modules.consultoria.dossier_engine import ConsultingDossierEngine

__all__ = ["MeetingStore", "ConsultingDossierEngine"]
