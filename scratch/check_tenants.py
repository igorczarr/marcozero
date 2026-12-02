import sys
import os

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal, init_db
from database.models import Tenant, BrandDossier, User, Campaign

def list_clients():
    init_db()
    db = SessionLocal()
    
    print("--- USUÁRIOS NO SISTEMA ---")
    users = db.query(User).all()
    for u in users:
        print(f"User ID: {u.id} | Email: {u.email} | Name: {u.name}")
        
    print("\n--- TENANTS (CLIENTES) NO SISTEMA ---")
    tenants = db.query(Tenant).all()
    for t in tenants:
        dossier = db.query(BrandDossier).filter_by(tenant_id=t.id).first()
        campaigns = db.query(Campaign).filter_by(tenant_id=t.id).all()
        has_dossier = "Sim" if dossier else "Não"
        print(f"Tenant ID: {t.id} | Nome: {t.name} | Nicho: {t.niche} | Handle: {t.social_handle} | Tags: {t.strategic_tags} | Possui Dossiê: {has_dossier} | Qtd Campanhas: {len(campaigns)}")
        
    db.close()

if __name__ == "__main__":
    list_clients()
