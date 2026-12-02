with open('scratch/wsu_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

idx_start = text.find("# WALL STREET UNDERGROUND LETTER #11")
idx_m2 = text.find("# MÓDULO 2")
idx_s28 = text.find("# 28. Como aplicar essa estrutura")

letter_text = text[idx_start:idx_m2].strip()
study_text = text[idx_m2:idx_s28].strip()

practical_raw = text[idx_s28:]
idx_end = practical_raw.rfind("</USER_REQUEST>")
if idx_end != -1:
    practical_impl = practical_raw[:idx_end].strip()
else:
    practical_impl = practical_raw.strip()

print(f"Letter length: {len(letter_text)} chars")
print(f"Study length: {len(study_text)} chars")
print(f"Practical length: {len(practical_impl)} chars")

print("\n--- Letter start ---")
print(letter_text[:150])

print("\n--- Letter end ---")
print(letter_text[-200:])

print("\n--- Study start ---")
print(study_text[:150])

print("\n--- Study end ---")
print(study_text[-200:])

print("\n--- Practical start ---")
print(practical_impl[:150])

print("\n--- Practical end ---")
print(practical_impl[-200:])
