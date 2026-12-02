import os

search_dirs = [
    r'c:\Users\igorc\Documents',
    r'c:\Users\igorc\OneDrive\Documents',
    r'c:\Users\igorc\OneDrive',
]

found = []
for sdir in search_dirs:
    if not os.path.exists(sdir):
        continue
    for root, dirs, files in os.walk(sdir):
        # Skip noisy dirs
        if any(x in root.lower() for x in ['node_modules', '.git', '.next', 'appdata', 'temp', 'cache']):
            continue
        for f in files:
            fl = f.lower()
            if any(k in fl for k in ['alliance', 'exclusive invitation', 'simon munton', 'port phillip', 'estudo 36', 'estudo_36']):
                found.append(os.path.join(root, f))

print(f"Total found: {len(found)}")
for p in found:
    print(p)
