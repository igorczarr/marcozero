import json

transcript_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if "ESSA TÁTICA SIMPLES" in line:
            obj = json.loads(line)
            src = obj.get('source')
            typ = obj.get('type')
            c_len = len(obj.get('content', ''))
            print(f"Line {idx}: source={src}, type={typ}, len={c_len}")
            if c_len > 10000:
                with open('scratch/carta_22_raw.txt', 'w', encoding='utf-8') as out:
                    out.write(obj.get('content', ''))
                print("Saved scratch/carta_22_raw.txt from full transcript!")
                break
