import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines)-1, max(0, len(lines)-15), -1):
    d = json.loads(lines[i])
    tp = d.get('type')
    src = d.get('source')
    idx = d.get('step_index')
    c = d.get('content', '')
    if tp == 'USER_INPUT' and 'CARTA 39' in c:
        print(f"Found USER_INPUT at line {i} (step {idx}), len={len(c)}")
        # Remove any leading 'pode seguir\n' if present
        pos = c.find('BIBLIOTECA DE COPYWRITING')
        if pos != -1:
            clean_text = c[pos:].strip()
        else:
            clean_text = c.strip()
        with open('scratch/carta_39_clean.txt', 'w', encoding='utf-8') as out:
            out.write(clean_text)
        print(f"Saved to scratch/carta_39_clean.txt ({len(clean_text)} chars)")
        break
