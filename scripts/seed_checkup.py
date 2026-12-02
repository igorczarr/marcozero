import sys
import os

# Adiciona o diretório raiz ao sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import SessionLocal
from modules.checkup.seed import seed_checkup_questionnaire_v1

def main():
    print("[SEED] Iniciando semente do Check-up Orion v1...")
    db = SessionLocal()
    try:
        q = seed_checkup_questionnaire_v1(db)
        print(f"[SEED] Sucesso! Questionário v{q.version} '{q.title}' semeado e ativo (ID: {q.id}).")
    except Exception as e:
        print(f"[SEED] Erro ao semear questionário: {e}")
        db.rollback()
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    main()
