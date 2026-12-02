import glob
import os

files = glob.glob(r'modules/generation/copy_chief/generators/gen_*.py')
for f in files:
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # We replace the broken multiline string assignment with a proper single line assignment
    bad_part = 'sys_prompt = self.master_persona + r"\nREGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing e na Estratégia. Não invente ofertas, bônus gratuitos (mentorias, e-books, consultorias) ou preços falsos que não constem na estrutura original do produto. Seu texto deve vender exatamente o que foi repassado."'
    
    good_part = 'sys_prompt = self.master_persona + "\\nREGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing e na Estratégia. Não invente ofertas, bônus gratuitos (mentorias, e-books, consultorias) ou preços falsos que não constem na estrutura original do produto. Seu texto deve vender exatamente o que foi repassado."'
    
    # Also check if it's the version without `r` (before I ran fix_syntax.py earlier)
    bad_part_no_r = 'sys_prompt = self.master_persona + "\nREGRA CRÍTICA ANTI-ALUCINAÇÃO: Respeite ESTRITAMENTE o produto descrito no Briefing e na Estratégia. Não invente ofertas, bônus gratuitos (mentorias, e-books, consultorias) ou preços falsos que não constem na estrutura original do produto. Seu texto deve vender exatamente o que foi repassado."'
    
    fixed = False
    if bad_part in content:
        content = content.replace(bad_part, good_part)
        fixed = True
    elif bad_part_no_r in content:
        content = content.replace(bad_part_no_r, good_part)
        fixed = True
        
    if fixed:
        with open(f, 'w', encoding='utf-8') as file:
            file.write(content)
        print(f'Fixed {f}')
