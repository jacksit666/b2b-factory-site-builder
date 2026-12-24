# B2B Factory Site Builder (`b2b-factory-site-builder`)

> 面向 **1–2 人外贸公司、源头小工厂、SOHO 老板** 的零代码、零月租独立站全自动建站 Skill。
> 兼容 **Antigravity、Claude Code、Cursor、Codex** 等所有支持 Agent Skills 标准的本地 AI Agent。

---

## 这套 Skill 能帮你做到什么？

把原本找外包要花 **1.5 万–5 万元、拖 1–2 个月** 的外贸独立站，变成你自己跟着 AI **3–7 天就能独立上线**的傻瓜式流水线：

1. **自带可视化建站总看板（`dashboard.html`）**：不用装软件、不用学 Google Calendar，双击打开浏览器就能看到总进度条、7 阶段卡片、当前轮到你做什么，以及「下一句该对 AI 说什么」一键复制按钮。
2. **傻瓜拖拽素材 + AI 自动规范重命名压缩**：微信图片、iPhone `.HEIC`、100MB 工厂 `.MOV` 视频直接往文件夹里一丢，AI 自动识图重命名为英文规范名，并压缩到 Cloudflare 全球秒开标准。
3. **内置 8 大真实建站避坑铁律**：
   - 先拆解你喜欢的对标网站色板与排版，告别廉价「AI 模板味」，文案 100% 原创不侵权；
   - 每阶段强制「电脑 + 手机局域网真机」双端验收；
   - 产品详情页自带 2.5× 细节放大镜 + 带型号跳询盘；
   - Formspree 询盘防进 Spam 垃圾箱 + 纯英文行内必填校验 + 国家区号/手机号分离；
   - 自动配置 SSH 一键推 GitHub + 适配 Cloudflare 最新版 Workers Static Assets（`wrangler.jsonc`）与域名商占坑记录清理。
4. **几乎零固定运营成本**：`Astro 静态站 + Tailwind CSS + Formspree + Google Analytics 4 + GitHub + Cloudflare`——每年只需几十元域名续费，全球 300+ 节点秒开，免费 HTTPS 证书，零服务器维护。

---

## 3 分钟安装方法

将整个 `b2b-factory-site-builder` 文件夹放到你本地 AI Agent 的 Skills 目录即可：

- **Antigravity**：复制到 `~/.gemini/config/skills/b2b-factory-site-builder/`（或放到项目的 `.agents/skills/b2b-factory-site-builder/`）
- **Claude Code**：复制到 `~/.claude/skills/b2b-factory-site-builder/`
- **Cursor / Codex / 其他支持 Agent Skills 的工具**：复制到对应工作区的 `.agents/skills/b2b-factory-site-builder/`

> **本机依赖（通常已自带）**：`Node.js 20+`、`Python 3.9+`、`git`；如需自动压缩图片/视频，建议安装 `ffmpeg`（Mac 运行 `brew install ffmpeg`）。

---

## 如何开始建你的第一个独立站？

安装好之后，打开你的本地 AI Agent，直接发送下面这句话即可启动：

```text
请使用 b2b-factory-site-builder，帮我从零做一个外贸工厂独立站，我的品牌叫 XXX。
```

AI 会自动帮你建好素材收件箱和可视化看板 `dashboard.html`，之后你只需要双击打开看板，跟着卡片一步一步点完就能全球上线！

---

## 目录说明

```text
b2b-factory-site-builder/
├── SKILL.md                          # 核心 7 阶段建站状态机与指令
├── README.md                         # 本使用说明书
├── LICENSE                           # MIT 开源协议
├── scripts/
│   ├── init_workspace.py             # 一键初始化素材收件箱、模板与看板
│   ├── render_dashboard.py           # 渲染零依赖本地交互式 dashboard.html
│   └── process_media.py              # 批量规范英文重命名 + 图片/视频自动压缩抽帧
├── references/
│   ├── design_and_copy_rules.md      # 审美抽色、原创文案与移动端防坑规范
│   ├── formspree_and_seo.md          # Formspree 防进垃圾箱、校验与 SEO/GA4 规范
│   └── github_cloudflare_deploy.md   # SSH 推 GitHub 与 Cloudflare 域名上线指南
└── resources/
    └── templates/
        ├── 01_品牌与联系方式.md        # 小白中文填空模板
        └── 02_产品清单模板.csv         # 通用产品登记表
```

## License

MIT License — 欢迎免费使用、二次定制与分享给更多外贸同行。
