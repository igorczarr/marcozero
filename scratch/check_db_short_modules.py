import json

with open('scratch/studies_detail.json', 'r', encoding='utf-8') as f:
    studies = json.load(f)

print(f"Total studies: {len(studies)}")

# Let's inspect studies with short M3 (< 2000 chars)
short_m3 = [s for s in studies if s['p_len'] < 2000]
print(f"\nStudies with Módulo 3 < 2000 chars ({len(short_m3)}):")
for s in short_m3:
    print(f"  Study {s['study_id']}: {s['study_title']} (M3 len: {s['p_len']} chars)")

# Let's inspect studies with short M1 (< 3000 chars)
short_m1 = [s for s in studies if s['b_len'] < 3000]
print(f"\nStudies with Módulo 1 < 3000 chars ({len(short_m1)}):")
for s in short_m1:
    print(f"  Study {s['study_id']}: {s['study_title']} (M1 len: {s['b_len']} chars)")

# Studies without Carta number in metadata
no_carta = [s for s in studies if not s['s_meta'].get('letter_number') and not s['li_meta'].get('letter_number')]
print(f"\nStudies without 'letter_number' in metadata: {len(no_carta)}")
