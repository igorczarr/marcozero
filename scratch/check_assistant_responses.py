import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for step_idx in [2904, 2860, 2760, 2657]:
    if step_idx < len(lines):
        d = json.loads(lines[step_idx])
        c = d.get('content', '')
        print(f"Step {step_idx}: len={len(c)}, start={c[:200]!r}\n")
