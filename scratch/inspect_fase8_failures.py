with open(r'C:\Users\igorc\.gemini\antigravity\brain\0ca156da-e683-4c2c-9acf-bae76b4b5ec8\.system_generated\tasks\task-4725.log', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
failures = text.find('FAILURES')
if failures != -1:
    print(text[failures:failures+2500])
