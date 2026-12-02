import docx

doc_path = r"C:/Users/igorc/.gemini/antigravity/brain/47b2b713-6b2d-453c-9d68-d4fdecd3dc4b/.user_uploaded/media_1795036628930_01cbd7e9.docx"

doc = docx.Document(doc_path)
print(f"Total paragraphs: {len(doc.paragraphs)}")
print(f"Total tables: {len(doc.tables)}")

full_doc_text = []

# Iterate over block-level elements (paragraphs and tables) in document order
for element in doc.element.body:
    if element.tag.endswith('p'):
        p = docx.text.paragraph.Paragraph(element, doc)
        txt = p.text.strip()
        if txt:
            full_doc_text.append(txt)
    elif element.tag.endswith('tbl'):
        table = docx.table.Table(element, doc)
        full_doc_text.append("\n[TABELA]")
        for row in table.rows:
            row_cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
            full_doc_text.append(" | ".join(row_cells))
        full_doc_text.append("[FIM DA TABELA]\n")

all_content = "\n\n".join(full_doc_text)
print(f"Extracted content length: {len(all_content)}")

with open('scratch/carta_22_from_docx.txt', 'w', encoding='utf-8') as f:
    f.write(all_content)

print("Saved scratch/carta_22_from_docx.txt successfully!")
