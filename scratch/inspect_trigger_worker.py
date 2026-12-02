with open('modules/prisma_engine/queue_manager.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'def trigger_queue_worker' in l:
        print(f"trigger_queue_worker starts at line {i+1}")
        for j in range(i, min(i+80, len(lines))):
            print(f"{j+1}: {lines[j]}", end="")
        break
