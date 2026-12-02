import json

path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

d = json.loads(lines[2907])
content = d['content']

pos_m1 = content.find('MÓDULO 1')
pos_m2 = content.find('MÓDULO 2')

print(f"Total length: {len(content)}")
print(f"Módulo 1 position: {pos_m1}")
print(f"Módulo 2 position: {pos_m2}")

if pos_m1 != -1 and pos_m2 != -1:
    print("\n--- Módulo 1 Start (300 chars) ---")
    print(content[pos_m1:pos_m1+300])
    print("\n--- Módulo 1 End / Módulo 2 Start (300 chars) ---")
    print(content[pos_m2-150:pos_m2+250])
    print("\n--- Módulo 2 End (500 chars) ---")
    print(content[-500:])
