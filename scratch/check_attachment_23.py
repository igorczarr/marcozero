import json
import os

transcript_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in range(len(lines)-1, max(-1, len(lines)-10), -1):
    obj = json.loads(lines[idx])
    if obj.get('source') == 'USER_EXPLICIT':
        print(f"Line {idx}: {obj.get('source')}, {obj.get('type')}")
        print(f"Media: {obj.get('media')}")
        break

user_uploads_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
if os.path.exists(user_uploads_dir):
    files = os.listdir(user_uploads_dir)
    print("\nFiles in .user_uploaded:")
    for fn in files:
        print(f"  {fn} ({os.path.getsize(os.path.join(user_uploads_dir, fn))} bytes)")
