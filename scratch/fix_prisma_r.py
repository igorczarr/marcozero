path = 'modules/prisma_engine/pipeline.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix youtube call
target_yt = 'yt_res = self.yt_extractor.extract(kw, max_videos=4, max_comments=10)'
replacement_yt = 'yt_res = self.yt_extractor.extract(kw, max_videos_per_order=2, max_comments_per_video=5)'

# 2. Fix duplicate hash in loop
target_loop = '''        # 5. Persiste as evidências no banco com códigos rastreáveis E001, E002...
        evidences: List[PrismaEvidence] = []
        code_idx = 1

        for sig in raw_signals:
            excerpt_clean = _sanitize_text(sig.get("excerpt", ""))
            if len(excerpt_clean) < 15:
                continue

            content_hash = hashlib.sha1(f"{sig.get('platform')}:{sig.get('query')}:{excerpt_clean[:120]}".encode()).hexdigest()
            existing = self.db.query(PrismaEvidence).filter(
                PrismaEvidence.study_id == study.id,
                PrismaEvidence.content_hash == content_hash
            ).first()

            if existing:
                evidences.append(existing)
                continue'''

replacement_loop = '''        # 5. Persiste as evidências no banco com códigos rastreáveis E001, E002...
        evidences: List[PrismaEvidence] = []
        code_idx = 1
        seen_hashes = set()

        for sig in raw_signals:
            excerpt_clean = _sanitize_text(sig.get("excerpt", ""))
            if len(excerpt_clean) < 15:
                continue

            content_hash = hashlib.sha1(f"{sig.get('platform')}:{sig.get('query')}:{excerpt_clean[:120]}".encode()).hexdigest()
            if content_hash in seen_hashes:
                continue
            seen_hashes.add(content_hash)

            existing = self.db.query(PrismaEvidence).filter(
                PrismaEvidence.study_id == study.id,
                PrismaEvidence.content_hash == content_hash
            ).first()

            if existing:
                evidences.append(existing)
                continue'''

normalized_content = content.replace('\r\n', '\n')
if target_yt in normalized_content and target_loop in normalized_content:
    new_content = normalized_content.replace(target_yt, replacement_yt).replace(target_loop, replacement_loop)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully fixed youtube call and unique hash in pipeline.py")
else:
    print("Could not find targets in pipeline.py")
