import json

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'

with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, start=1):
        if idx >= 3700:
            data = json.loads(line)
            tp = data.get('type')
            cnt = str(data.get('content', ''))
            print(f"Line {idx}: type={tp}, len={len(cnt)}, start={cnt[:80]}")
