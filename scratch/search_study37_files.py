import os

for root, dirs, files in os.walk('.'):
    if any(x in root for x in ['node_modules', '.git', '.next']):
        continue
    for f in files:
        if any(k in f.lower() for k in ['partners', 'robinson', 'estudo 37', 'estudo_37', 'estudo37']):
            print(os.path.join(root, f))
