with open('scratch/cold_sweat_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m3 = text.find('MÓDULO 3 — EXTRAÇÃO E APLICAÇÃO')
pos_s1 = text.find('1. EXTRAÇÃO DA BIG IDEA')
print(text[pos_m3:pos_s1])
