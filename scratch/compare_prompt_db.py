with open("scratch/verbal_advantage_m3_user_prompt.txt", "r", encoding="utf-8") as f:
    prompt_txt = f.read()

from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    row = conn.execute(text("SELECT practical_implementation FROM library_item_studies WHERE library_item_id = 3419")).fetchone()
    current_practical = row[0] if row else ""

print(f"Prompt text len: {len(prompt_txt)}")
print(f"Current practical len in DB: {len(current_practical)}")

# Check prefix of prompt text
print("\n--- Prompt text first 600 chars ---")
print(prompt_txt[:600])

print("\n--- Prompt text last 600 chars ---")
print(prompt_txt[-600:])

print("\n--- Current practical first 600 chars ---")
print(current_practical[:600])

print("\n--- Current practical last 600 chars ---")
print(current_practical[-600:])
