import os

for f in os.listdir('scratch'):
    if f.endswith('.py') and ('apply' in f or 'ingest' in f or 'study' in f):
        print(f)
