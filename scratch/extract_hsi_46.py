import json
import sys
import os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'

found = False
with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        data = json.loads(line)
        if data.get('type') == 'USER_INPUT':
            content = str(data.get('content', ''))
            if 'HEALTH SCIENCES INSTITUTE LETTER #46' in content:
                print(f"Found USER_INPUT at line {idx}, length={len(content)}")
                with open('scratch/hsi_46_raw.txt', 'w', encoding='utf-8') as out:
                    out.write(content)
                found = True
                break

if not found:
    print("Not found in USER_INPUT, searching all steps...")
    with open(transcript_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            data = json.loads(line)
            content = str(data.get('content', ''))
            if 'HEALTH SCIENCES INSTITUTE LETTER #46' in content and len(content) > 2000:
                print(f"Found step at line {idx}, type={data.get('type')}, length={len(content)}")
                with open('scratch/hsi_46_raw.txt', 'w', encoding='utf-8') as out:
                    out.write(content)
                found = True
                break
print("Done. File size:", os.path.getsize('scratch/hsi_46_raw.txt') if os.path.exists('scratch/hsi_46_raw.txt') else 0)
