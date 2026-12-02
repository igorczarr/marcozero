import json

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Compact transcript lines: {len(lines)}")
for idx in range(len(lines)-10, len(lines)):
    d = json.loads(lines[idx])
    print(f"{idx+1}: {d.get('source')} | {d.get('type')} | len={len(str(d.get('content','')))}")
