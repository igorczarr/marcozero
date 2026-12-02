with open('scratch_month1_prompt.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re
pos4 = text.find('# 4. O novo')
pos5 = text.find('# 5. O grande')
m4_text = text[pos4:pos5]

parts = re.split(r'### Miss[aã]o 1\.', m4_text)
for i, p in enumerate(parts[1:], 1):
    with open(f'scratch/m1_{i}.txt', 'w', encoding='utf-8') as out:
        out.write(p.strip())
    print(f'Wrote scratch/m1_{i}.txt (len={len(p.strip())})')
