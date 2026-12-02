import os

for r, d, fs in os.walk('frontend'):
    if 'node_modules' in r or '.next' in r:
        continue
    print(r, fs)
