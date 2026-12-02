import json
import os

path = os.path.expanduser(r'~\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl')
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(4770, min(len(lines), 4785)):
    d = json.loads(lines[i])
    c = str(d.get('content', ''))
    print(f"Index {i}: type={d.get('type')}, source={d.get('source')}, len={len(c)}")
    if len(c) > 0:
        print(f"   preview: {repr(c[:120])}")
