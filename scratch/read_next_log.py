import sys

with open(r'C:\Users\igorc\.gemini\antigravity\brain\0ca156da-e683-4c2c-9acf-bae76b4b5ec8\.system_generated\tasks\task-3776.log', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

sys.stdout.buffer.write(text[-2000:].encode('utf-8'))
