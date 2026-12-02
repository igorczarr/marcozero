with open('./modules/central/map_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("map_engine length:", len(text))
for line in text.splitlines()[:60]:
    print(line)
