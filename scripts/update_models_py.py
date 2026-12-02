import os

path = os.path.join(os.getcwd(), 'database', 'models.py')
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

target = "from database.marco_zero_models import LibraryItem, LibraryAsset, LibraryUsageRecord, Opportunity, ContentAsset, IntegrationStatus, PrismaEvidence"
replacement = "from database.marco_zero_models import LibraryItem, LibraryAsset, LibraryUsageRecord, Opportunity, ContentAsset, IntegrationStatus, PrismaEvidence, LibraryItemStudy"

if target in content:
    content = content.replace(target, replacement, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Updated database/models.py")
else:
    print("Target not found in database/models.py")
