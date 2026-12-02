import json

with open(r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        data = json.loads(line)
        if data.get('type') == 'USER_INPUT' and 'REVELADA MINHA CARTEIRA PESSOAL' in str(data.get('content')):
            content = data.get('content', '')
            print(f"Found Empiricus user input at line {idx}, content length: {len(content)}")
            with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\empiricus_carteira_raw.txt', 'w', encoding='utf-8') as out:
                out.write(content)
            print("Successfully saved to scratch/empiricus_carteira_raw.txt")
            break
