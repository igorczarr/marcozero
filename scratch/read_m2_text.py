with open('scratch/exclusive_invitation_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m2 = text.find('MÓDULO 2 — DEBRIEF CRÍTICO COMPLETO')
m2_part = text[pos_m2:]
print("Length of M2 part:", len(m2_part))
print("Start of M2 part (first 1000 chars):")
print(m2_part[:1000])
print("\nEnd of M2 part (last 1000 chars):")
print(m2_part[-1000:])
