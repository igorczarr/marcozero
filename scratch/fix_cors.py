import re

with open("main.py", "r", encoding="utf-8") as f:
    text = f.read()

# Substituir o elemento '*' na lista origins
text = re.sub(r'\"\\*\"\s*#[^\n]*', '\"http://192.168.1.102:3000\"', text)

with open("main.py", "w", encoding="utf-8") as f:
    f.write(text)

print("CORS origins atualizado sem wildcard conflitante com allow_credentials")
