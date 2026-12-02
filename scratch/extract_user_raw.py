import json
import os

transcript_path = os.path.expanduser(r"~\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl")

with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in transcript_full: {len(lines)}")

# Find last USER_INPUT step
last_user_step = None
for line in reversed(lines):
    data = json.loads(line)
    if data.get('type') == 'USER_INPUT':
        last_user_step = data
        break

if last_user_step:
    content = last_user_step.get('content', '')
    print(f"Found user step! Content length: {len(content)}")
    print("Content preview:")
    print(content[:300])
    print("...")
    print(content[-300:])
    
    with open('scratch/carta_35_raw.txt', 'w', encoding='utf-8') as out:
        out.write(content)
    print("Saved scratch/carta_35_raw.txt")
else:
    print("No USER_INPUT found!")
