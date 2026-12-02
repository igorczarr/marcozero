import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from database.connection import SessionLocal
from database.models import User, Tenant
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_test_user():
    db = SessionLocal()
    try:
        # Check if user already exists
        email = "cliente@orion.com"
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print("Criando usuário de teste...")
            from api.utils import get_password_hash
            hashed_pw = get_password_hash("orion123")
            user = User(
                email=email,
                hashed_password=hashed_pw,
                role="client",
                name="Cliente Orion Teste",
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"✅ Usuário criado: {user.email}")
        else:
            print(f"✅ Usuário {user.email} já existe.")

        # Check if tenant exists
        tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
        if not tenant:
            print("Criando tenant associado...")
            tenant = Tenant(
                owner_id=user.id,
                name="Projeto Alpha Teste",
                social_handle="@alphateste",
                niche="Tecnologia"
            )
            db.add(tenant)
            db.commit()
            db.refresh(tenant)
            print(f"✅ Tenant criado: {tenant.name}")
        else:
            print(f"✅ Tenant '{tenant.name}' já associado.")
            
    except Exception as e:
        print(f"Erro: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_user()
