import os

def read_scratch(num):
    with open(f'scratch/m1_{num}.txt', 'r', encoding='utf-8') as f:
        return f.read().strip()

print("M1_1 snippet:")
print(read_scratch(1)[:500])
print("\n---\nM1_2 snippet:")
print(read_scratch(2)[:500])
