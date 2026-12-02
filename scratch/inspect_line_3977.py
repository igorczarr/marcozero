import json

transcript_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 3977:
            obj = json.loads(line)
            print("Line 3977:")
            print(f"source: {obj.get('source')}")
            print(f"type: {obj.get('type')}")
            print(f"content length: {len(obj.get('content', ''))}")
            print(f"content: {repr(obj.get('content'))}")
            print(f"media: {obj.get('media')}")
            print(f"keys: {list(obj.keys())}")
        if idx > 3977:
            obj = json.loads(line)
            if "CARTA 22" in line or "BIBLIOTECA DE COPYWRITING" in line:
                print(f"Line {idx}: {obj.get('source')}, {obj.get('type')}, len: {len(obj.get('content',''))}")
