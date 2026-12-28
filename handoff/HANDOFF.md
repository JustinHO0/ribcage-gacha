# 《检索胸腔数据 · RibCage Gacha》交接说明

目标：把抽卡小游戏作为一个独立页面并进主站 `Yorunina/ribcage-organ-book`，合完后访问地址形如
`https://yorunina.github.io/ribcage-organ-book/gacha/`。

主站是纯静态站（Pages 直接从 `main` 根目录发布，根目录已有 `index.html`、`app.js`、`mc/`、`generated/` 等），
所以**不需要改任何构建配置**，只要在仓库根目录多一个 `gacha/` 文件夹就能被访问到。

---

## 1. 交接包内容（本目录）

```
handoff/
├─ HANDOFF.md                    ← 本文件（给你/给作者看的交接说明，不必进仓库）
├─ ribcage-gacha-handoff.zip     ← 可直接发给作者的压缩包（内容 = 下面 gacha/ 整个目录）
└─ gacha/                        ← 整个目录复制进主站仓库根目录即可
   ├─ index.html                 ← 页面本体（单文件，约 197 KB，数据/样式/脚本全内联）
   ├─ assets/                    ← 8 张 PNG（共约 130 KB）
   │   ├─ organs_atlas_354.png   ← 器官图集 20×18 格（16px/格，取自原版图集）
   │   ├─ rib_art.png            ← 首页圆罩的胸腔像素插画
   │   ├─ card_N/R/SR/SSR/UR.png ← 五档品质卡面
   │   └─ card_TUM.png           ← 肿瘤科红卡面
   ├─ README.md                  ← 页面说明、玩法规则、致谢、重建方法
   └─ src/                       ← 可选：构建源码（不参与运行，作者不想收可删）
       ├─ build_gacha.py / build_gacha_site.py
       ├─ gacha_template.html / gacha_data.json
       └─ source_data_v6.json    ← 从原版器官书导出的数据（1.2 MB）
```

- 页面内资源**全部是相对路径**（`assets/xxx.png`），放进任何子目录都不用改代码；已实测从 `gacha/` 子目录打开 0 报错、0 裂图。
- 已用 `src/` 重新构建过一遍，产出的 `index.html` 与当前成品**逐字节一致**，说明源码包是自洽的。
- 唯一的外部依赖是像素字体（zpix / Silkscreen，走 jsDelivr CDN），加载失败会自动回退系统字体，不影响使用。
- 如果作者连 `src/` 也不想收：只保留 `gacha/index.html` + `gacha/assets/` + `gacha/README.md` 即可，页面照样跑。

---

## 2. 推荐交接方式（三选一）

### 方式 A：Fork 主站 → 开分支 → 提 PR（最推荐，留痕、可审阅、可回滚）

1. 在 GitHub 打开 `Yorunina/ribcage-organ-book` 点 **Fork**（fork 到 `JustinHO0/ribcage-organ-book`）。
2. 克隆你的 fork，新建分支，把 `handoff/gacha/` 整个复制到仓库根目录：

```bash
git clone https://github.com/JustinHO0/ribcage-organ-book.git
cd ribcage-organ-book
git checkout -b add-gacha-page
cp -R /Users/justinhou/DoubaoWork/chats/2026-12-27/new-chat-4/handoff/gacha ./gacha
git add gacha && git commit -m "Add 检索胸腔数据 (gacha mini-game) page under /gacha/"
git push -u origin add-gacha-page
```

3. 在 GitHub 上按提示 **Compare & pull request**，目标仓库选 `Yorunina/ribcage-organ-book` 的 `main`。
4. PR 里**默认只新增 `gacha/` 目录、不改主站任何现有文件**（零冲突、零风险）；导航入口让作者加，或在 PR 评论里附上建议代码（见 §4）。
5. 等作者 review / 合并。合并后 Pages 约 1 分钟自动生效。

> 如果作者愿意直接给你仓库写权限（repo → Settings → Collaborators 加 `JustinHO0`），也可直接在 `main` 上建分支提交同样的 commit 再提 PR，流程一样。

### 方式 B：把 zip 发给作者，让作者自己放

把 `ribcage-gacha-handoff.zip` 发给主站作者，附 §4 那段话。作者解压后把 `gacha/` 放到仓库根目录提交即可，一分钟搞定。

### 方式 C：只交换仓库链接

告诉作者：「源码在 `https://github.com/JustinHO0/ribcage-gacha`，线上预览 `https://justinho0.github.io/ribcage-gacha/`；把根目录 `ribcage-gacha.html` 改名为 `gacha/index.html`，再把 `assets/` 里被引用的 8 张图放到 `gacha/assets/` 即可（仓库里的 `handoff/gacha/` 目录已经按这个结构放好了，直接整个拷走就行）。」

---

## 3. PR 标题 / 正文模板

**标题**

```
Add 「检索胸腔数据」 gacha mini-game page under /gacha/
```

**正文**

```markdown
### 这是什么
基于《RibCage Organ Book》器官数据做的衍生抽卡收集小游戏「检索胸腔数据 · RibCage Gacha」，
以独立静态页面的形式新增在 `/gacha/` 下，合完后访问 `https://yorunina.github.io/ribcage-organ-book/gacha/`。

### 改动内容（纯新增，不改现有文件）
- `gacha/index.html`：单文件页面（HTML/CSS/JS/数据全内联，约 197 KB）
- `gacha/assets/`：8 张 PNG（≈130 KB）——器官图集 20×18 格、5 档品质卡面、肿瘤科红卡面、胸腔插画 `rib_art.png`（站长提供）
- `gacha/README.md`：玩法规则、素材来源与致谢、构建说明
- `gacha/src/`（可选）：构建源码（`python3 build_gacha.py && python3 build_gacha_site.py` 可逐字节复现 `index.html`），不想收可直接删

### 特性
- 350 件器官、五档稀有度（N/R/SR/SSR/UR）、十连保底 / 新手十连 / UR 保底 / 主刀特供自选、图鉴里程碑、重复器官回收
- 肿瘤科：沿用原版 4 种肿瘤贴图，每个卡位 0.6% 概率切出随机词条标本（3 条词条、−3~+8、合计定品质），全部档位进图鉴、分档统计、可回收
- 挂机收益「大世界计算机解析中」、图鉴 / 抽卡记录 / 概率公示
- 页面内资源全为相对路径，离线可跑；唯一外链是 jsDelivr 上的像素字体（失败会回退系统字体）
- 独立存档：`localStorage` 键 `ribcage_gacha_v1`，不与主站任何数据冲突

### 入口（由主站决定加不加 / 加在哪）
- 最省事：主站 `index.html` 的 `<header class="top">` 或首页 `nav.portals` 里加一个普通链接：
  `<a href="./gacha/">检索胸腔数据</a>`（或整页跳转 `./gacha/`）
- 若希望像「器官图鉴 / 胸腔构筑」那样成为站内一个 tab：可以在新 tab 的视图里用 `iframe` 内嵌 `./gacha/index.html`

### 预览
在线预览（合并前）：https://justinho0.github.io/ribcage-gacha/

### 回滚
删除 `gacha/` 目录、撤掉入口链接即可，不影响主站其它功能。
```

---

## 4. 发给作者的一段话（可直接复制）

> 大佬好～之前你同意我把《RibCage Organ Book》的衍生抽卡小游戏「检索胸腔数据」并进主站作为一个页面，我把它整理好了：
> - 在线预览：https://justinho0.github.io/ribcage-gacha/
> - 交接包（解压后整个 `gacha/` 目录放进主站仓库根目录即可）：`ribcage-gacha-handoff.zip`
> - 结构：`gacha/index.html`（单文件页面）+ `gacha/assets/`（8 张 PNG：原版器官图集、卡面、你之前给的胸腔插画 rib_art.png）+ `gacha/README.md`（规则/来源/致谢）+ 可选的 `gacha/src/`（构建源码，不要可删）
> - 页面内全是相对路径，放子目录即可访问 `/gacha/`；存档用独立 key，不会碰主站数据；不改主站任何现有文件。
> - 入口你决定：主站导航里加个 `<a href="./gacha/">检索胸腔数据</a>` 就行，或者想要站内 tab + iframe 我也可以配合改。
> 有需要调整的（路径名、文案、把抽卡做成主站内 tab 等）随时说。

---

## 5. 需要和作者确认的点

1. **路径和名字**：用 `gacha/` 还是别的（如 `draw/`、`trials/`），确认后我改好再交也不迟（页面内都是相对路径，改名零成本）。
2. **入口形式**：主站外链跳转 / 站内 tab + iframe / 只给 URL 不做入口。
3. **`src/` 收不收**：收了方便以后按规则调数值（掉率、回收价、保底等都在 `build_gacha.py` 里），不收就删。
4. **字体外链**：jsDelivr 的 zpix / Silkscreen 能不能接受；不能的话我可以把字体内嵌进 `assets/`（体积会多几百 KB）或干脆只留系统字体回退。
5. **署名与来源**：`gacha/README.md` 已写明「器官数据、图集与设定来自《RibCage Organ Book》；胸腔像素插画由站长绘制提供」，看作者要不要改成主站统一的写法。

---

## 6. 合并后的自检清单（谁合谁跑一遍）

- [ ] 打开 `https://yorunina.github.io/ribcage-organ-book/gacha/`：页面正常、无裂图（8 张图全部加载）
- [ ] 抽一次单抽 / 一次十连：结果浮层正常，点卡片能展开详情
- [ ] 图鉴页：顶部「肿瘤科 · 变异标本」区块正常（空态有提示文案），350 器官网格正常
- [ ] 切回主站原有页面（器官图鉴 / 胸腔构筑 / 器官羁绊 / 构筑攻略）：功能不受影响
- [ ] 手机宽度（~390px）下打开一次：首页 HUD 三张卡、图鉴分档筛选、详情弹窗不溢出
- [ ] 浏览器控制台无报错

## 7. 存档说明（可能被问到）

- 旧地址 `justinho0.github.io/ribcage-gacha/` 的进度和新地址 `yorunina.github.io/ribcage-organ-book/gacha/` 的进度**互相独立**（`localStorage` 按域名隔离），新地址从 0 开始。
- 旧地址可以保留不动，或者你愿意的话也可以之后把旧仓库首页改成跳转到新地址（可选，不影响主站）。

## 8. 我可以继续帮你做的

- 直接帮你 **fork 主站并提交 PR**（用 GitHub Desktop 的登录凭据调 API：建 fork、建分支、上传 `gacha/`、开 PR，PR 正文用 §3 模板）——需要你确认「可以执行」。
- 按作者要求把页面改成**站内 tab（iframe 嵌入主站视图）**、改路径名、内嵌字体。
- 把 zip 通过飞书发给作者（如果走飞书，我可以直接发文件或在线文档）。