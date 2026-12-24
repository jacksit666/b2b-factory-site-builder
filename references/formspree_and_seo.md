# Formspree 真发信防坑、GA4 / Meta Pixel 与全站 SEO 规范

本手册用于 Stage 5，确保海外客户询盘 100% 稳定送达邮箱、不误进垃圾箱、全英文体验无破绽，并打通免费数据统计与 Google 搜索收录。

---

## 1. Formspree 防进 Spam（垃圾箱）铁律

本地和线上测试中，Formspree 的 Formshield AI 反垃圾过滤非常严格，必须满足以下全部 5 条规范：

1. **必须使用标准 `name="email"` 且 `type="email"` 字段**：Formspree 原生识别 `email` 作为发件人回复地址（同时您在 Gmail 收到邮件后可直接点「回复」回给客户）。不要把邮箱和电话混在同一个 `name="contact"` 里！
2. **分离 `Mobile Number *` 为「左区号 + 右当地号码」**：
   - 左输入框：`name="country_code"`，`type="tel"`，宽约 `88px–96px`，默认 `placeholder="+1"`（**不要**加臃肿的国家下拉清单），失去焦点或提交时若客户漏打 `+` 自动补齐 `+`；
   - 右输入框：`name="local_mobile"`，`type="tel"`，`flex-1 min-w-0`，`placeholder="Local mobile number"`；
   - 提交前在 JS 中将两者合并为一条干净字段 `mobile_number: "+971 50 123 4567"` 并删除拆分的临时字段；
   - 有了区号即可直接判断客户所在国家，表单无需再重复问 `Country` 或 `City`。
3. **严禁在表单字段里发送 `http://localhost` 完整网址**：正文携带链接（尤其 `localhost`）极易触发 Spam 评分！如需记录来源页面，仅发送纯路径文本 `page_path: window.location.pathname + window.location.search`。
4. **防浏览器自动填充误触发 `_gotcha` 蜜罐**：
   - 蜜罐字段必须写为：
     ```html
     <input
       type="text"
       name="_gotcha"
       tabindex="-1"
       autocomplete="new-password"
       style="display:none !important"
       aria-hidden="true"
     />
     ```
   - 防止 Chrome/Safari 自动填充给隐藏字段填值导致真客户被 Formspree 静音判为垃圾消息。
5. **动态邮件标题 `_subject`**：
   - 默认 `New Factory Inquiry — <Brand Name>`；
   - 当选中具体产品时自动更新为 `New Inquiry: <Product Name> (<Code>) — <Brand Name>`，邮箱列表一眼可辨。

---

## 2. 纯英文定制行内必填校验（彻底消灭中文浏览器气泡）

- 给 `<form>` 加上 `novalidate`，使用轻量原生 JS 在点击 `Send Inquiry` 时逐项校验所有带红星 `*` 的必填项：
  - `Name *`：非空 → `Please enter your name or studio.`
  - `Email *`：非空且符合邮箱正则 → `Please enter a valid email address.`
  - `Mobile Number *`：左框符合 `^\+?\d{1,4}$` 且右框包含 ≥5 位数字 → `Please enter a valid country code (e.g. +1, +44, +971) and mobile number.`
  - `Your Requirements *`：非空 → `Please tell us a little about your requirements.`
- 校验失败时：对应输入框边框切红（`border-red-500`）、下方显示红色提示、自动平滑滚动并聚焦到**第一个未填项**；访客一开始输入即刻清除报错。
- 提交过程中禁用按钮并显示 `Sending...` 防止重复提交；成功后展示暖色确认提示、清空表单与已选产品卡片；失败时给出直接联系 WhatsApp / Email 的兜底提示。

> **本地测试提醒**：告诉用户测试 Formspree 时请填一句正常英文（不要填 `test` / `123` / `aaa`）；若本地 `localhost` 首测偶发进入 Formspree 后台的 Spam 栏，点一次 `Not Spam` 训练过滤器即可，绑定正式 HTTPS 域名后正常邮件会直接入箱。

---

## 3. Google Analytics 4（GA4）与 Meta Pixel 即插即用配置

在 `src/data/site.ts` 中集中管理分析 ID（支持 Cloudflare 环境变量 `PUBLIC_GA4_ID` / `PUBLIC_META_PIXEL_ID` 或直接填入）：

1. **条件注入**：仅在 `ga4Id` 或 `metaPixelId` 非空时才向 `Layout.astro` 的 `<head>` 渲染对应脚本，未配置时零冗余代码。
2. **预埋 3 个核心外贸转化事件**：
   - 询盘提交成功：GA4 触发 `generate_lead`（附 `event_label: selectedModel || selectedCategory`），Meta Pixel 触发 `Lead`；
   - 点击任意 `https://wa.me/` 链接：GA4 触发 `contact_whatsapp`，Meta Pixel 触发 `Contact`（`content_name: 'WhatsApp'`）；
   - 点击任意 `mailto:` 链接：GA4 触发 `contact_email`，Meta Pixel 触发 `Contact`（`content_name: 'Email'`）。
3. **大白话引导小白获取 ID**：
   - **GA4（免费强烈推荐）**：打开 `https://analytics.google.com/` → Start measuring → 平台选 Web → 填域名 → 复制右上角 `G-XXXXXXXXXX`。
   - **Meta Pixel（暂不投 IG/FB 付费广告可跳过）**：打开 `https://business.facebook.com/events_manager2` → `+` 添加 Web 数据源 → 复制 Settings 里的数字 Pixel ID。

---

## 4. 全站基础 SEO 三件套（纯静态自动生成）

1. **`astro.config.mjs`**：设置 `site: 'https://www.<domain>'` 与 `output: 'static'`。
2. **`public/robots.txt`**：
   ```txt
   User-agent: *
   Allow: /

   Sitemap: https://www.<domain>/sitemap.xml
   ```
3. **`src/pages/sitemap.xml.ts`**：纯静态端点，自动读取全部固定路由、产品分类、产品详情与项目详情生成合法 XML Sitemap。
4. **`Layout.astro` 每页独立元数据**：每页动态计算 `canonical` URL、`og:title`、`og:description`、`og:url`、`og:image` 与 `twitter:card`。
