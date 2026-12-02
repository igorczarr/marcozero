with open('modules/central/journey_catalog.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos_m01 = text.find('MONTH_01_META =')
pos_m02 = text.find('MONTH_02_META =')
print(text[pos_m01:pos_m02])
