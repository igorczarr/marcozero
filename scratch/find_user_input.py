import json

transcript_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"

found = False
with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if "CARTA 22" in line and "Sérgio Oba" in line:
            obj = json.loads(line)
            if obj.get('type') == 'USER_INPUT':
                print(f"Matched line {idx}: source={obj.get('source')}, type={obj.get('type')}, length={len(obj.get('content', ''))}")
                with open('scratch/carta_22_raw.txt', 'w', encoding='utf-8') as out:
                    out.write(obj.get('content', ''))
                print("Successfully extracted user input into scratch/carta_22_raw.txt!")
                found = True
                break

if not found:
    print("Not found with exact filter, scanning last 50 lines of transcript_full.jsonl...")
    with open(transcript_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for idx in range(len(lines)-1, max(-1, len(lines)-50), -1):
        obj = json.loads(lines[idx])
        if obj.get('type') == 'USER_INPUT':
            c = obj.get('content', '')
            print(f"Index {idx}: length {len(c)}, snippet: {c[:100]}...")
            if "CARTA 22" in c or "ESSA TÁTICA SIMPLES" in c:
                with open('scratch/carta_22_raw.txt', 'w', encoding='utf-8') as out:
                    out.write(c)
                print("Found and saved!")
                break
