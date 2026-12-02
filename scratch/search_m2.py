import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'MÓDULO 2 — DEBRIEF CRÍTICO' in line or 'MÓDULO 2 — DEBRIEF' in line:
            d = json.loads(line)
            print(f"Match at line {i}: step={d.get('step_index')}, type={d.get('type')}, source={d.get('source')}, len={len(d.get('content', ''))}")
