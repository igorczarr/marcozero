import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("Total lines:", len(lines))
for i in range(len(lines)-1, max(0, len(lines)-10), -1):
    d = json.loads(lines[i])
    print(f"Line {i}: type={d.get('type')}, source={d.get('source')}, step={d.get('step_index')}, len={len(d.get('content', ''))}")
