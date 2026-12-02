import zipfile
import xml.etree.ElementTree as ET
import os

uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

files = [
    ('Fly_Fisherman', 'media_1795751323087_fabf8d8c.docx', 6, 3404, 0, 14, 59, 129),
    ('Rogue_Trader', 'media_1795751323090_e157c71e.docx', 5, 3438, 0, 15, 123, 190),
    ('Newsweek', 'media_1795751323087_f3f10703.docx', 4, 3406, 0, 10, 47, 119),
    ('The_Economist', 'media_1795751323087_b62fe416.docx', 3, 3436, 0, 14, 96, 196),
    ('Bottom_Line', 'media_1795751323090_bb31affe.docx', 2, 3431, 0, 9, 125, 170),
    ('WSJ', 'media_1795751323087_13bc55cf.docx', 1, 3408, 0, 16, 64, 106)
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
                blocks.append(text)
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
                    cleaned_r = [c.replace('|', '/') for c in r]
                    row_str = "| " + " | ".join(cleaned_r) + " |"
                    table_lines.append(row_str)
                    if i == 0:
                        table_lines.append("| " + " | ".join(['---'] * col_count) + " |")
                blocks.append('\n'.join(table_lines))
    return blocks

for name, fname, study_id, item_id, h_start, m1_start, m2_start, m3_start in files:
    fpath = os.path.join(uploaded_dir, fname)
    blocks = parse_docx(fpath)
    
    header = '\n\n'.join(blocks[h_start:m1_start])
    m1 = '\n\n'.join(blocks[m1_start:m2_start])
    m2 = '\n\n'.join(blocks[m2_start:m3_start])
    m3 = '\n\n'.join(blocks[m3_start:])
    
    body = header + '\n\n' + m1
    
    print(f"[{name}] Study={study_id}, Item={item_id}")
    print(f"  Header blocks={m1_start - h_start}, chars={len(header)}")
    print(f"  M1 blocks={m2_start - m1_start}, chars={len(m1)}")
    print(f"  M2 blocks={m3_start - m2_start}, chars={len(m2)}")
    print(f"  M3 blocks={len(blocks) - m3_start}, chars={len(m3)}")
    print(f"  Total Body (H+M1) chars={len(body)}")
    print(f"  Check starts: M1='{m1[:40]}...', M2='{m2[:40]}...', M3='{m3[:40]}...'")
    print()
