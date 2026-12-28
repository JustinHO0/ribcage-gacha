# -*- coding: utf-8 -*-
"""构建《胸腔盲盒》抽卡站数据：source_data_v6.json（RibCage-Organ-Book-6 全集 354 件） -> gacha_data.json"""
import json, re, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(HERE, 'source_data_v6.json'), encoding='utf-8'))
O = src['organs.json']
atlas = src['atlas.json']
assert len(O) == 354, len(O)

# 五档稀有度（配色对应新卡面 1→5：棕 / 绿 / 青蓝 / 靛紫 / 金；肿瘤科专用卡面为红）
TIERS = [
    {'id': 'N',   'name': '普通', 'color': '#8b7c70', 'stars': 1, 'rate': 0.517, 'recycle': 3},
    {'id': 'R',   'name': '稀有', 'color': '#4d8a55', 'stars': 2, 'rate': 0.320, 'recycle': 8},
    {'id': 'SR',  'name': '精英', 'color': '#3f80b4', 'stars': 3, 'rate': 0.120, 'recycle': 30},
    {'id': 'SSR', 'name': '史诗', 'color': '#7c69b0', 'stars': 4, 'rate': 0.040, 'recycle': 150},
    {'id': 'UR',  'name': '神话', 'color': '#b9832a', 'stars': 5, 'rate': 0.003, 'recycle': 800},
]
TIDX = {t['id']: i for i, t in enumerate(TIERS)}

def tier_of(r):
    if r <= 0: return 'N'
    if r <= 2: return 'R'
    if r == 3: return 'SR'
    if r == 4: return 'SSR'
    return 'UR'

def clean(s):
    return re.sub(r'§.', '', str(s)).strip()

GROUPS = {
    'nature': '自然', 'ender': '末影', 'nether': '下界', 'factory': '工厂', 'machine': '机械',
    'magic': '魔法', 'food': '食物', 'infected': '感染', 'plants': '植物', 'relics': '遗物',
    'rose': '玫瑰', 'legend': '传说', 'misc': '其它',
}
GROUP_ORDER = ['nature', 'ender', 'nether', 'factory', 'machine', 'magic', 'food', 'infected',
               'plants', 'relics', 'rose', 'legend', 'misc']
GIDX = {g: i for i, g in enumerate(GROUP_ORDER)}

# 羁绊（v6：植物 24 件、食物 30 件、自然 109 件）
BOND_COLORS = {
    'infected': '#d9726a', 'nether': '#e07a4f', 'giant': '#c9a227', 'machine': '#67dbc1',
    'plant': '#7dd87d', 'nature': '#9bc27a', 'revolution': '#ff9d5c', 'food': '#e0b169',
    'magic': '#b69bea', 'factory': '#d4a05a', 'relics': '#e7b45f', 'ender': '#9a7bff', 'rose': '#ff7eb6',
}
organ_bonds = collections.defaultdict(list)
bonds = []
for b in src['bonds.json']:
    sid = b['tag'].split(':')[-1]
    assert sid in BOND_COLORS, sid
    bonds.append({'id': sid, 'name': b['name'], 'color': BOND_COLORS[sid]})
    for oid in b.get('organs', []):
        organ_bonds[oid].append(sid)

score_names = {k.split(':')[-1]: v.get('name', k) for k, v in src['scores.json'].items()}

amap = atlas['map']
assert len(amap) == 354, len(amap)

# 原版 4 种肿瘤不再作为固定器官，改由「肿瘤科」随机生成（贴图仍取自图集同一格）
TUMOR_KIND_IDS = ['kubejs:tumor', 'kubejs:parasitic_tumor', 'kubejs:rosy_tumor', 'kubejs:unformed_tumor']

# 原版数据里没汉化的器官名手动修正（cornucopia → 山羊角）
NAME_OVERRIDES = {
    'cornucopia:cornucopia': '山羊角',
}

organs = []
for v in O:
    if v['id'] in TUMOR_KIND_IDS:
        continue
    assert v['group'] in GROUPS, (v['id'], v['group'])
    eff = []
    for x in (v.get('effectsResolved') or v.get('effects') or []):
        x = re.sub(r'^[\s★]+', '', clean(x)).strip()
        if x: eff.append(x)
    eff = eff[:3]
    r = v['rank'] if v.get('rank') is not None else -1   # 4 件无稀有度的原版肿瘤器官归 N
    pos = amap[v['id']]
    organs.append({
        'i': v['id'], 'n': NAME_OVERRIDES.get(v['id'], v['name']), 'g': v['group'], 'r': r, 't': tier_of(r),
        'f': '；'.join(v.get('flavor') or []),
        'e': eff,
        's': {k.split(':')[-1]: val for k, val in (v.get('scores') or {}).items()},
        'x': pos[0], 'y': pos[1],
        'b': organ_bonds.get(v['id'], []),
    })

for o in organs:
    assert 'cornucopia' not in o['n'], o['i']
    assert not re.search(r'[A-Za-z]', o['n']), ('untranslated name', o['i'], o['n'])
organs.sort(key=lambda o: (-TIDX[o['t']], GIDX[o['g']], o['n']))

# ------------------------------------------------------------
# 肿瘤科：沿用原版 4 种肿瘤贴图（肿瘤 / 寄生肿瘤 / 玫瑰肿瘤 / 未成型肿瘤）
# 每块标本带 3 条随机词条（未成型只有 2 条有效 + 未知），每条数值 -3 ~ +8 可正可负；
# 三条数值合计决定品质（≤3 N / 4–6 R / 7–9 SR / 10–12 SSR / ≥13 UR）；
# 抽卡时每个卡位 0.2% 顶替成肿瘤标本；全部档位都收录进肿瘤科图鉴（按档位统计），回收价 = 同档器官 2 倍。
# ------------------------------------------------------------
# 词条池：从器官属性里挑出适合当「效率类词条」的 26 项
TUMOR_AFFIX_POOL = [
    'filtration', 'breath_recovery', 'nutrition', 'nerves', 'strength', 'health',
    'breath_capacity', 'detoxification', 'speed', 'endurance', 'luck', 'defense',
    'digestion', 'metabolism', 'fire_resistant', 'knockback_resistant', 'water_breath',
    'swim_speed', 'impact_resistant', 'attack_dodge', 'crit_chance', 'crit_damage',
    'jump_height', 'climbing', 'photosynthesis', 'flying_speed',
]
# 单条词条数值的权重表：(数值, 权重)。-3 ~ +8，不含 0；6 以上越往上越少见
AFFIX_VALUE_WEIGHTS = [(-3, 10), (-2, 10), (-1, 10), (1, 10), (2, 10), (3, 10), (4, 10), (5, 10), (6, 8), (7, 2), (8, 1)]
TUMOR_SUM_MAX = [3, 6, 9, 12]   # 合计上界 → N / R / SR / SSR，其余 UR
WARD_MIN_TIER = 0               # 全部档位（N/R/SR/SSR/UR）都收录进肿瘤科图鉴，按档位统计收集度
# rand: 从词条池随机抽几条；third: 第三条固定词条（'' 无 / 'rosy' 玫瑰化 / '__unknown' 未知无效）
TUMOR_KINDS = [
    {'id': 'tumor',          'n': '肿瘤',       'f': '被恶意包裹的肉团',   'w': 0.35, 'rand': 3, 'third': ''},
    {'id': 'parasitic_tumor', 'n': '寄生肿瘤',   'f': '予你期望，决我存亡', 'w': 0.30, 'rand': 3, 'third': ''},
    {'id': 'rosy_tumor',     'n': '玫瑰肿瘤',   'f': '吾欲寻音，可奏一曲？', 'w': 0.20, 'rand': 2, 'third': 'rosy'},
    {'id': 'unformed_tumor', 'n': '未成型肿瘤', 'f': '它的未来尚不可知',   'w': 0.15, 'rand': 2, 'third': '__unknown'},
]
for k in TUMOR_KINDS:
    k['x'], k['y'] = amap['kubejs:' + k['id']]
assert abs(sum(k['w'] for k in TUMOR_KINDS) - 1) < 1e-9
assert 'rosy' in score_names
assert len({(k['x'], k['y']) for k in TUMOR_KINDS}) == 4

# 精确卷积算「合计 → 品质」的占比（%），写进数据供站内概率公示
def _conv(a, b):
    out = collections.Counter()
    for x, px in a.items():
        for y, py in b.items():
            out[x + y] += px * py
    return out

_vw = dict(AFFIX_VALUE_WEIGHTS); _vt = sum(_vw.values())
_v1 = {k: v / _vt for k, v in _vw.items()}
_v2 = _conv(_v1, _v1); _v3 = _conv(_v2, _v1)

def _sum_tier(s):
    for i2, m2 in enumerate(TUMOR_SUM_MAX):
        if s <= m2: return i2
    return 4

_tw = [0.0] * 5
for k in TUMOR_KINDS:
    # 未成型第三条「未知」无效不计值 → 只有 2 个数值；玫瑰肿瘤第三条「玫瑰化」同样取随机数值 → 3 个数值
    d = _v2 if k['third'] == '__unknown' else _v3
    for sm, pr in d.items():
        _tw[_sum_tier(sm)] += k['w'] * pr
_tot = sum(_tw)
tumor_tier_dist = [round(x / _tot * 100, 1) for x in _tw]

econ = {
    'startCoins': 300,
    'daily': 100,
    'cost': {'single': 10, 'ten': 90},
    'pityUR': 60,          # 60 抽内必出 UR
    'pickEvery': 100,      # 每累计 100 抽得 1 次自选
    # 图鉴里程碑（350 件版）
    'milestones': [[5, 50], [15, 100], [30, 200], [50, 350], [80, 600], [120, 900],
                   [160, 1300], [200, 1800], [250, 2500], [300, 3500], [350, 8000]],
    'tumorRate': 0.002,          # 每个卡位 0.2% 顶替成肿瘤科标本
    'tumorSumMax': TUMOR_SUM_MAX,
    'tumorValueWeights': [list(x) for x in AFFIX_VALUE_WEIGHTS],
    'tumorTierDist': tumor_tier_dist,   # 各品质占肿瘤比（%）
    'wardMinTier': WARD_MIN_TIER,
    'tumorRecycle': {t['id']: t['recycle'] * 2 for t in TIERS},   # 肿瘤回收价 = 同档器官 2 倍
    'idlePerMin': 10,            # 挂机：每分钟 10 肋魂（每 6 秒 +1）
    'idleCapHours': 8,           # 挂机最多囤 8 小时
}

for k in TUMOR_AFFIX_POOL:
    assert k in score_names, k
assert all(k['n'] not in {o['n'] for o in organs} for k in TUMOR_KINDS)
for o in organs:
    assert 0 <= o['x'] < atlas['cols'] and 0 <= o['y'] < atlas['rows'], o['i']

out = {
    'tiers': TIERS,
    'econ': econ,
    'groups': {g: GROUPS[g] for g in GROUP_ORDER if any(o['g'] == g for o in organs)},
    'groupOrder': [g for g in GROUP_ORDER if any(o['g'] == g for o in organs)],
    'bonds': bonds,
    'scoreNames': score_names,
    'atlas': {'cols': atlas['cols'], 'rows': atlas['rows'], 'cell': atlas['cell']},
    'organs': organs,
    'tumorKinds': TUMOR_KINDS,
    'tumorAffixPool': TUMOR_AFFIX_POOL,
}
dst = os.path.join(HERE, 'gacha_data.json')
json.dump(out, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# 校验
cnt = collections.Counter(o['t'] for o in organs)
assert sum(cnt.values()) == 350, cnt
assert abs(sum(t['rate'] for t in TIERS) - 1.0) < 1e-9
for t in TIERS: assert cnt[t['id']] > 0, t['id']
assert len(set(o['i'] for o in organs)) == 350
assert len(set((o['x'], o['y']) for o in organs)) == 350
print('gacha_data.json written:', os.path.getsize(dst), 'bytes;', dict(cnt), 'groups', len(out['groups']), 'bonds', len(bonds))
print('tumor kinds:', [(k['id'], k['n'], k['w'], k['rand'], k['third'] or '-', (k['x'], k['y'])) for k in TUMOR_KINDS])
print('tumor tier dist (N/R/SR/SSR/UR):', tumor_tier_dist)
print('sample:', json.dumps(organs[0], ensure_ascii=False)[:240])
print('scoreNames n:', len(score_names), 'no-effect:', sum(1 for o in organs if not o['e']), 'no-flavor:', sum(1 for o in organs if not o['f']))