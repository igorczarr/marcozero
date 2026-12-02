import json
import os

transcript_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        if data.get("type") == "USER_INPUT":
            content = data.get("content", "")
            if "CARTA 13 — O NOVO FUTURO" in content or "10 ANOS DE TRANQUILIDADE" in content:
                print(f"Found step index {data.get('step_index')}, len: {len(content)}")
                with open("scratch/novo_futuro_raw.txt", "w", encoding="utf-8") as out:
                    out.write(content)
                print("Written to scratch/novo_futuro_raw.txt")
