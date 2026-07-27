from typing import List, Dict, Any
import re

class NLPPreFilter:
    """
    Filtro e Analisador Heurístico Prévio (NLP Leve) para triagem de conteúdo.
    """
    
    SPAM_PATTERNS = [
        r'\b(ganhe dinheiro fácil|renda extra|clique no link da bio|chama no dm)\b',
        r'\b(sorteio|seguro de vida|bitcoin gratis)\b'
    ]

    HOOK_TRIGGER_WORDS = [
        "segredo", "descubra", "como", "porque", "pare de", "nunca", "erros",
        "método", "estrategia", "revelado", "verdade", "alerta", "atencao"
    ]

    @classmethod
    def is_spam_or_low_quality(cls, text: str) -> bool:
        """Determina se o texto possui padrões óbvios de spam."""
        if not text or len(text.strip()) < 15:
            return True
            
        lower_text = text.lower()
        for pattern in cls.SPAM_PATTERNS:
            if re.search(pattern, lower_text):
                return True
        return False

    @classmethod
    def calculate_hook_strength(cls, text: str) -> float:
        """Score simples (0.0 a 1.0) avaliando o potencial de engajamento do hook inicial."""
        if not text:
            return 0.0
            
        first_sentence = text.split("\n")[0].lower()
        score = 0.3 # Base
        
        # Presença de palavras gatilho
        for word in cls.HOOK_TRIGGER_WORDS:
            if word in first_sentence:
                score += 0.15
                
        # Presença de números ou perguntas
        if re.search(r'\d+', first_sentence):
            score += 0.15
        if "?" in first_sentence or "!" in first_sentence:
            score += 0.1
            
        return min(round(score, 2), 1.0)

    @classmethod
    def estimate_reading_time(cls, text: str, wpm: int = 200) -> int:
        """Retorna o tempo estimado de leitura em segundos."""
        if not text:
            return 0
        words = len(text.split())
        seconds = int((words / wpm) * 60)
        return max(seconds, 5)
