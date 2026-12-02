from modules.central.catalog import CATALOG, CATALOG_VERSION
from modules.central.journey_catalog import MONTH_01_MISSIONS, JOURNEY_MISSIONS

print("CATALOG length:", len(CATALOG))
print("First 12 codes in CATALOG:")
for m in CATALOG[:12]:
    print(f" - {m['code']} (wk={m['week']}): {m['title']}")

print("\nLegacy codes in CATALOG (tail):")
for m in CATALOG[12:16]:
    print(f" - {m['code']} (wk={m.get('week')}, active={m.get('active')}): {m['title']}")

assert CATALOG[0]['code'] == 'm01.m1_1'
assert CATALOG[11]['code'] == 'm01.m1_12'
print("\nAll assertions passed!")
