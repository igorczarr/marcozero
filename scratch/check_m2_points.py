import json
import re

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

d = json.loads(lines[2907])
content = d['content']
pos_m2 = content.find('MÓDULO 2 — DEBRIEF CRÍTICO COMPLETO')
m2_text = content[pos_m2:]

headings = re.findall(r'(\d+\.\s+.*)', m2_text)
print(f"Total numbered points in M2: {len(headings)}")
for h in headings:
    print(" ", h[:100])
