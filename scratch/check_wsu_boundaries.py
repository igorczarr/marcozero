with open('scratch/wsu_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

idx_start = text.find("# WALL STREET UNDERGROUND LETTER #11")
idx_m1 = text.find("# MÓDULO 1")
idx_p1 = text.find("## PARTE I — CARTA DE APRESENTAÇÃO")
idx_m2 = text.find("# MÓDULO 2")
idx_s28 = text.find("# 28. Como aplicar essa estrutura")

print(f"idx_start: {idx_start}")
print(f"idx_m1: {idx_m1}")
print(f"idx_p1: {idx_p1}")
print(f"idx_m2: {idx_m2}")
print(f"idx_s28: {idx_s28}")

print("\n--- Preview before MÓDULO 2 ---")
print(text[idx_m2 - 250:idx_m2])

print("\n--- Preview around Section 28 ---")
print(text[idx_s28 - 100:idx_s28 + 300])

print("\n--- Preview end ---")
print(text[-300:])
