import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines)-1, max(0, len(lines)-10), -1):
    d = json.loads(lines[i])
    if d.get('type') == 'USER_INPUT':
        print(f"Line {i}: step={d.get('step_index')}")
        print("Media:", d.get('media'))
        print("Content length:", len(d.get('content', '')))
        print("Content preview:", d.get('content', '')[:300])
        break
