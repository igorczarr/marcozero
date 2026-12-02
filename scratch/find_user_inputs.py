import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        d = json.loads(line)
        if d.get('type') == 'USER_INPUT':
            c = d.get('content', '')
            print(f"Line {i}: step={d.get('step_index')}, len={len(c)}, trunc={d.get('truncated_fields')}, preview={c[:60]!r}")
