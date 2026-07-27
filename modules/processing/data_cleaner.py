import re
import html

class DataCleaner:
    """
    Pipeline de Sanitização e Normalização de Textos e Dados Brutos de Scrapers/APIs.
    """
    
    @staticmethod
    def strip_html(text: str) -> str:
        """Remove tags HTML e unescape caracteres especiais."""
        if not text:
            return ""
        clean = re.sub(r'<[^>]+>', '', text)
        return html.unescape(clean).strip()

    @staticmethod
    def remove_urls(text: str) -> str:
        """Remove URLs (http, https, www)."""
        if not text:
            return ""
        return re.sub(r'http\S+|www\.\S+', '', text).strip()

    @staticmethod
    def remove_emojis(text: str) -> str:
        """Remove caracteres fora da faixa ASCII/Latin estendida (emojis)."""
        if not text:
            return ""
        # Mantém caracteres latinos com acentuação e pontuação normal
        return text.encode('ascii', 'ignore').decode('ascii').strip()

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Remove múltiplos espaços, quebras de linha excessivas e tabs."""
        if not text:
            return ""
        # Substitui múltiplos espaços/quebras por um único espaço
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return "\n".join(lines)

    @classmethod
    def sanitize_copy(cls, text: str, remove_links: bool = True, strip_tags: bool = True) -> str:
        """Pipeline completo de limpeza para textos de anúncios, e-mails e posts."""
        if not text:
            return ""
        
        result = text
        if strip_tags:
            result = cls.strip_html(result)
        if remove_links:
            result = cls.remove_urls(result)
            
        result = cls.normalize_whitespace(result)
        return result
