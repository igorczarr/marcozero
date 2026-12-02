# modules/persona_engine/extractors/base.py
import re
import sys
import time
import random
import unicodedata
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import requests
import httpx
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert as pg_insert

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14.4; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0",
]


class BaseExtractor(ABC):
    """
    Classe base abstrata para todos os extratores de comentários sociais.
    Padroniza:
      - Normalização de dados
      - Limpeza e filtragem de ruído/spam
      - Persistência em lote no banco de dados
      - Rotação de headers e resiliência
    """
    platform: str = "base"

    def __init__(self, timeout: int = 15, max_retries: int = 3):
        self.timeout = timeout
        self.max_retries = max_retries

    def get_random_headers(self, custom_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """Gera headers realistas de navegador para evitar bloqueios."""
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
        }
        if custom_headers:
            headers.update(custom_headers)
        return headers

    def clean_text(self, text: str) -> str:
        """
        Limpa o texto do comentário removendo ruídos, URLs excessivas e normalizando espaços.
        Preserva pontuação e nuance emotiva essencial para análise psicográfica.
        """
        if not text:
            return ""

        # Remove URLs
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        
        # Remove emails
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)
        
        # Remove caracteres de controle estranhos mantendo acentuação
        text = "".join(ch for ch in text if unicodedata.category(ch)[0] != "C" or ch in ("\n", "\t", " "))

        # Remove menções repetitivas @user @user
        text = re.sub(r'(@\w+\s*){3,}', '', text)

        # Normaliza espaços múltiplos
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text.strip()

    def is_valid_comment(self, text: str, min_chars: int = 15) -> bool:
        """
        Filtra comentários inválidos, muito curtos ou com padrões óbvios de spam/bots.
        """
        if not text or len(text.strip()) < min_chars:
            return False

        lower = text.lower()

        # Padrões óbvios de spam/bot em redes sociais
        spam_patterns = [
            "check my bio",
            "link in bio",
            "clique no link da bio",
            "invest in crypto",
            "whatsapp me at",
            "dm me to earn",
            "promoted on",
            "send pic to",
            "follow @",
            "ganhe dinheiro facil",
            "renda extra no link",
        ]

        if any(sp in lower for sp in spam_patterns):
            return False

        # Verifica se o comentário não é apenas repetição do mesmo caractere/emoji
        unique_chars = len(set(text.strip()))
        if unique_chars < 5 and len(text) > 15:
            return False

        return True

    def normalize_comment(
        self,
        external_id: str,
        author: Optional[str],
        text: str,
        source_url: Optional[str] = None,
        source_title: Optional[str] = None,
        parent_topic: Optional[str] = None,
        likes: int = 0,
        reply_count: int = 0,
        original_created_at: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Cria um dicionário padronizado pronto para inserção no banco de dados."""
        clean = self.clean_text(text)
        return {
            "platform": self.platform,
            "external_id": str(external_id) if external_id else None,
            "author": author[:250] if author else "anonymous",
            "text": text,
            "text_clean": clean,
            "source_url": source_url,
            "source_title": source_title[:500] if source_title else None,
            "parent_topic": parent_topic[:250] if parent_topic else None,
            "likes": int(likes) if likes else 0,
            "reply_count": int(reply_count) if reply_count else 0,
            "original_created_at": original_created_at or datetime.now(timezone.utc),
            "collected_at": datetime.now(timezone.utc),
        }

    def save_comments_to_db(
        self,
        db: Session,
        study_id: int,
        tenant_id: int,
        comments: List[Dict[str, Any]],
        batch_size: int = 500
    ) -> int:
        """
        Salva comentários brutos no PostgreSQL em lotes utilizando ON CONFLICT DO NOTHING
        para máxima performance e idempotência.
        Retorna o número de novos comentários persistidos.
        """
        if not comments:
            return 0

        from database.models import RawComment, PersonaStudy

        total_saved = 0

        # Enriquece os dados com study_id e tenant_id
        for i in range(0, len(comments), batch_size):
            batch = comments[i:i + batch_size]
            db_records = []
            
            for c in batch:
                record_dict = {
                    "study_id": study_id,
                    "tenant_id": tenant_id,
                    "platform": c["platform"],
                    "external_id": c.get("external_id"),
                    "author": c.get("author", "anonymous"),
                    "text": c["text"],
                    "text_clean": c.get("text_clean"),
                    "source_url": c.get("source_url"),
                    "source_title": c.get("source_title"),
                    "parent_topic": c.get("parent_topic"),
                    "likes": c.get("likes", 0),
                    "reply_count": c.get("reply_count", 0),
                    "collected_at": c.get("collected_at", datetime.now(timezone.utc)),
                    "original_created_at": c.get("original_created_at", datetime.now(timezone.utc)),
                }
                db_records.append(record_dict)

            try:
                # Usar PostgreSQL INSERT ... ON CONFLICT DO NOTHING
                stmt = pg_insert(RawComment).values(db_records)
                stmt = stmt.on_conflict_do_nothing(
                    index_elements=["study_id", "platform", "external_id"]
                )
                result = db.execute(stmt)
                db.commit()
                
                # Se rowcount estiver disponível
                rows_affected = result.rowcount if result.rowcount != -1 else len(db_records)
                total_saved += rows_affected
            except Exception as e:
                db.rollback()
                print(f"[{self.platform.upper()}] Erro no lote {i}-{i+len(batch)}: {e}")
                # Fallback para inserção individual resiliente
                for rec in db_records:
                    try:
                        single_stmt = pg_insert(RawComment).values([rec]).on_conflict_do_nothing(
                            index_elements=["study_id", "platform", "external_id"]
                        )
                        db.execute(single_stmt)
                        db.commit()
                        total_saved += 1
                    except Exception:
                        db.rollback()

        # Atualiza o contador de comentários na tabela persona_studies
        try:
            study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
            if study:
                current_platform_count = getattr(study, f"{self.platform}_count", 0) or 0
                setattr(study, f"{self.platform}_count", current_platform_count + total_saved)
                study.comments_collected = (study.comments_collected or 0) + total_saved
                db.commit()
        except Exception as e:
            db.rollback()
            print(f"[{self.platform.upper()}] Erro ao atualizar contadores do estudo: {e}")

        return total_saved

    @abstractmethod
    def extract(
        self,
        keywords: List[str],
        targets: Optional[List[str]] = None,
        limit: int = 4000,
        study_id: Optional[int] = None,
        tenant_id: Optional[int] = None,
        db: Optional[Session] = None,
    ) -> List[Dict[str, Any]]:
        """
        Método de extração principal que deve ser implementado por cada plataforma.
        """
        pass
