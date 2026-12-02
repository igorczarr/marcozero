import docx

doc_path = r'C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.user_uploaded/media_1795133081852_7f0a5951.docx'
doc = docx.Document(doc_path)

print(f"Total paragraphs: {len(doc.paragraphs)}")
print(f"Total tables: {len(doc.tables)}")

sample_paras = [p.text for p in doc.paragraphs[:15] if p.text.strip()]
print("\nSample paragraphs:")
for p in sample_paras:
    print(" -", p)
