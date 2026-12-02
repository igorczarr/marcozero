with open('scratch/partners_in_venture_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m1 = text.find('# **MÓDULO 1')
pos_m2 = text.find('# **MÓDULO 2')
pos_m3 = text.find('# **MÓDULO 3')

print(f"Positions: M1={pos_m1}, M2={pos_m2}, M3={pos_m3}, Total={len(text)}")

intro = text[:pos_m1].strip()
m1 = text[pos_m1:pos_m2].strip()
m2 = text[pos_m2:pos_m3].strip()
m3 = text[pos_m3:].strip()

print(f"Intro len: {len(intro)}")
print(f"M1 len: {len(m1)}")
print(f"M2 len: {len(m2)}")
print(f"M3 len: {len(m3)}")

# Check where M3 stops
print("\nEnd of M3 (last 1000 chars):")
print(m3[-1000:])
