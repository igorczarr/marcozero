import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines)-1, max(0, len(lines)-15), -1):
    d = json.loads(lines[i])
    tp = d.get('type')
    src = d.get('source')
    idx = d.get('step_index')
    c = d.get('content', '')
    if tp == 'USER_INPUT':
        print(f"Found USER_INPUT at line {i} (step {idx}), len={len(c)}")
        with open('scratch/oxford_pre_ipo_raw.txt', 'w', encoding='utf-8') as out:
            out.write(c)
        print("Saved to scratch/oxford_pre_ipo_raw.txt")
        break
