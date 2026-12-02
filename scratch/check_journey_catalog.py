with open('modules/central/journey_catalog.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("journey_catalog length:", len(text))
pos_m01 = text.find('MONTH_01_META =')
pos_m02 = text.find('MONTH_02_META =')
print("MONTH_01_META pos:", pos_m01, "MONTH_02_META pos:", pos_m02)
