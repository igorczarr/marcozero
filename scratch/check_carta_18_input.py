import json
import os
import glob

# Check latest uploaded files in .user_uploaded
uploaded = glob.glob(r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded\*')
print(f"Total uploaded files: {len(uploaded)}")
for f in sorted(uploaded, key=os.path.getmtime, reverse=True)[:5]:
    print(f"  {f} (mtime: {os.path.getmtime(f)}, size: {os.path.getsize(f)})")

# Check transcript_full.jsonl
transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Transcript full lines: {len(lines)}")
last_user_line = None
for i in range(len(lines)-1, -1, -1):
    d = json.loads(lines[i])
    if d.get('type') == 'USER_INPUT':
        last_user_line = d
        print(f"Found USER_INPUT at line {i+1}")
        break

if last_user_line:
    print("Media:", last_user_line.get('media'))
    print("Content len:", len(last_user_line.get('content', '')))
