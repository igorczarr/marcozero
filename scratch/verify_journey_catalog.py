from modules.central.journey_catalog import PHASES, MONTH_01_META, MONTH_01_MISSIONS, JOURNEY_MISSIONS

print("PHASES count:", len(PHASES))
print("Phase 1 name:", PHASES[0]["name"])
print("MONTH_01_META theme:", MONTH_01_META["theme"])
print("MONTH_01_MISSIONS count:", len(MONTH_01_MISSIONS))
print("JOURNEY_MISSIONS count:", len(JOURNEY_MISSIONS))

assert len(MONTH_01_MISSIONS) == 12, f"Expected 12, got {len(MONTH_01_MISSIONS)}"
assert len(JOURNEY_MISSIONS) == 144, f"Expected 144 (12 months x 12 missions), got {len(JOURNEY_MISSIONS)}"

print("Codes in Month 1:")
for m in MONTH_01_MISSIONS:
    print(f" - {m['code']} (wk={m['week']}, role={m['help']['mission_role']}): {m['title']}")
