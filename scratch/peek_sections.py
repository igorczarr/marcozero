with open(r'scratch\convite_sociedade_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

def peek(pos, length=300):
    start = max(0, pos - 50)
    end = min(len(text), pos + length)
    print("="*60)
    print(f"PEEK AT {pos}:")
    print(text[start:end])

peek(36)
peek(9794)
peek(19815)
peek(29530)
peek(64464)
peek(89900)
peek(len(text)-500)
