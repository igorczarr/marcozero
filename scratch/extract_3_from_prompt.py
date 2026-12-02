import json
import os

t_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl"
if not os.path.exists(t_path):
    t_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript.jsonl"

last_user = None
with open(t_path, 'r', encoding='utf-8') as f:
    for line in f:
        try:
            d = json.loads(line)
            if d.get('type') == 'USER_INPUT':
                last_user = d.get('content', '')
        except Exception:
            pass

if not last_user:
    print("No USER_INPUT found")
    exit(1)

print("Last user input len:", len(last_user))

idx_child = last_user.find("ARQUIVO DE COPYWRITING\nCHILDCRAFTLETTER #13")
idx_wsu = last_user.find("ARQUIVO DE COPYWRITING\nWALL STREETUNDERGROUND")
idx_pm = last_user.find("POPULAR MECHANICS\nLETTER #12")

print(f"idx_child={idx_child}, idx_wsu={idx_wsu}, idx_pm={idx_pm}")

if idx_child != -1 and idx_wsu != -1 and idx_pm != -1:
    child_txt = last_user[idx_child:idx_wsu].strip()
    wsu_txt = last_user[idx_wsu:idx_pm].strip()
    pm_txt = last_user[idx_pm:].strip()
    # remove trailing system message if any
    sys_idx = pm_txt.find("The following is a <SYSTEM_MESSAGE>")
    if sys_idx != -1:
        pm_txt = pm_txt[:sys_idx].strip()
    
    with open('scratch/childcraft_13_new.txt', 'w', encoding='utf-8') as f:
        f.write(child_txt)
    with open('scratch/wsu_11_new.txt', 'w', encoding='utf-8') as f:
        f.write(wsu_txt)
    with open('scratch/pm_12_new.txt', 'w', encoding='utf-8') as f:
        f.write(pm_txt)
    
    print(f"Saved childcraft_13_new.txt ({len(child_txt)} chars)")
    print(f"Saved wsu_11_new.txt ({len(wsu_txt)} chars)")
    print(f"Saved pm_12_new.txt ({len(pm_txt)} chars)")
