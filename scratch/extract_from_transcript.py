import json

transcript_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in transcript: {len(lines)}")
for i in range(len(lines)-1, -1, -1):
    obj = json.loads(lines[i])
    if obj.get('type') == 'USER_INPUT':
        content = obj.get('content', '')
        print(f"Last USER_INPUT at index {i}, content length: {len(content)}")
        truncated = obj.get('truncated_fields', [])
        print(f"Truncated fields: {truncated}")
        if 'content' in truncated:
            print("Needs to read from transcript_full.jsonl")
            full_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"
            with open(full_path, 'r', encoding='utf-8') as f_full:
                for idx, full_line in enumerate(f_full):
                    if idx == i:
                        obj_full = json.loads(full_line)
                        content = obj_full.get('content', '')
                        print(f"Read from full: length {len(content)}")
                        break
        with open('scratch/carta_22_raw.txt', 'w', encoding='utf-8') as out:
            out.write(content)
        print("Wrote scratch/carta_22_raw.txt successfully!")
        break
