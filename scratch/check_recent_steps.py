import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i >= 2900:
            d = json.loads(line)
            src = d.get('source')
            tp = d.get('type')
            c = d.get('content', '')
            print(f"Step {d.get('step_index')} (line {i}): src={src}, type={tp}, len={len(c)}, preview={c[:100]!r}")
