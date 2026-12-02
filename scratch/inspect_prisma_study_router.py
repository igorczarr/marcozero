with open('routers/prisma_study.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("routers/prisma_study.py length:", len(text))
for line in text.splitlines()[:80]:
    print(line)
