with open('modules/central/journey_catalog.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = 'JOURNEY_MISSIONS = MONTH_01_MISSIONS + [\n'
replacement = 'JOURNEY_MISSIONS = [\n'

if target in text:
    text = text.replace(target, replacement)
    # Add ALL_JOURNEY_MISSIONS at the very bottom
    text += '\n\nALL_JOURNEY_MISSIONS = MONTH_01_MISSIONS + JOURNEY_MISSIONS\n'
    with open('modules/central/journey_catalog.py', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Reverted JOURNEY_MISSIONS to months 2-12 and added ALL_JOURNEY_MISSIONS!")
else:
    print("Target not found, text already adjusted or different.")
