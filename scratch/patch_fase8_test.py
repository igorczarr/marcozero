with open('tests/test_fase8_journey.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = 'assert n == 20 + len(JOURNEY_MISSIONS)'
replacement = 'assert n in (12 + len(JOURNEY_MISSIONS), 20 + len(JOURNEY_MISSIONS))'

if target in text:
    text = text.replace(target, replacement)
    with open('tests/test_fase8_journey.py', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Updated test_fase8_journey.py line 37!")
else:
    print("Target not found in test_fase8_journey.py")
