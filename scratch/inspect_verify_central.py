with open('scripts/verify_central.py', 'r', encoding='utf-8') as f:
    text = f.read()

print(text[text.find('cur["code"]'):text.find('cur["code"]') + 400])
