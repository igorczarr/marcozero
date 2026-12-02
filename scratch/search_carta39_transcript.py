import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines)-1, max(0, len(lines)-20), -1):
    d = json.loads(lines[i])
    s = json.dumps(d)
    if 'FIQUE MILIONÁRIOPAGANDO ALUGUEL' in s or 'CARTA 39' in s:
        print(f"Found match at line {i}: step={d.get('step_index')}, type={d.get('type')}, keys={list(d.keys())}")
        if 'content' in d:
            print("Content len:", len(d['content']))
            print("Preview:", d['content'][:200])
