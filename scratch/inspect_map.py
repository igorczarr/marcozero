import re

with open('./modules/central/map_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

codes = set(re.findall(r'"([a-z_]+\.[a-z_0-9]+)"', text))
print("Codes in map_engine.py:", sorted(list(codes)))
