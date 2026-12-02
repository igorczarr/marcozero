import json

with open(r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in range(2340, min(2360, len(lines))):
    line = lines[idx]
    data = json.loads(line)
    content = str(data.get('content', ''))
    preview = content[:150].replace('\n', ' ')
    print(f"Line {idx}: step={data.get('step_index')}, type={data.get('type')}, source={data.get('source')}, trunc={data.get('truncated_fields')}, preview={preview}")
