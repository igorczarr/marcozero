with open('routers/client_portal.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'volumes', text)]
for m in matches:
    print(text[m-20:m+250])
    print('='*50)
