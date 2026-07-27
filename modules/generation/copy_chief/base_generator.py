import google.generativeai as genai
from google.generativeai.types import content_types
from sqlalchemy.orm import Session
from config.settings import settings
from modules.generation.copy_chief.master_persona import EightFigureCopywriterPersona

class BaseGenerator:
    """
    Base Abstrata para todos os Geradores Táticos do Copy Chief.
    Gerencia chaves de API, configuração do Gemini e personas base.
    """
    def __init__(self, db_session: Session):
        self.db = db_session
        self.api_key = self._resolve_api_key()
        genai.configure(api_key=self.api_key)

    def _resolve_api_key(self) -> str:
        """Resolve a melhor chave disponível (GEMINI_KEY_COPY -> GEMINI_KEY_CMO)."""
        key = settings.AI.GEMINI_KEY_COPY
        if not key or key == ".":
            key = settings.AI.GEMINI_KEY_CMO
        return key or ""
