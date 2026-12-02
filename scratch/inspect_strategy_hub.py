with open('frontend/components/dashboard/marco-zero/StrategyHub.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'sua p[aá]gina|Sua P[aá]gina|linkpage', text, re.IGNORECASE)]
for m in matches[:10]:
    print(text[m-20:m+120])
    print('---')
