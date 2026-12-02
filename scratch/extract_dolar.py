import json
import os

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
compact_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl'

path_to_use = transcript_path if os.path.exists(transcript_path) else compact_path

with open(path_to_use, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in transcript: {len(lines)}")
# Find the last USER_INPUT line
target_line = None
for idx in range(len(lines)-1, -1, -1):
    data = json.loads(lines[idx])
    if data.get('type') == 'USER_INPUT':
        target_line = lines[idx]
        print(f"Found USER_INPUT at line {idx+1}")
        break

if target_line:
    entry = json.loads(target_line)
    content = entry.get('content', '')
    print(f"Content length: {len(content)}")
    with open(r'scratch\dolar_agora_raw.txt', 'w', encoding='utf-8') as out_f:
        out_f.write(content)
    print("Saved to scratch\\dolar_agora_raw.txt")
else:
    print("Could not find USER_INPUT line!")
