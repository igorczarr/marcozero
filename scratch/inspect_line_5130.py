import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

d = json.loads(lines[5130])
print("Keys:", d.keys())
print("Content length:", len(d.get('content', '')))
print("Content repr:", repr(d.get('content', ''))[:300])
