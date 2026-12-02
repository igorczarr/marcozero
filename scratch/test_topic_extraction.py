import re

with open(r'c:\Users\igorc\OneDrive\Desktop\orion-social-suite\scratch\oxford_48_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

m1_idx = None
m2_idx = None
m3_idx = None

for i, l in enumerate(lines):
    if l.strip().startswith("MÓDULO 1") or l.strip().startswith("MODULO 1"):
        m1_idx = i
    elif l.strip().startswith("MÓDULO 2") or l.strip().startswith("MODULO 2"):
        m2_idx = i
    elif l.strip().startswith("MÓDULO 3") or l.strip().startswith("MODULO 3"):
        m3_idx = i

header_text = "\n".join(lines[:m1_idx]).strip()
m1_text = "\n".join(lines[m1_idx:m2_idx]).strip()
m2_text = "\n".join(lines[m2_idx:m3_idx]).strip()
m3_text = "\n".join(lines[m3_idx:]).strip()

body_text = header_text + "\n\n" + m1_text
study_text = m2_text
practical_implementation = m3_text

print(f"body_text lines: {len(body_text.splitlines())}, chars: {len(body_text)}")
print(f"study_text lines: {len(study_text.splitlines())}, chars: {len(study_text)}")
print(f"practical_implementation lines: {len(practical_implementation.splitlines())}, chars: {len(practical_implementation)}")

# Find topics in M3 for slicing derivatives
# In lines[m3_idx:], search for topic lines like "22. Cinco variações..."
def get_topic_range(start_topic_num, end_topic_num=None):
    # returns text from topic start_topic_num to end_topic_num (or end of m3)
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

# Test extracting topics
t22 = get_topic_range(22, 23)
t29 = get_topic_range(29, 30)
print(f"Topic 22: {len(t22)} chars")
print(f"Topic 29: {len(t29)} chars")

t34 = get_topic_range(34, 35)
t35 = get_topic_range(35, 36)
t36 = get_topic_range(36, 37)
print(f"Topic 34: {len(t34)} chars, Topic 35: {len(t35)} chars, Topic 36: {len(t36)} chars")

t32 = get_topic_range(32, 33)
t33 = get_topic_range(33, 34)
print(f"Topic 32: {len(t32)} chars, Topic 33: {len(t33)} chars")

t27 = get_topic_range(27, 28)
t28 = get_topic_range(28, 29)
t30 = get_topic_range(30, 31)
t31 = get_topic_range(31, 32)
t37 = get_topic_range(37, 38)
print(f"Topic 27: {len(t27)} chars, Topic 28: {len(t28)} chars, Topic 30: {len(t30)} chars, Topic 31: {len(t31)} chars, Topic 37: {len(t37)} chars")

t23_26 = get_topic_range(23, 27)
t38_42 = get_topic_range(38, 43)
print(f"Topics 23-26: {len(t23_26)} chars, Topics 38-42: {len(t38_42)} chars")
