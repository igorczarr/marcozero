with open('scratch/altucher_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

# Trim metadata at end
clean_lines = []
for l in lines:
    if '<ADDITIONAL_METADATA>' in l or '</USER_REQUEST>' in l:
        break
    clean_lines.append(l)

lines = clean_lines
print("Total cleaned lines:", len(lines))

m1_start = None
m2_start = None
m3_start = None

for i, l in enumerate(lines):
    if 'MÓDULO 1 — TRANSCRIÇÃO' in l:
        m1_start = i
    elif 'MÓDULO 2 — DEBRIEFING' in l:
        m2_start = i
    elif 'MÓDULO 3 — EXTRAÇÃO' in l:
        m3_start = i

print(f"Indices: M1={m1_start}, M2={m2_start}, M3={m3_start}")

m1_text = "\n".join(lines[m1_start:m2_start]).strip()
m2_text = "\n".join(lines[m2_start:m3_start]).strip()
m3_text = "\n".join(lines[m3_start:]).strip()

print(f"M1 text len: {len(m1_text)}")
print(f"M2 text len: {len(m2_text)}")
print(f"M3 text len: {len(m3_text)}")

# Check topics in M3
import re
topics = []
for i, l in enumerate(lines[m3_start:], start=m3_start):
    m = re.match(r'^(\d+)\.\s+(.*)', l.strip())
    if m:
        topics.append((int(m.group(1)), m.group(2)[:60], i))

print("\nTopics found in M3:")
for t in topics:
    print(f"  Topic {t[0]}: {t[1]} (line {t[2]})")
