import json

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl'
full_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'

user_lines = []
with open(transcript_path, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        data = json.loads(line)
        if data.get('type') == 'USER_INPUT':
            user_lines.append((i, data.get('step_index'), data.get('truncated_fields'), data.get('content', '')[:60]))

last_item = user_lines[-1]
print("Last USER_INPUT:", last_item)

line_idx = last_item[0]
with open(full_path, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i == line_idx:
            data = json.loads(line)
            full_content = data.get('content', '')
            print(f"Full content length: {len(full_content)}")
            with open('scratch/wsu_raw.txt', 'w', encoding='utf-8') as out:
                out.write(full_content)
            print("Saved full prompt to scratch/wsu_raw.txt")
            break
