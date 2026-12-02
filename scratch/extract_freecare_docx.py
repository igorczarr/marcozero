import sys
import zipfile
import xml.etree.ElementTree as ET

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

docx_path = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded\media_1794195441932_389d0c2d.docx"

with zipfile.ZipFile(docx_path) as z:
    xml_content = z.read("word/document.xml")

tree = ET.fromstring(xml_content)
w_ns = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
body = tree.find(f'{w_ns}body')

elements = []
for child in body:
    if child.tag == f'{w_ns}p':
        texts = [node.text for node in child.iter(f'{w_ns}t') if node.text]
        p_text = "".join(texts).strip()
        if p_text:
            elements.append(('p', p_text))
    elif child.tag == f'{w_ns}tbl':
        table_rows = []
        for tr in child.iter(f'{w_ns}tr'):
            row_cells = []
            for tc in tr.iter(f'{w_ns}tc'):
                tc_texts = [node.text for node in tc.iter(f'{w_ns}t') if node.text]
                cell_text = "".join(tc_texts).strip()
                row_cells.append(cell_text)
            if any(row_cells):
                table_rows.append(row_cells)
        if table_rows:
            elements.append(('table', table_rows))

print(f"Extracted elements: {len(elements)}")

md_lines = []
for el_type, val in elements:
    if el_type == 'p':
        md_lines.append(val)
    elif el_type == 'table':
        if len(val) >= 1:
            header = val[0]
            md_lines.append("| " + " | ".join(header) + " |")
            md_lines.append("| " + " | ".join(["---"] * len(header)) + " |")
            for row in val[1:]:
                padded_row = row + [""] * (len(header) - len(row))
                md_lines.append("| " + " | ".join(padded_row[:len(header)]) + " |")

full_md = "\n\n".join(md_lines)
print(f"Total markdown length: {len(full_md)} chars")

with open("scratch/freecare_raw.txt", "w", encoding="utf-8") as f:
    f.write(full_md)

print("Saved cleanly to scratch/freecare_raw.txt")
