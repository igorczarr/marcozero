with open('frontend/components/dashboard/marco-zero/JourneyTrail.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'month4ViewMode|month5ViewMode', text)]
for m in matches[:4]:
    print(text[m-50:m+200])
    print('---')
