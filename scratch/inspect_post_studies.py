with open('routers/prisma_study.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if '@router.post("/studies"' in l:
        print(f"Post studies starts at line {i+1}")
        for j in range(i, min(i+70, len(lines))):
            print(f"{j+1}: {lines[j]}", end="")
        break
