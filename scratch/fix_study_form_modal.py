import re

path = 'frontend/components/dashboard/marco-zero/StudyFormModal.tsx'
with open(path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Replace billing destructuring
old_billing = "const { canAccessPersonaStudy, isTrial } = useBilling();"
new_billing = """const billing = useBilling();
  const canAccessPersonaStudy = billing?.canAccessPersonaStudy ?? true;
  const isTrial = billing?.isTrial ?? false;"""

if old_billing in code:
    code = code.replace(old_billing, new_billing)
    print("Replaced billing declaration")
else:
    print("Could not find old_billing")

# 2. Remove early return `if (!isOpen || !mounted) return null;` from line ~220
old_early_return = "  if (!isOpen || !mounted) return null;\n\n  const handleLaunchPrisma"
if old_early_return not in code:
    # Try with \r\n
    old_early_return = "  if (!isOpen || !mounted) return null;\r\n\r\n  const handleLaunchPrisma"

if old_early_return in code:
    code = code.replace(old_early_return, "  const handleLaunchPrisma")
    print("Removed early return before handleLaunchPrisma")
else:
    print("Could not find old_early_return")

# 3. Before return createPortal(modalNode, document.body); ensure early return is placed
old_portal = "return createPortal(modalNode, document.body);"
new_portal = """if (!isOpen || !mounted) return null;

  return createPortal(modalNode, document.body);"""

if old_portal in code:
    code = code.replace(old_portal, new_portal)
    print("Added safe early return before createPortal")
else:
    print("Could not find old_portal")

with open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Saved StudyFormModal.tsx")
