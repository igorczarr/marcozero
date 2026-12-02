with open('./modules/central/map_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'recommended_missions', text)]
for m in matches:
    print(text[m-20:m+200])
    print('---')
