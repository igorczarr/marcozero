import os
import json
import re

with open(r'scratch\convite_sociedade_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print("File size:", len(text))
# Find major headings
headers = re.findall(r'^(#+\s+.*|[A-Z0-9\s—–\-]{4,}(?:PARTE|MÓDULO|PÁGINA|ESTUDO|SEÇÃO|PLANO|FICHA).*)', text, re.MULTILINE)
print("Detected headings (first 30):")
for h in headers[:30]:
    print(" - ", h.strip()[:80])

# Let's search for MÓDULO or sections
print("\nOccurrences of MÓDULO or similar:")
for m in re.finditer(r'(MÓDULO\s+\d+|PARTE\s+\d+|ESTUDO\s+\d+)', text, re.IGNORECASE):
    print(f"Match at {m.start()}: {m.group(0)}")
