import re

with open('scratch/altucher_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

# Clean end lines
clean_lines = []
for l in lines:
    if '<ADDITIONAL_METADATA>' in l or '</USER_REQUEST>' in l:
        break
    clean_lines.append(l)

lines = clean_lines

m3_start = None
for i, l in enumerate(lines):
    if 'MÓDULO 3 — EXTRAÇÃO' in l:
        m3_start = i
        break

print("m3_start:", m3_start)

def get_topic_range(start_num, end_num=None):
    start_pat = rf'^{start_num}\.\s+'
    end_pat = rf'^{end_num}\.\s+' if end_num else None
    
    in_range = False
    collected = []
    
    for l in lines[m3_start:]:
        if re.match(start_pat, l.strip()):
            in_range = True
        elif end_pat and re.match(end_pat, l.strip()):
            break
        
        if in_range:
            collected.append(l)
            
    return "\n".join(collected).strip()

d3760 = get_topic_range(33, 35)
print("3760 (hook):", len(d3760))

d3761 = get_topic_range(44, 45) + "\n\n" + get_topic_range(39, 40)
print("3761 (carousel):", len(d3761))

d3762 = get_topic_range(43, 44) + "\n\n" + get_topic_range(45, 46) + "\n\n" + get_topic_range(53, 54)
print("3762 (ad):", len(d3762))

d3763 = get_topic_range(37, 39) + "\n\n" + get_topic_range(40, 43)
print("3763 (letter):", len(d3763))

d3764 = (
    get_topic_range(32, 33) + "\n\n" +
    get_topic_range(35, 37) + "\n\n" +
    get_topic_range(46, 53) + "\n\n" +
    get_topic_range(54, 55) + "\n\n" +
    get_topic_range(56, 61)
)
print("3764 (script):", len(d3764))
