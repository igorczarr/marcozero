import json

with open(r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 2358:
            data = json.loads(line)
            content = data.get('content', '')
            with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\oxford_48_raw.txt', 'w', encoding='utf-8') as out:
                out.write(content)
            print(f"Extracted content length: {len(content)} characters to scratch/oxford_48_raw.txt")
            break
