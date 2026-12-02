with open('modules/prisma_engine/pipeline.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("pipeline.py length:", len(text))
for line in text.splitlines()[:60]:
    print(line)
