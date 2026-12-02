import json

with open("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.system_generated/logs/transcript_full.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        if data.get("type") == "USER_INPUT" and data.get("source") == "USER_EXPLICIT":
            last_user_prompt = data.get("content", "")

# Clean outer tags
clean_prompt = last_user_prompt
if "<USER_REQUEST>" in clean_prompt:
    clean_prompt = clean_prompt.split("<USER_REQUEST>")[1]
if "</USER_REQUEST>" in clean_prompt:
    clean_prompt = clean_prompt.split("</USER_REQUEST>")[0]

clean_prompt = clean_prompt.strip()
if clean_prompt.startswith("pode seguir"):
    clean_prompt = clean_prompt[len("pode seguir"):].strip()

with open("scratch/biohio_raw.txt", "w", encoding="utf-8") as f:
    f.write(clean_prompt)

print(f"Saved biohio_raw.txt with {len(clean_prompt)} chars")
