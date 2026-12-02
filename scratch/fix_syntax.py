import glob
import os
import re

files = glob.glob(r'modules/generation/copy_chief/generators/gen_*.py')
for f in files:
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # The string got broken because of literal newline.
    # It looks like:
    # sys_prompt = self.master_persona + "
    # REGRA CRÍTICA ANTI-ALUCINAÇÃO: ...
    
    broken_pattern = r'sys_prompt = self\.master_persona \+ "\nREGRA CRÍTICA ANTI-ALUCINAÇÃO:'
    if re.search(broken_pattern, content):
        fixed_content = re.sub(broken_pattern, 'sys_prompt = self.master_persona + r"\\nREGRA CRÍTICA ANTI-ALUCINAÇÃO:', content)
        with open(f, 'w', encoding='utf-8') as file:
            file.write(fixed_content)
        print(f"Fixed {f}")
