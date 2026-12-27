import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Adiciona a raiz do projeto ao path para conseguir importar o models

from database.models import Base
import database.cost_models  # noqa: F401 - registra tabelas de unit economics e heartbeats no Base.metadata
import database.growth_models  # noqa: F401 - registra tabelas P1 (Raio-X, Relatorios, WhatsApp, Parceiros)
import database.copywriter_models  # noqa: F401 - registra tabelas Fase 3 (Copywriter Dedicado por Cliente)
import database.marco_zero_2_models  # noqa: F401 - registra modelos canonicos 2.0 no Base.metadata
import database.research_core_models  # noqa: F401 - registra Research Core v1.1 Parte 1
import database.research_core_decision_models  # noqa: F401 - registra Research Core v1.1 Parte 2
import database.pemee_models  # noqa: F401 - registra tabelas PEMEE Etapa 2 no Base.metadata
import database.pemee_study_models  # noqa: F401 - registra tabelas PEMEE Etapa 3 no Base.metadata

# Carrega as variáveis ocultas do ficheiro .env
load_dotenv()

# Pega a chave do cofre na nuvem (Neon.tech / PostgreSQL)
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("⚠️ ALERTA: DATABASE_URL não foi encontrada. Verifique se o ficheiro .env existe na raiz do projeto!")

# Correção de segurança (SQLAlchemy 2.1+ usa psycopg v3 por padrão em postgresql://)
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

# Cria o Motor de Conexão para a Nuvem
engine = create_engine(DATABASE_URL, pool_pre_ping=True, echo=False)

# Cria a 'Fábrica de Sessões' (As conversas com o banco)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Dependency do FastAPI para injeção de sessão do SQLAlchemy."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Lê o models.py e cria as tabelas físicas no PostgreSQL caso não existam."""
    print("[DB] Conectando ao PostgreSQL na nuvem e a verificar o cofre...")
    
    # Removemos o drop_all(). Agora ele APENAS cria se faltar alguma coisa.
    Base.metadata.create_all(bind=engine)
    
    print("[DB] Sucesso! O Banco de Dados VRTICE esta online e estruturado.")

if __name__ == "__main__":
    init_db()