import random
import time
import httpx
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
]

class BaseScraper(ABC):
    """
    Classe Base Abstrata para Scrapers com Resiliência, Rotacionador de Headers e Delay Tático.
    """

    def __init__(self, timeout: int = 15, retries: int = 3):
        self.timeout = timeout
        self.retries = retries

    def get_random_headers(self) -> Dict[str, str]:
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        }

    def fetch_url(self, url: str) -> Optional[str]:
        """Faz a requisição HTTP com retry e rotação de headers."""
        headers = self.get_random_headers()
        
        for attempt in range(self.retries):
            try:
                with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
                    response = client.get(url, headers=headers)
                    if response.status_code == 200:
                        return response.text
                    elif response.status_code == 429:
                        time.sleep(2 * (attempt + 1)) # Backoff simples
            except Exception as e:
                print(f"[BaseScraper] Tentativa {attempt + 1} falhou para {url}: {e}")
                time.sleep(1)
        return None

    @abstractmethod
    def scrape(self, target: str) -> Dict[str, Any]:
        """Método abstrato a ser implementado pelos scrapers filhos."""
        pass
