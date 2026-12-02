import sys
import re

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/hsi_46_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.split('\n')
print(f"Total lines: {len(lines)}")

print("\n--- SAMPLE HEADINGS IN TEXT ---")
for i, line in enumerate(lines):
    line_s = line.strip()
    if re.match(r'^(#+\s|\bTópico|\bMÓDULO|\bPARTE|\b\d+\.|\bSeção)', line_s, re.IGNORECASE):
        if len(line_s) < 100:
            print(f"L{i}: {line_s}")
