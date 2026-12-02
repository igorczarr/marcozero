import json

with open("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(len(lines)-1, -1, -1):
    d = json.loads(lines[i])
    if d.get("source") == "USER_EXPLICIT" or d.get("type") == "USER_INPUT":
        print("Last user input step_index:", d.get("step_index"))
        print("Media:", d.get("media"))
        print("Content len:", len(d.get("content", "")))
        break
