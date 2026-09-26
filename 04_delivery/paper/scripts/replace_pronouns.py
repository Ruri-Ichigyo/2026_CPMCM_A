import re
from pathlib import Path

def process_file(p):
    text = p.read_text(encoding='utf-8')
    
    # 手动处理一些特定的短语，使其更符合学术口吻
    replacements = [
        (r'让我们看到', r'从而清晰展示了'),
        (r'让我们一步步看清了', r'使研究能够逐步分析'),
        (r'提醒我们', r'表明'),
        (r'我们要做的', r'本文的'),
        (r'我们要用', r'本文采用'),
        (r'我们要固定', r'本文固定'),
        (r'我们需要在', r'本文需要在'),
        (r'我们要评价', r'本文评估'),
        (r'我们死死按住', r'本文固定住'),
        (r'我们再去', r'本文再去'),
        (r'我们', r'本文'),
        (r'本文的们', r'本文'), # 防呆
    ]
    
    for old, new in replacements:
        text = re.sub(old, new, text)
        
    p.write_text(text, encoding='utf-8')

base = Path('04_delivery/paper/sections')
for file in base.glob('*.typ'):
    process_file(file)

print("Replacement complete.")
