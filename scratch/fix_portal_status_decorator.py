path = 'routers/client_portal.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

target = '''@router.get("/status")
def _serialize_study_volumes(db: Session, tenant: Tenant) -> Dict[str, Any]:'''

replacement = '''def _serialize_study_volumes(db: Session, tenant: Tenant) -> Dict[str, Any]:'''

target_status = '''def get_portal_status(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):'''

replacement_status = '''@router.get("/status")
def get_portal_status(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):'''

normalized_content = content.replace('\r\n', '\n')
if target in normalized_content and target_status in normalized_content:
    new_content = normalized_content.replace(target, replacement).replace(target_status, replacement_status)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully fixed @router.get(/status) placement")
else:
    print("Targets not found")
