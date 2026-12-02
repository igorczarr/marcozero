import json

with open(r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        data = json.loads(line)
        if data.get('type') == 'USER_INPUT' and 'OPEN HOUSE — TENHA A EMPIRICUS' in str(data.get('content')):
            content = data.get('content', '')
            print(f"Found Open House user input at step {data.get('step_index')}, content length: {len(content)}")
            with open(r'scratch/openhouse_raw.txt', 'w', encoding='utf-8') as out:
                out.write(content)
            print("Successfully saved to scratch/openhouse_raw.txt")
            break
