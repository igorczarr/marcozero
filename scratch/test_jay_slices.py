import re

with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\jay_abraham_50_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

m1_idx = None
m2_idx = None
m3_idx = None

for i, l in enumerate(lines):
    if l.strip().startswith("MÓDULO 1") or l.strip().startswith("MODULO 1"):
        if m1_idx is None: m1_idx = i
    elif l.strip().startswith("MÓDULO 2") or l.strip().startswith("MODULO 2"):
        if m2_idx is None: m2_idx = i
    elif l.strip().startswith("MÓDULO 3") or l.strip().startswith("MODULO 3"):
        if m3_idx is None: m3_idx = i

def get_topic_range(start_topic_num, end_topic_num=None):
    start_pat = rf'^{start_topic_num}\.\s+'
    end_pat = rf'^{end_topic_num}\.\s+' if end_topic_num else None
    
    in_range = False
    collected = []
    
    for l in lines[m3_idx:]:
        if re.match(start_pat, l.strip()):
            in_range = True
        elif end_pat and re.match(end_pat, l.strip()):
            break
        
        if in_range:
            collected.append(l)
            
    return "\n".join(collected).strip()

t24 = get_topic_range(24, 25)
t31 = get_topic_range(31, 32)
d3745 = t24 + "\n\n" + t31
print("3745 (hook):", len(d3745))

t37 = get_topic_range(37, 38)
t38 = get_topic_range(38, 39)
t39 = get_topic_range(39, 40)
t40 = get_topic_range(40, 41)
d3746 = t37 + "\n\n" + t38 + "\n\n" + t39 + "\n\n" + t40
print("3746 (carousel):", len(d3746))

t34 = get_topic_range(34, 35)
t35 = get_topic_range(35, 36)
t36 = get_topic_range(36, 37)
d3747 = t34 + "\n\n" + t35 + "\n\n" + t36
print("3747 (ad):", len(d3747))

t29 = get_topic_range(29, 30)
t30 = get_topic_range(30, 31)
t32 = get_topic_range(32, 33)
t33 = get_topic_range(33, 34)
d3748 = t29 + "\n\n" + t30 + "\n\n" + t32 + "\n\n" + t33
print("3748 (letter/offer):", len(d3748))

t25_28 = get_topic_range(25, 29)
t41_44 = get_topic_range(41, 45)
d3749 = t25_28 + "\n\n" + t41_44
print("3749 (script/editorial):", len(d3749))
