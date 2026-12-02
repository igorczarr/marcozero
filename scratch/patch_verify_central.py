with open('scripts/verify_central.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
    'check("a primeira missão é a primeira vitória (5 min)", cur["code"] == "fundacao.confirmar_pagina" and cur["estimated_minutes"] == 5)',
    'check("a primeira missão é a primeira vitória (25 min)", cur["code"] == "m01.m1_1" and cur["estimated_minutes"] == 25)'
)

with open('scripts/verify_central.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated scripts/verify_central.py successfully!")
