with open('routers/auth.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = """@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    \"\"\"Retorna os dados do perfil do operador autenticado.\"\"\"
    return {
        "id": current_user.id,
        "name": current_user.name or "Admin VRTICE",
        "email": current_user.email,
        "role": current_user.role,
        "avatar_url": current_user.avatar_url,
        "is_2fa_enabled": current_user.is_2fa_enabled,
        "is_totp_enabled": current_user.is_totp_enabled
    }"""

repl = """@router.get("/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    \"\"\"Retorna os dados do perfil do operador autenticado + direitos de acesso.\"\"\"
    from modules.billing.access import resolve_access
    access = resolve_access(db, current_user)
    return {
        "id": current_user.id,
        "name": current_user.name or "Admin VRTICE",
        "email": current_user.email,
        "role": current_user.role,
        "avatar_url": current_user.avatar_url,
        "is_2fa_enabled": current_user.is_2fa_enabled,
        "is_totp_enabled": current_user.is_totp_enabled,
        "access": access.to_dict()
    }"""

assert target in text, "target not found"
text = text.replace(target, repl, 1)

with open('routers/auth.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated auth.py /me successfully!")
