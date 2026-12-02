import json

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    cat = json.load(f)

item_15 = cat[15]
print("Item 15 keys:", list(item_15.keys()))
print("Item 15 id:", item_15.get("id"))
print("Item 15 title:", item_15.get("title"))
if "study_practical_implementation" in item_15:
    print("study_practical_implementation len:", len(item_15["study_practical_implementation"]))
if "commented_study" in item_15:
    print("commented_study len:", len(item_15["commented_study"]))
if "practical_implementation" in item_15:
    print("practical_implementation len:", len(item_15["practical_implementation"]))

# Check derivative item 3700 in catalog
der_3700 = next((x for x in cat if x.get("id") == 3700), None)
if der_3700:
    print("\nDer 3700 keys:", list(der_3700.keys()))
    print("Der 3700 full_text len:", len(der_3700.get("full_text", "")))
