import re

with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\empiricus_carteira_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

m3_idx = 1848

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

t33 = get_topic_range(33, 34)
t45 = get_topic_range(45, 46)
d3750 = t33 + "\n\n" + t45
print("3750 (hook):", len(d3750))

t44 = get_topic_range(44, 45)
t46 = get_topic_range(46, 47)
t47 = get_topic_range(47, 48)
d3751 = t44 + "\n\n" + t46 + "\n\n" + t47
print("3751 (carousel):", len(d3751))

t42 = get_topic_range(42, 43)
t43 = get_topic_range(43, 44)
d3752 = t42 + "\n\n" + t43
print("3752 (ad):", len(d3752))

t38 = get_topic_range(38, 39)
t39 = get_topic_range(39, 40)
t40 = get_topic_range(40, 41)
t41 = get_topic_range(41, 42)
d3753 = t38 + "\n\n" + t39 + "\n\n" + t40 + "\n\n" + t41
print("3753 (letter/offer):", len(d3753))

t34_37 = get_topic_range(34, 38)
t48_52 = get_topic_range(48, 53)
d3754 = t34_37 + "\n\n" + t48_52
print("3754 (script/editorial):", len(d3754))
