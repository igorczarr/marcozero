"""
Hierarquia Central de Exceções Customizadas do Orion Social Suite.
"""

class OrionError(Exception):
    """Exceção base para todas as falhas no ecossistema Orion."""
    def __init__(self, message: str = "Ocorreu um erro interno no Orion.", code: str = "INTERNAL_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)

class APIError(OrionError):
    """Falha em requisições de API externa (OpenAI, Gemini, Apify, etc)."""
    def __init__(self, message: str = "Erro na comunicação com API externa.", service: str = "unknown"):
        self.service = service
        super().__init__(message=f"[{service}] {message}", code="EXTERNAL_API_ERROR")

class ScrapingError(OrionError):
    """Falha durante tarefas de raspagem de dados (Instagram, Web, YouTube)."""
    def __init__(self, message: str = "Falha ao coletar dados.", target: str = "unknown"):
        self.target = target
        super().__init__(message=f"[Scraper: {target}] {message}", code="SCRAPING_ERROR")

class AuthError(OrionError):
    """Falha de autenticação ou permissão (2FA, Token Expirado, RBAC)."""
    def __init__(self, message: str = "Acesso negado ou credencial inválida."):
        super().__init__(message=message, code="AUTH_ERROR")

class DatabaseError(OrionError):
    """Falha em operações de banco de dados ou integridade relacional."""
    def __init__(self, message: str = "Erro de persistência de dados."):
        super().__init__(message=message, code="DATABASE_ERROR")

class LLMError(OrionError):
    """Falha durante síntese, geração ou parsing de respostas de LLMs."""
    def __init__(self, message: str = "Erro na síntese do modelo de inteligência."):
        super().__init__(message=message, code="LLM_GENERATION_ERROR")
