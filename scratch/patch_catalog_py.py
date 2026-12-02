with open('modules/central/catalog.py', 'r', encoding='utf-8') as f:
    text = f.read()

header = '''"""
CENTRAL ORION - Catálogo de missões do Mês 1 (Fundação Estratégica e Inteligência de Mercado).
Integrado ao PRISMA e ao Playbook do Marco Zero.
"""
from modules.central.journey_catalog import MONTH_01_MISSIONS

CATALOG_VERSION = "3"
'''

# We keep legacy catalog items for compatibility with tests (e.g. test_fase5_flow.py), but set active=False and week=99
# Find where CATALOG = [ starts
pos_cat = text.find('CATALOG = [')
legacy_items_text = text[pos_cat + len('CATALOG = ['):]

# Create new catalog definition
patch = f'''{header}

LEGACY_CATALOG = [
{legacy_items_text}

# Atualiza itens legados para não competirem no plano ativo do Mês 1
for _item in LEGACY_CATALOG:
    _item["active"] = False
    _item["week"] = 99

CATALOG = MONTH_01_MISSIONS + LEGACY_CATALOG
'''

with open('modules/central/catalog.py', 'w', encoding='utf-8') as f:
    f.write(patch)

print("Updated modules/central/catalog.py successfully!")
