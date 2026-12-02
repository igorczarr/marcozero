with open(r'C:\Users\igorc\.gemini\antigravity\brain\0ca156da-e683-4c2c-9acf-bae76b4b5ec8\.system_generated\tasks\task-4725.log', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'IntegrityError|duplicate key|UNIQUE constraint', text)]
for m in matches:
    print(text[m-200:m+400])
    print('='*50)
