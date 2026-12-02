import json
import os

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
compact_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl'

target_line = 3545 # 1-based index in the file

# Let's inspect line 3545 from transcript_full.jsonl if present, or transcript.jsonl
path_to_use = transcript_path if os.path.exists(transcript_path) else compact_path

with open(path_to_use, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, start=1):
        if idx == target_line:
            data = json.loads(line)
            content = data.get('content', '')
            print(f"Found line {idx}, content length: {len(content)}")
            with open(r'scratch\convite_sociedade_raw.txt', 'w', encoding='utf-8') as out_f:
                out_f.write(content)
            break
print("Done.")
