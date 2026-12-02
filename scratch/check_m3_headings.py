with open('scratch/oxford_pre_ipo_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m3 = text.find('MÓDULO 3')
m3_text = text[pos_m3:]

import re
headings = re.findall(r'(\d+\.\s+.*|[A-Z\s]{4,}\s+—\s+.*|SLIDE\s+\d+.*|PILAR\s+\d+.*|GANCHO\s+\d+.*)', m3_text)
for h in headings:
    print(" ", h[:90])
