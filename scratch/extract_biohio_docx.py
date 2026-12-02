import docx

doc = docx.Document("C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.user_uploaded/media_1794192182943_79950dac.docx")

paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
print(f"Total non-empty paragraphs: {len(paragraphs)}")

full_docx_text = "\n\n".join(p.text for p in doc.paragraphs)
print(f"Total docx text length: {len(full_docx_text)} chars")

# Also check tables in docx
tables = doc.tables
print(f"Total tables: {len(tables)}")

with open("scratch/biohio_raw.txt", "w", encoding="utf-8") as f:
    f.write(full_docx_text)

print("Saved to scratch/biohio_raw.txt")
