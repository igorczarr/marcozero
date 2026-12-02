for i in range(1, 13):
    with open(f'scratch/m1_{i}.txt', 'r', encoding='utf-8') as f:
        content = f.read()
    lines = [l.strip() for l in content.splitlines() if l.strip()]
    title = lines[0]
    print(f'M1.{i}: {title}')
