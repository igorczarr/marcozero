import json
import os

t_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl"
if os.path.exists(t_path):
    with open(t_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            try:
                data = json.loads(line)
                content = data.get('content', '')
                if 'padroniz' in content.lower() or 'título' in content.lower():
                    print(f"Line {idx} ({data.get('type')}): {content[:150]}")
            except Exception as e:
                pass
