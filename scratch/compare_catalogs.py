import hashlib

def file_hash(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()

h1 = file_hash('output/swipefile_catalog.json')
h2 = file_hash('frontend/public/data/swipefile_catalog.json')

print("output/swipefile_catalog.json SHA256:", h1)
print("frontend/public/data/swipefile_catalog.json SHA256:", h2)
print("Identical:", h1 == h2)
