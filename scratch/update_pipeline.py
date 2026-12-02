path = 'modules/prisma_engine/pipeline.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

target = '''            raw = briefing.raw_data or {}
            raw["study_status"] = "complete"
            raw["active_positioning"] = phase_s.get("positioning_options", [{}])[0].get("name", "")
            raw["value_proposition"] = phase_m.get("verbal_system", {}).get("value_proposition", "")
            raw["elevator_pitch"] = phase_m.get("verbal_system", {}).get("elevator_pitch_30s", "")
            briefing.raw_data = raw
            self.db.commit()'''

replacement = '''            raw = briefing.raw_data or {}
            raw["study_status"] = "complete"
            raw["study_form_submitted"] = True
            raw["study_form_submitted_at"] = datetime.now(timezone.utc).isoformat()
            raw["active_positioning"] = phase_s.get("positioning_options", [{}])[0].get("name", "")
            raw["value_proposition"] = phase_m.get("verbal_system", {}).get("value_proposition", "")
            raw["elevator_pitch"] = phase_m.get("verbal_system", {}).get("elevator_pitch_30s", "")
            briefing.raw_data = raw
            self.db.commit()

            # Força atualização imediata do StrategicMap com os novos dados do PRISMA
            from modules.central.map_engine import get_or_create_strategic_map
            tenant = self.db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
            if tenant:
                get_or_create_strategic_map(self.db, tenant, force_refresh=True)'''

# Normalize newlines for matching
normalized_content = content.replace('\r\n', '\n')
normalized_target = target.replace('\r\n', '\n')
normalized_replacement = replacement.replace('\r\n', '\n')

if normalized_target in normalized_content:
    new_content = normalized_content.replace(normalized_target, normalized_replacement)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully updated pipeline.py")
else:
    print("Could not find target in pipeline.py")
