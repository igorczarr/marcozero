with open('scratch/oxford_pre_ipo_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total length: {len(text)}")
lines = text.splitlines()
print(f"Total lines: {len(lines)}")

pos_m1 = text.find('MÓDULO 1')
pos_m2 = text.find('MÓDULO 2')
pos_m3 = text.find('MÓDULO 3')

print(f"Positions: M1={pos_m1}, M2={pos_m2}, M3={pos_m3}")

intro = text[:pos_m1].strip()
m1 = text[pos_m1:pos_m2].strip()
m2 = text[pos_m2:pos_m3].strip()
m3 = text[pos_m3:].strip()

print(f"Intro len: {len(intro)}")
print(f"M1 len: {len(m1)}")
print(f"M2 len: {len(m2)}")
print(f"M3 len: {len(m3)}")

print("\nLast 20 lines of M3:")
for l in m3.splitlines()[-20:]:
    print("  ", l)

if '<truncated' in text:
    print("\nWARNING: '<truncated' found in text!")
else:
    print("\nSUCCESS: No truncation found in text! Full text received!")
