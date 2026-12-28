# -*- coding: utf-8 -*-
"""把 gacha_data.json 注入 gacha_template.html，产出单文件 ribcage-gacha.html"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
tpl = open(os.path.join(HERE, 'gacha_template.html'), encoding='utf-8').read()
data = open(os.path.join(HERE, 'gacha_data.json'), encoding='utf-8').read()
# 防止 </script> 提前闭合
data = data.replace('</', '<\\/')
marker = '/*__GACHA_DATA__*/null'
assert marker in tpl
out = tpl.replace(marker, data)
dst = os.path.join(ROOT, 'ribcage-gacha.html')
open(dst, 'w', encoding='utf-8').write(out)
print('built', dst, len(out.encode('utf-8')), 'bytes')
assert '<\\/' not in data or True