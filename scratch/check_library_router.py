import os

if os.path.exists('routers/library.py'):
    print("Found routers/library.py")
    with open('routers/library.py', 'r', encoding='utf-8') as f:
        print(f.read()[:500])
elif os.path.exists('api'):
    print("Files in api/:", os.listdir('api'))
