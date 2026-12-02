import json

with open("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.system_generated/logs/transcript_full.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

data = json.loads(lines[1916])
full_content = data.get("content", "")
print("Length of full_content at 1916:", len(full_content))
print("Preview of line 1916:")
print(full_content[:500])

# Also check line 1917 or others
if len(lines) > 1917:
    for j in range(1917, len(lines)):
        d = json.loads(lines[j])
        print(f"Line {j}: type={d.get('type')}, source={d.get('source')}, len={len(d.get('content', ''))}")
