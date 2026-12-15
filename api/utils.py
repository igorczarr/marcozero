# api/utils.py
import re
import bcrypt

def clean_db_username(name: str) -> str:
    """Limpeza universal Sênior para casar os dados do Apify com o Banco."""
    if not name:
        return ""
    cleaned = name.replace('https://www.instagram.com/', '').replace('https://instagram.com/', '').replace('@', '').replace('/', '').strip().lower()
    return re.sub(r'[^a-zA-Z0-9_.-]', '', cleaned)

def generate_initials(name: str) -> str:
    """Gera 'VR' para 'VRTICE Enterprise' ou 'IA' para '[LEAD] Igor Almeida'"""
    clean_name = name.replace("[LEAD]", "").strip()
    parts = clean_name.split()
    if len(parts) >= 2:
        return f"{parts[0][0]}{parts[1][0]}".upper()
    elif len(parts) == 1:
        return f"{parts[0][:2]}".upper()
    return "CL"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Valida a senha criptografada."""
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except ValueError:
        return False

def get_password_hash(password: str) -> str:
    """Gera um hash bcrypt para a senha."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')