import zipfile
import xml.etree.ElementTree as ET
import os

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [
    ('Fly_Fisherman', 'media_1795751323087_fabf8d8c.docx', 6, 3404),
    ('Rogue_Trader', 'media_1795751323090_e157c71e.docx', 5, 3438),
    ('Newsweek', 'media_1795751323087_f3f10703.docx', 4, 3406),
    ('The_Economist', 'media_1795751323087_b62fe416.docx', 3, 3436),
    ('Bottom_Line', 'media_1795751323090_bb31affe.docx', 2, 3431),
    ('WSJ', 'media_1795751323087_13bc55cf.docx', 1, 3408)
]

def get_text(node):
    return ''.join(node.itertext()).strip()

def parse_docx(docx_path):
    with zipfile.ZipFile(docx_path) as docx:
        xml_content = docx.read('word/document.xml')
    root = ET.fromstring(xml_content)
    body = root.find(f'{{{W_NS}}}body')
    
    blocks = []
    for child in body:
        tag = child.tag
        if tag == f'{{{W_NS}}}p':
            text = get_text(child)
            if text:
                blocks.append(('p', text))
        elif tag == f'{{{W_NS}}}tbl':
            rows = []
            for tr in child.findall(f'{{{W_NS}}}tr'):
                cells = []
                for tc in tr.findall(f'{{{W_NS}}}tc'):
                    cell_text = ' '.join(get_text(p) for p in tc.findall(f'{{{W_NS}}}p')).strip()
                    cells.append(cell_text)
                rows.append(cells)
            if rows:
                col_count = max(len(r) for r in rows)
                table_lines = []
                for i, r in enumerate(rows):
                    r += [''] * (col_count - len(r))
                    # escape pipe in cells
                    cleaned_r = [c.replace('|', '/') for c in r]
                    row_str = "| " + " | ".join(cleaned_r) + " |"
                    table_lines.append(row_str)
                    if i == 0:
                        table_lines.append("| " + " | ".join(['---'] * col_count) + " |")
                blocks.append(('tbl', '\n'.join(table_lines)))
    return blocks

for name, fname, study_id, item_id in files:
    fpath = os.path.join(uploaded_dir, fname)
    blocks = parse_docx(fpath)
    print(f"=== {name} ===")
    print(f"Total blocks: {len(blocks)}")
    
    # Let's inspect potential boundaries:
    for idx, (btype, text) in enumerate(blocks):
        first_line = text.splitlines()[0] if text else ''
        if any(w in first_line.upper() for w in ['MÓDULO', 'MODULO', 'DEBRIEFING', 'TRANSCRIÇÃO', 'APLICAÇÃO PRÁTICA', '01 —', '02 —', '03 —', '01  ', '02  ', '03  ']):
            if btype == 'p' and len(first_line) < 100:
                print(f"  [{idx:3d}] {first_line}")
    print()
