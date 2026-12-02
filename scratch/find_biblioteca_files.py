import os

path = 'frontend/src/app/dashboard/biblioteca'
if os.path.exists(path):
    print("Files in biblioteca:", os.listdir(path))
else:
    print("Path does not exist")

# Also find any component importing swipefile_catalog.json
for r, d, fs in os.walk('frontend/src'):
    for f in fs:
        fp = os.path.join(r, f)
        try:
            with open(fp, 'r', encoding='utf-8') as fl:
                c = fl.read()
                if 'swipefile_catalog' in c or 'swipefile' in c.lower():
                    print("Found reference in:", fp)
        except:
            pass
