import re
import urllib.parse
from typing import Optional

def clean_social_handle(handle_or_url: str) -> str:
    """Normaliza URLs ou menções de redes sociais para o nome de usuário puro."""
    if not handle_or_url:
        return ""
    
    cleaned = handle_or_url.strip().lower()
    cleaned = re.sub(r'https?://(www\.)?instagram\.com/', '', cleaned)
    cleaned = re.sub(r'https?://(www\.)?x\.com/', '', cleaned)
    cleaned = re.sub(r'https?://(www\.)?twitter\.com/', '', cleaned)
    cleaned = cleaned.replace('@', '').replace('/', '')
    return cleaned.split('?')[0]

def extract_domain_from_url(url: str) -> str:
    """Extrai o domínio principal de uma URL."""
    try:
        parsed = urllib.parse.urlparse(url)
        return parsed.netloc or parsed.path.split('/')[0]
    except Exception:
        return url
