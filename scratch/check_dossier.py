import sys
import os
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal, init_db
from database.models import BrandDossier

def run():
    init_db()
    db = SessionLocal()
    dossier = db.query(BrandDossier).filter(BrandDossier.tenant_id == 4).first()
    if dossier:
        print("Persona Profile:", json.dumps(dossier.persona_profile, indent=2, ensure_ascii=False))
        print("Cult Branding:", json.dumps(dossier.cult_branding, indent=2, ensure_ascii=False))
    else:
        print("No dossier found.")
    db.close()

if __name__ == "__main__":
    run()
