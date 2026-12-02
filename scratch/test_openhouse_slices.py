import re

with open('scratch/openhouse_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

# find index of Módulo 3
m3_line_idx = -1
for i, line in enumerate(lines):
    if "MÓDULO 3 — EXTRAÇÃO E IMPLEMENTAÇÃO ESTRATÉGICA" in line:
        m3_line_idx = i
        break

print("M3 line index:", m3_line_idx)

def get_topic_range(start_topic_num, end_topic_num=None):
    start_pat = rf'^{start_topic_num}\.\s+'
    end_pat = rf'^{end_topic_num}\.\s+' if end_topic_num else None
    
    in_range = False
    collected = []
    
    for l in lines[m3_line_idx:]:
        if re.match(start_pat, l.strip()):
            in_range = True
        elif end_pat and re.match(end_pat, l.strip()):
            break
        
        if in_range:
            collected.append(l)
            
    return "\n".join(collected).strip()

t32 = get_topic_range(32, 33)
t33 = get_topic_range(33, 34)
d3755 = t32 + "\n\n" + t33
print("3755 (hook):", len(d3755))

t43 = get_topic_range(43, 44)
t38 = get_topic_range(38, 39)
d3756 = t43 + "\n\n" + t38
print("3756 (carousel):", len(d3756))

t42 = get_topic_range(42, 43)
t44 = get_topic_range(44, 45)
d3757 = t42 + "\n\n" + t44
print("3757 (ad):", len(d3757))

t36 = get_topic_range(36, 37)
t37 = get_topic_range(37, 38)
t39 = get_topic_range(39, 40)
t40 = get_topic_range(40, 41)
t41 = get_topic_range(41, 42)
d3758 = t36 + "\n\n" + t37 + "\n\n" + t39 + "\n\n" + t40 + "\n\n" + t41
print("3758 (letter/offer):", len(d3758))

t31 = get_topic_range(31, 32)
t34 = get_topic_range(34, 35)
t35 = get_topic_range(35, 36)
t45_47 = get_topic_range(45, 48)
t48_53 = get_topic_range(48, 54)
t55 = get_topic_range(55, 56)
d3759 = t31 + "\n\n" + t34 + "\n\n" + t35 + "\n\n" + t45_47 + "\n\n" + t48_53 + "\n\n" + t55
print("3759 (script/editorial):", len(d3759))
