import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines)-1, max(0, len(lines)-40), -1):
    d = json.loads(lines[i])
    if d.get('type') == 'USER_INPUT':
        c = d.get('content', '')
        print(f"Line {i}: step={d.get('step_index')}, len={len(c)}, preview={c[:100]!r}")
        with open('scratch/oxford_pre_ipo_raw.txt', 'w', encoding='utf-8') as out:
            out.write(c)
        print("Written to scratch/oxford_pre_ipo_raw.txt")
        break
