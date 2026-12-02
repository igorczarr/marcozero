import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines)-1, max(0, len(lines)-100), -1):
    d = json.loads(lines[i])
    if d.get('type') == 'USER_INPUT':
        print(f"Line {i}: step={d.get('step_index')}, len={len(d.get('content', ''))}, preview={d.get('content', '')[:100]!r}")
        if 'CARTA 39' in d.get('content', '') or 'ALUGUEL' in d.get('content', ''):
            with open('scratch/carta_39_clean.txt', 'w', encoding='utf-8') as out:
                c = d.get('content', '')
                pos = c.find('BIBLIOTECA DE COPYWRITING')
                if pos != -1:
                    clean = c[pos:].strip()
                else:
                    clean = c.strip()
                out.write(clean)
            print(f"Successfully saved scratch/carta_39_clean.txt ({len(clean)} chars)")
            break
