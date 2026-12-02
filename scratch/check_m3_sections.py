with open('scratch/exclusive_invitation_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'^(##?\s+\d+\..*)', text, re.MULTILINE)
for m in matches:
    print(m)
