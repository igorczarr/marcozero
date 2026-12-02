with open('tests/test_fase3_flow.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('"fundacao.confirmar_pagina"', '"m01.m1_1"')

with open('tests/test_fase3_flow.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated test_fase3_flow.py to m01.m1_1!")
