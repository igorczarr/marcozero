import json

transcript_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl"
full_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if "BIBLIOTECA DE COPYWRITING" in line and "CARTA 22" in line:
            obj = json.loads(line)
            if obj.get('source') in ['USER_EXPLICIT', 'USER']:
                print(f"Found USER message at line {idx}, source={obj.get('source')}, type={obj.get('type')}")
                content = obj.get('content', '')
                truncated = obj.get('truncated_fields', [])
                print(f"Content length in compact: {len(content)}, truncated: {truncated}")
                if 'content' in truncated:
                    with open(full_path, 'r', encoding='utf-8') as f_full:
                        for i_full, full_line in enumerate(f_full):
                            if i_full == idx:
                                obj_full = json.loads(full_line)
                                content = obj_full.get('content', '')
                                print(f"Read from full: length {len(content)}")
                                break
                with open('scratch/carta_22_raw.txt', 'w', encoding='utf-8') as out:
                    out.write(content)
                print("Saved scratch/carta_22_raw.txt successfully!")
                break
