import json

with open("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.system_generated/logs/transcript_full.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

print(f"Total lines in transcript_full: {len(lines)}")
for i in range(len(lines)-1, -1, -1):
    data = json.loads(lines[i])
    if data.get("source") == "USER_EXPLICIT" or data.get("type") == "USER_INPUT":
        print(f"Found at line {i}: source={data.get('source')}, type={data.get('type')}, content len={len(data.get('content', ''))}")
        print("Preview:", data.get('content', '')[:200])
        break
