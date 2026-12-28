# 检索胸腔数据 · RibCage Gacha

《RibCage Organ Book》的衍生小游戏页面：器官抽卡收集（五档稀有度 350 件器官 + 肿瘤科随机词条标本）。
纯静态页面，无后端、无构建依赖，放到任意静态目录即可运行。

- **入口**：`index.html`（单文件页面，数据与逻辑都内联）
- **素材**：`assets/`（8 张 PNG：器官图集 20×18 格、5 档品质卡面、肿瘤科红卡面、胸腔插画 `rib_art.png`）
- **存档**：浏览器 `localStorage`，键名 `ribcage_gacha_v1`，与《RibCage Organ Book》主站的存储互不影响；换页面路径即新进度。

## 挂到主站的建议方式

1. 把整个 `gacha/` 目录复制到主站仓库根目录（与 `index.html` 同级）。
2. 主站导航里加一个入口，例如：`<a href="./gacha/">检索胸腔数据 · 抽卡</a>`。
3. 若主站不托管子目录，也可把 `gacha/` 改成任何路径，页面内全部为相对路径，无需改代码。

合并后的访问地址形如：`https://<主站域名>/gacha/`。

## 玩法与规则速览

- 350 件器官五档：N 普通 51.7% / R 稀有 32% / SR 精英 12% / SSR 史诗 4% / UR 神话 0.3%；单抽 10 肋魂、十连 90 肋魂。
- 肿瘤科：每个卡位 0.6% 概率切出肿瘤标本顶替该格器官；沿用原版 4 种肿瘤贴图（肿瘤 / 寄生肿瘤 / 玫瑰肿瘤 / 未成型肿瘤），3 条随机词条（−3 ~ +8），合计决定品质（≤3 N / 4–6 R / 7–9 SR / 10–12 SSR / ≥13 UR）。
- 肿瘤标本进「肿瘤科」图鉴（全部档位、可无限收录、按档统计），回收价 = 同档器官 2 倍，每种肿瘤至少保留 1 块。
- 挂机「大世界计算机解析中」：每 6 秒 +1 肋魂，离线累积上限 4800（8 小时）。

## 关于源码（可选）

`src/` 只是方便后续维护的构建源码，不参与页面运行：

```bash
cd gacha/src
python3 build_gacha.py        # source_data_v6.json → gacha_data.json
python3 build_gacha_site.py   # gacha_data.json + gacha_template.html → ../index.html
```

- `source_data_v6.json`：从原版器官书（v6）导出的器官 / 属性 / 羁绊 / 图集坐标数据。
- `gacha_template.html`：模板；`gacha_data.json`：注入用数据。
- 器官图标、卡面、肿瘤贴图均取自原版素材，未重绘；胸腔像素插画 `rib_art.png` 为站长绘制并提供。

## 致谢

- 器官数据、图集与设定来自《RibCage Organ Book》。
- 像素字体：zpix、Silkscreen（jsDelivr CDN，加载失败时回退系统字体）。
