import json

user_prompt_file = "scratch/verbal_advantage_m3_user_prompt.txt"

with open("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.system_generated/logs/transcript_full.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        if data.get("type") == "USER_INPUT" and data.get("source") == "USER_EXPLICIT":
            last_user_prompt = data.get("content", "")

with open(user_prompt_file, "w", encoding="utf-8") as f:
    f.write(last_user_prompt)

print(f"Saved full user prompt to {user_prompt_file}, length: {len(last_user_prompt)}")
