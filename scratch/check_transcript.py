import json
import os

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f'Total lines: {len(lines)}')
for i in range(max(0, len(lines)-10), len(lines)):
    d = json.loads(lines[i])
    c = d.get('content', '')
    trunc = d.get('truncated_fields', [])
    print(f"Line {i}: step={d.get('step_index')}, type={d.get('type')}, source={d.get('source')}, content_len={len(c)}, truncated={trunc}")
