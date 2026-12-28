# -*- coding: utf-8 -*-
"""在旧 341 格组织图集基础上，把 v6 多出的 13 个器官（图集第 18 行 1..13 列）补进去，
输出 assets/organs_atlas_354.png（320×288，20×18 格，16px/格）。
素材来源：RibCage-Organ-Book-6.html 内嵌的器官贴图 data URI。
"""
import re, json, base64, io, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC_HTML = '/Users/justinhou/Downloads/RibCage-Organ-Book-6.html'

v6 = json.load(open(os.path.join(HERE, 'source_data_v6.json'), encoding='utf-8'))
v9map = json.load(open(os.path.join(HERE, 'source_data.json'), encoding='utf-8'))['atlas.json']['map']
amap = v6['atlas.json']['map']
cols, rows, cell = v6['atlas.json']['cols'], v6['atlas.json']['rows'], v6['atlas.json']['cell']
assert (cols, rows, cell) == (20, 18, 16)

h = open(SRC_HTML, encoding='utf-8', errors='replace').read()
pairs = dict(re.compile(r'"([A-Za-z0-9_\-/\.]+)":"(data:image/[a-z]+;base64,[A-Za-z0-9+/=]+)"').findall(h))

new_orgs = [o for o in v6['organs.json'] if o['id'] not in v9map]
print('new organs:', len(new_orgs))

atlas = Image.open(os.path.join(ROOT, 'assets', 'organs_atlas.png')).convert('RGBA')
assert atlas.size == (cols * cell, rows * cell), atlas.size

for o in new_orgs:
    x, y = amap[o['id']]
    assert cell == 16
    # 目标格必须是空的（旧图集里没用到的格子）
    box = (x * cell, y * cell, x * cell + cell, y * cell + cell)
    if atlas.crop(box).getbbox() is not None:
        raise SystemExit('cell not empty: %s at %s' % (o['id'], (x, y)))
    uri = pairs[o['texture']]
    im = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert('RGBA')
    assert im.size == (16, 16), (o['id'], im.size)
    px = im.load()
    for yy in range(16):
        for xx in range(16):
            r, g, b, a = px[xx, yy]
            if (r, g, b) == (255, 255, 255):   # 白底抠成透明（与旧图集同款处理）
                px[xx, yy] = (0, 0, 0, 0)
    atlas.paste(im, (x * cell, y * cell))

dst = os.path.join(ROOT, 'assets', 'organs_atlas_354.png')
atlas.save(dst)
print('written', dst, os.path.getsize(dst), 'bytes')
# 统计占用格
used = sum(1 for yy in range(rows) for xx in range(cols) if atlas.crop((xx*cell, yy*cell, xx*cell+cell, yy*cell+cell)).getbbox() is not None)
print('non-empty cells:', used)