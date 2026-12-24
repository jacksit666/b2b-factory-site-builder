# GitHub（SSH）推送与 Cloudflare 全球上线防坑指南

本手册用于 Stage 6，彻底避开小白在最后上线环节最常遇到的 4 个致命卡点：HTTPS 密码失效、Cloudflare 新版 Workers 界面差异、25MB 单文件限制、以及域名商默认占坑记录冲突。

---

## 1. 上线前仓库自检（必须全部通过）

1. **检查 `.gitignore`**：必须排除 `node_modules/`、`dist/`、`.astro/`、`raw_assets/`、`raw_assets_backup/`、`00_素材收件箱/`、`.env*`、`.DS_Store`（`dashboard.html` 与 `progress.json` 可选排除或保留在本地，不污染生产构建）。
2. **清理 `public/` 未使用的大文件**：检查所有未被引用的视频/大图并删除，确保 `public/` 下**没有任何单个文件超过 25 MB**（Cloudflare 单文件硬上限；建议图片 `<300 KB`，视频 `<10 MB`）。
3. **配置 `public/_headers`**：
   ```txt
   /*
     X-Frame-Options: DENY
     X-Content-Type-Options: nosniff
     Referrer-Policy: strict-origin-when-cross-origin

   /images/*
     Cache-Control: public, max-age=31536000, immutable

   /brand/*
     Cache-Control: public, max-age=31536000, immutable

   /videos/*
     Cache-Control: public, max-age=31536000, immutable
   ```
4. **必须生成 `wrangler.jsonc`（同时兼容 Cloudflare 新版 Workers Static Assets 与 Pages）**：
   ```jsonc
   {
     "name": "<project-slug>",
     "compatibility_date": "2025-01-01",
     "assets": {
       "directory": "./dist"
     }
   }
   ```
   > ⚠️ **关键避坑**：`compatibility_date` **绝不能写未来日期**（固定使用已生效的稳定日期如 `2025-01-01`），否则 Cloudflare 构建时 Wrangler 会报错中断！

---

## 2. GitHub 零密码 SSH 推送流程（最适合小白）

GitHub 早已禁用 HTTPS 账号密码推送，小白填 Token 极易失败。**默认采用本机生成 SSH 公钥方案**：

1. 引导用户在 https://github.com/new 新建空仓库（选 **Private** 即可，**切勿勾选** README / `.gitignore` / license），把仓库地址发给 Agent。
2. Agent 检查 `~/.ssh/id_ed25519.pub` 是否存在；若不存在，本地静默生成一对 `ed25519` 密钥并写入 `~/.ssh/config`（`Host github.com`）。
3. **只向用户输出公钥内容**（严禁打印私钥），引导用户打开 https://github.com/settings/ssh/new 粘贴并点 `Add SSH key`。
4. 用户回复「好了」后，Agent 执行：
   ```bash
   ssh-keyscan -t ed25519 github.com >> ~/.ssh/known_hosts 2>/dev/null
   git remote set-url origin git@github.com:<user>/<repo>.git
   git push -u origin main
   ```
   从此以后每次改网站都可以 1 秒自动 `git push` 触发 Cloudflare 自动更新！

---

## 3. Cloudflare 部署参数（适配最新版 Workers Static Assets 界面）

Cloudflare 最新后台在 `Workers & Pages → Create → Import a repository` 时默认进入 **Workers（Static Assets）** 表单（同样免费、支持自定义域名与自动 HTTPS），让用户按以下参数直接点蓝色 **Deploy** 即可（无需退回找旧版 Pages）：

- **Build command**：`npm run build`
- **Deploy command**：`npx wrangler deploy`（自动读取仓库里的 `wrangler.jsonc` 部署 `./dist`）
- **Path**：`/`
- **API token**：保持默认自动创建
- **Environment Variable**：`Variable name` = `NODE_VERSION`，`Variable value` = `22`（**不要**勾选 Encrypt）

*(若用户进入的是旧版 Pages 表单，则填 Framework preset = `Astro`，Build command = `npm run build`，Output directory = `dist`，环境变量 `NODE_VERSION=22`。)*

---

## 4. 域名接入 Cloudflare 与绑定上线（Porkbun / GoDaddy / Namecheap 通用防坑）

1. **在 Cloudflare 添加域名（Review your DNS records）**：
   - ⚠️ **关键避坑**：域名商（如 Porkbun 的 `207.207.210.x` 与 `uixie.porkbun.com`）通常会自带默认停放页 `A` 记录和 `www`/`*` 的 `CNAME` 记录！必须先让用户删掉这些**旧的 `A` 和 `CNAME` 占坑记录**（保留 `MX` / `TXT` 邮箱记录不动），否则后面绑定自定义域名必定提示冲突！
   - 删完后点 `Continue to activation`，复制 Cloudflare 给出的 **2 行 Nameservers**（`xxx.ns.cloudflare.com`）。
2. **去原域名商后台替换 Nameservers**：
   - Porkbun：`Domain Management → Details → Authoritative Nameservers → Edit` → 替换为 Cloudflare 2 行 → 保存；
   - 回到 Cloudflare 点 `Check nameservers now`，等待 5–15 分钟变绿 `Active`（页面上 `Next steps` 里的 DNS 与 SSL/TLS 提示**全部无需手动操作**，Cloudflare 全自动签发免费 HTTPS）。
3. **在项目里绑定正式域名**：
   - 进入 `Workers & Pages → <project> → Domains（或 Settings → Domains & Routes）→ + Add Domain`；
   - 依次添加 **`www.<domain>`** 和 **`<domain>`**，等待 1–3 分钟证书生效。
4. **终验与上线后 3 分钟清单**：
   - Agent 运行 `curl -sI https://www.<domain>` 与 `curl -sI https://www.<domain>/sitemap.xml` 验证均返回 **`HTTP/2 200`**；
   - 提醒用户完成 3 件收尾小事：
     1. 在正式域名发 1 封真询盘验证收件；
     2. 把正式官网网址挂到 Instagram / LinkedIn / WhatsApp Business 简介；
     3. 打开 https://search.google.com/search-console 用 Cloudflare 一键验证域名并提交 `sitemap.xml`，加快 Google 全球免费收录。
