with open('scratch/verbal_advantage_raw.txt', 'r', encoding='utf-8') as f:
    raw = f.read()

m3_idx = raw.find('MÓDULO 3')
if m3_idx != -1:
    print("M3 start in raw:\n", raw[m3_idx:m3_idx+1200])
else:
    print("MÓDULO 3 not found exactly")
