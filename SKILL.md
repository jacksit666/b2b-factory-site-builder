---
name: b2b-factory-site-builder
description: >-
  End-to-end guided workflow for small factories, OEM manufacturers, and 1-2 person
  foreign-trade teams to build and launch a zero-monthly-cost overseas B2B inquiry
  website using Astro, Tailwind CSS, Formspree, GA4, GitHub (SSH), and Cloudflare
  Workers Static Assets / Pages. Includes an offline interactive HTML progress
  dashboard (dashboard.html), a drag-and-drop local material inbox with automatic
  messy-filename standardization and media compression, aesthetic benchmark
  extraction, and strict desktop+mobile anti-pitfall guardrails. Use when a user
  wants to build a foreign-trade/factory independent website from scratch, asks
  for a step-by-step website launch dashboard, or invokes b2b-factory-site-builder.
---

# B2B Factory Site Builder — 外贸小厂傻瓜式独立站全自动建站工作流

本 Skill 面向 **1–2 人外贸公司、源头小工厂、SOHO 老板**（零代码基础），将「从 0 到 1 上线高端海外询盘型独立站」拆解为 **7 个带锁版卡点的可视化阶段**，全程用大白话中文引导用户操作，默认产出**纯英文（或用户指定语种）**的全球秒开独立站。

- **固定零月租技术专线**：`Astro（纯静态）+ Tailwind CSS + Formspree + GA4（可选 Meta Pixel）+ GitHub（SSH）+ Cloudflare Workers Static Assets / Pages`
- **核心中枢**：项目目录下的本地免安装交互看板 `dashboard.html`（由 `progress.json` 驱动，小白双击浏览器即开，无需任何日历软件或云端账号）。

---

## 全局铁律（执行任意阶段前必读）

1. **每次推进必更新看板**：每完成一个子任务、导入素材、开启预览或锁定阶段，必须更新 `progress.json` 并运行 [render_dashboard.py](./scripts/render_dashboard.py) 刷新 `dashboard.html`，明确告诉用户「打开/刷新 `dashboard.html` 即可看到最新进度」。
2. **每阶段必须双端锁版**：从 Stage 2 起，每个页面阶段完成后必须启动局域网预览（`npx astro preview --host 0.0.0.0 --port 4321`），同时给用户提供**电脑链接**与**手机同 Wi-Fi 局域网链接**，经用户明确认可后再推进下一阶段；用户说「停一下/今天先这样」时必须干净关闭后台预览进程。
3. **先治素材、再写页面**：严禁直接引用用户丢进来的中文名、微信随机名（`微信图片_xxx.jpg`）、`HEIC` 或未压缩大图/超大视频；必须先走完 Stage 1 的**AI 识图 + 英文规范重命名 + 压缩流水线**。
4. **审美与合规红线**：写第一行前端代码前必须阅读 [design_and_copy_rules.md](./references/design_and_copy_rules.md)——先拆解用户提供的 1–2 个对标站配色与排版，**100% 原创英文文案**（严禁照搬对标站原话），**严禁虚构不存在的客户完工案例**，首屏 3 秒内必须突出「源头工厂/专业供应商」身份。
5. **不问敏感密码**：严禁索要用户的 GitHub 密码、Cloudflare 密码、邮箱密码或 Formspree 账号密码；GitHub 一律走本机自动生成 SSH 公钥，Formspree 只收公开 Endpoint URL，GA4/Pixel 只收公开 Measurement/Pixel ID。

---

## 7 阶段端到端执行状态机

> 每次新开会话或继续任务时，先检查项目目录下是否已有 `progress.json`。若有，读取它直接从当前 `in_progress` 阶段断点续跑；若无，从 **Stage 0** 启动。

### Stage 0 · 建站初始化与看板生成
1. 向用户确认 2 件最简单的小事：**公司/品牌英文名（或暂定名）** 与 **项目存放目录**（默认在当前工作区或新建 `<brand-slug>-site` 目录）。
2. 运行初始化脚本一键生成本地素材收件箱、中文填空模板、进度数据与交互式看板：
   ```bash
   python3 <skill_dir>/scripts/init_workspace.py "<project_dir>" --brand "<Brand Name>"
   ```
3. 脚本会在 `<project_dir>` 下自动创建：
   - `dashboard.html`（双击即开的建站总看板）与 `progress.json`
   - `00_素材收件箱/01_品牌与Logo/`（内含 [01_品牌与联系方式.md](./resources/templates/01_品牌与联系方式.md)）
   - `00_素材收件箱/02_产品图片/`（内含 [02_产品清单模板.csv](./resources/templates/02_产品清单模板.csv)）
   - `00_素材收件箱/03_工厂与场景素材/`
4. **交付卡点**：告诉用户双击打开 `dashboard.html`，按收件箱里的模板填好基础信息、随便把手机/微信里的产品图、工厂图、视频拖进对应文件夹（**不需要用户自己改文件名**），拖完发一句「素材准备好了」即可。
   - *兼容提示*：若用户已有整理好的 Google Drive 素材库且本机已装 `gdrive` 工具，可兼容从云盘拉取到 `00_素材收件箱/`，但绝不强制小白配置云盘。

---

### Stage 1 · 素材体检、AI 识图规范重命名与压缩流水线
1. 扫描 `00_素材收件箱/` 中的全部文档、图片与视频，读取 `01_品牌与联系方式.md` 与 `02_产品清单模板.csv`。
2. **AI 识图与英文规范命名（核心防呆步骤）**：
   - 先备份原文件到 `raw_assets_backup/`（加入 `.gitignore`，永不丢失原件、永不推入 Git）；
   - 对所有带中文、空格、微信随机名、`IMG_xxxx` 的图片和视频，结合所在子文件夹、CSV 清单与 AI 看图逐一识别用途，生成标准化的 `rename_manifest.json`（全小写连字符英文命名，例如 `products/islands/archivio-01.jpg`、`hero/scene-01.jpg`、`videos/factory-tour-01.mp4`）。
3. 运行自动化媒体处理脚本执行**扫描 → AI 精修命名 → 规范重命名 + Cloudflare 安全压缩**：
   ```bash
   # 第一步：扫描 00_素材收件箱 生成草稿清单 rename_manifest.json
   python3 <skill_dir>/scripts/process_media.py "<project_dir>" --scan
   # 第二步：AI 看图并把 target_rel 精修为准确英文语义名（如 products/islands/archivio-01.jpg）后执行转换压缩
   python3 <skill_dir>/scripts/process_media.py "<project_dir>" --apply
   ```
   - 图片：自动支持 `.heic`/`.png`/`.jpg`/`.webp`，统一输出渐进式 JPEG（首图宽 `≤1600px`，产品图最长边 `≤1400px`，体积 `100–250 KB`）；不依赖常缺失的 `libwebp`。
   - 视频：先用 `ffprobe` 自动识别真实分辨率与横竖屏（`9:16` 或 `16:9`），统一转码 H.264 `yuv420p` + `-movflags +faststart` 压缩至 **`<10 MB`**（安全低于 Cloudflare 单文件 25 MB 上限），并在 `t=2s` 自动抽取封面帧 `poster.jpg`。
4. 将生成的「原文件名 → 规范英文名 → 体积/分辨率/方向」对照表写入 `progress.json` 并刷新 `dashboard.html`。
5. **交付卡点**：向用户汇报素材体检结果（例如发现缺图、模糊图或超大视频已压小），请用户在看板中确认无遗漏后，点击/回复进入 Stage 2。

---

### Stage 2 · 审美对标抽色与首页开发（双端锁版）
1. 阅读 [design_and_copy_rules.md](./references/design_and_copy_rules.md)。
2. 若用户在品牌表里给了 1–2 个对标网站，**先检查对标网站的真实配色、字体层级、留白节奏与页头/页脚样式**（若无对标站，默认采用静奢暖亚麻建筑风：暖亚麻 `#F6F1EA` + 米白纸面 `#FFFCF8` + 纯白卡片 + 深炭文字 `#302A25` + 品牌强调色），并与用户对齐。
3. 初始化 **Astro 5 + Tailwind CSS v4** 纯静态项目（`output: 'static'`，配置 `public/_headers` 与 `.gitignore`），开发：
   - 公共页头 `Header.astro`（桌面纯白吸顶 + 竖向产品分类下拉菜单；手机端顶部贴合紧凑白底抽屉，不遮死全屏）
   - 公共页脚 `Footer.astro`（清爽 3 列）与右下角悬浮 `ContactWidget.astro`（WhatsApp 直连 + Email 直唤 `mailto:`）
   - 首页 `index.astro`：首屏明确「源头工厂」身份 → 核心产品大类卡片（无杂乱角标，移动端支持横向滑动）→ 研发/设计/工艺优势（移动端竖排）→ 精选代表型号 → 工厂实力 → 内嵌询盘表单 `#inquire`（支持从产品页自动带入「已选产品卡片 + 可取消 `×`」）。
4. 运行 `npm run build` 校验 0 报错，启动局域网预览 `npx astro preview --host 0.0.0.0 --port 4321`，获取本机 Wi-Fi IP 并更新到 `dashboard.html`。
5. **交付卡点**：邀请用户用**电脑 + 手机**同时检验首页，按意见迭代至满意并明确锁版，刷新看板进入 Stage 3。

---

### Stage 3 · 产品目录体系批量生成（双端锁版）
1. 按用户实际产品数量自适应生成目录层级（避免产品堆成一团）：
   - `/products` 产品总览页（只展示大类入口 + 工厂核心优势 + 4 步流程，不直接堆砌全量单品）
   - `/products/<category>` 各大类页（网格展示该类产品，产品格子下方加极简居中提示小框：`• More models available — contact us for our full catalog.`；若单类下含多个系列则增加系列中转页）
   - `/products/[slug]` 全部单品详情页：多角度缩略图切换、**桌面端经典取景框 + 右侧真实 `<img>` 2.5× 放大窗**、**手机端点击全屏灯箱**、统一度量单位（遵循用户习惯，如纯 `cm`）、底部单一大按钮 `Inquire About This Model` 携带 `/?product=<slug>#inquire` 跳回首页询盘（详情页不放重复的 WhatsApp 按钮，由右下角全局悬浮球承接）。
2. 构建校验 + 电脑/手机双端验收（重点检查手机端带型号跳回首页 `#inquire` 时卡片不撑爆、右上角 `×` 清晰可点）。
3. 锁版后更新 `progress.json` 并刷新 `dashboard.html`。

---

### Stage 4 · 案例/方案页（Projects）与工厂实力页（About Us）
1. **Projects 页（`/projects` + `/projects/[slug]`）**：
   - 顶部纯白吸顶 + 明亮通透全宽首图 + 原创双按钮；
   - 4 列极简空间/应用场景概念卡片（每张对应独立详情页 `/projects/[slug]`，呈现高清大图、简介、参数与搭配产品，**严禁虚构假客户安装故事**）；
   - 3×2 白底极细线「全品类定制能力网格」（告诉客户工厂还能配套做什么定制产品，手机端 `grid-cols-2` 紧凑排版）。
2. **About Us 页（`/about`）**：
   - 纯白顶栏 + 工厂实景/工匠首图（手机端根据主体位置校准 `object-[X%_center] md:object-center` 避免裁切人物）；
   - 简洁品牌故事 + 4 格工厂核心数据（手机端 `grid-cols-2`，严禁写小气的具体工人人数，用「10+ Yrs Veteran Craftsmen」等专业表达）；
   - 工厂生产视频区（严格匹配 Stage 1 探测的 `9:16` 竖屏或 `16:9` 横屏比例，绝不出现黑边）；
   - 按**真实生产先后顺序**排列的 4 步工艺画廊（如：01 设计打样 → 02 选材 → 03 生产组装 → 04 质检包装发货）；
   - 4 步合作流程（手机端竖排）+ 6 大高频 FAQ 原生 `<details>` 折叠面板。
3. 同步切换顶部与底部导航至 `/projects`、`/about`，双端验收锁版后刷新 `dashboard.html`。

---

### Stage 5 · Formspree 真实发信 + GA4/Pixel + 全站 SEO
完整实施规范详见 [formspree_and_seo.md](./references/formspree_and_seo.md)：
1. 引导用户 1 分钟创建免费 Formspree 表单，仅提供公开 Endpoint（`https://formspree.io/f/xxxxxxxx`）；可选引导获取免费 GA4 衡量 ID（`G-XXXXXXXXXX`）及按需预留 Meta Pixel 接口。
2. 按防 Spam 铁律对接首页 `#inquire` 表单（标准 `name="email"`、`Mobile Number *` 左自由区号自动补 `+` 与右本地号码分离、`novalidate` 纯英文定制行内校验、防自动填充 `_gotcha`、禁止正文发送 `http://localhost` 链接）。
3. 自动生成 `public/robots.txt`、`src/pages/sitemap.xml.ts`（动态囊括全站全部路由）、每页独立 `canonical` 与 Open Graph 卡片，并在 `Layout.astro` 植入 `generate_lead` / `contact_whatsapp` / `contact_email` 事件追踪。
4. 启动预览带用户用正常英文发一封**真实测试询盘**，确认邮件抵达收件箱，关闭预览后更新看板。

---

### Stage 6 · SSH 推送 GitHub + Cloudflare 全球上线与验收
完整排雷步骤详见 [github_cloudflare_deploy.md](./references/github_cloudflare_deploy.md)：
1. 上线前自动体检：清理 `public/` 中未被引用的冗余媒体文件，确认单文件均 `<25 MB`，确认 `.gitignore` 已排除 `raw_assets_backup/`、`00_素材收件箱/`、`node_modules/`、`dist/`。
2. 生成标准 `wrangler.jsonc`（`compatibility_date: "2025-01-01"`，`assets.directory: "./dist"`），同时兼容 Cloudflare 新版 **Workers Static Assets** 与 **Pages**。
3. 初始化 Git 并提交干净初始 commit；若本机无 SSH 密钥，自动生成 `ed25519` 密钥对并**只向用户展示公钥**引导粘贴到 GitHub，随后一键完成 `git push -u origin main`。
4. 逐步引导用户在 Cloudflare 后台绑定 GitHub 仓库（`Build command: npm run build`、`Deploy command: npx wrangler deploy`、`NODE_VERSION=22`），并在托管域名时提醒**先删掉 Porkbun/GoDaddy/Namecheap 默认占坑的 `A` 和 `CNAME` 记录**，再修改 Nameservers 并绑定 `www.<domain>` 与 `<domain>`。
5. 用 `curl -sI` 实测线上正式域名与 `/sitemap.xml` 返回 `HTTP/2 200`，将线上地址与 GA4/GSC/Formspree 入口全部写入 `dashboard.html` 标记 **100% 已上线**，同时附上「上线后 3 分钟必做清单（IG 挂链接 + Google Search Console 提交 `sitemap.xml` + GA4 看数指南）」。
