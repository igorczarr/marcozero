import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("Total lines:", len(lines))
for i in range(len(lines)-1, max(0, len(lines)-10), -1):
    d = json.loads(lines[i])
    tp = d.get('type')
    src = d.get('source')
    idx = d.get('step_index')
    c = d.get('content', '')
    print(f"Line {i}: step={idx}, type={tp}, src={src}, len={len(c)}, preview={c[:60]!r}")
