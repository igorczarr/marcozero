with open('modules/prisma_engine/pipeline.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'status\s*=\s*[\'"]complete[\'"]', text)]
for m in matches:
    print(text[m-300:m+400])
    print('='*50)
