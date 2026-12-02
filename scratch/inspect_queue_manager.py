with open('modules/prisma_engine/queue_manager.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("queue_manager.py length:", len(text))
for line in text.splitlines()[:70]:
    print(line)
