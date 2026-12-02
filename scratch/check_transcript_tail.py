import json
import os

transcript_path = os.path.expanduser(r"~\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl")

with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines: {len(lines)}")
for i in range(max(0, len(lines)-10), len(lines)):
    data = json.loads(lines[i])
    c = str(data.get('content', ''))
    print(f"Index {i}: type={data.get('type')}, source={data.get('source')}, content_len={len(c)}, preview={c[:100]}...")
