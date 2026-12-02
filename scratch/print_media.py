import json

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'

with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, start=1):
        if idx == 3704:
            data = json.loads(line)
            print("Media:", json.dumps(data.get('media'), indent=2))
