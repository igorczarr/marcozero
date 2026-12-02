import json

with open("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        d = json.loads(line)
        if d.get("step_index") == 1916:
            print("transcript.jsonl line 1916:", d.keys(), d.get("truncated_fields"))

with open("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.system_generated/logs/transcript_full.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        d = json.loads(line)
        if d.get("step_index") == 1916:
            print("transcript_full.jsonl line 1916 content len:", len(d.get("content", "")))
            print("content:", repr(d.get("content", "")))
