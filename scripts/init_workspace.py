#!/usr/bin/env python3
"""Initialize a foolproof B2B factory independent website workspace.

Creates:
- 00_素材收件箱/01_品牌与Logo/ (with Chinese brand brief template)
- 00_素材收件箱/02_产品图片/ (with universal product CSV template)
- 00_素材收件箱/03_工厂与场景素材/
- progress.json (7-stage state machine)
- dashboard.html (zero-server interactive visual progress dashboard)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path


DEFAULT_STAGES = [
    {
        "id": 0,
        "code": "Stage 0",
        "title": "建站初始化与素材收件箱",
        "subtitle": "把文件夹和填空表准备好，迈出零门槛第一步",
        "status": "done",
        "owner": "AI 自动完成",
        "est_time": "5 分钟",
        "tasks": [
            "生成本地「00_素材收件箱」3 个大白话文件夹",
            "放入中文《01_品牌与联系方式.md》与《02_产品清单模板.csv》",
            "生成双击即开的本地可视化总看板 dashboard.html",
        ],
        "user_action": "打开 00_素材收件箱，用中文填好基础信息表和产品表，并把手机/微信里的照片视频随便拖进对应文件夹（不需要自己改文件名）。",
        "next_prompt": "素材我已经放到「00_素材收件箱」里了，请帮我自动检查素材、规范英文重命名并压缩优化。",
        "updated_at": "",
    },
    {
        "id": 1,
        "code": "Stage 1",
        "title": "素材体检、规范英文重命名与压缩",
        "subtitle": "乱七八糟的微信图/HEIC/超大视频自动规整成网页秒开素材",
        "status": "in_progress",
        "owner": "你拖素材 → AI 自动整理",
        "est_time": "30–60 分钟",
        "tasks": [
            "填写 01_品牌与联系方式.md（含 1–2 个你觉得高级的对标网站）",
            "填写 02_产品清单模板.csv，并把产品图、工厂图/视频拖入对应文件夹",
            "AI 自动备份原件 + 识图规范英文重命名 + 压缩图片/视频（<10MB）并生成对照表",
        ],
        "user_action": "把品牌表、产品清单填好，照片视频直接拖进「00_素材收件箱」即可。放完后复制下方提示词发给 AI！",
        "next_prompt": "素材我已经放进「00_素材收件箱」了，请读取信息表并帮我自动识图、规范英文重命名和压缩所有图片视频。",
        "updated_at": "",
    },
    {
        "id": 2,
        "code": "Stage 2",
        "title": "审美对标抽色与首页开发",
        "subtitle": "提取高端对标站色板与留白节奏，100% 原创文案并双端锁版",
        "status": "pending",
        "owner": "AI 开发 → 你双端验收",
        "est_time": "40 分钟",
        "tasks": [
            "分析你提供的对标网站真实色板、字体与页头/页脚风格",
            "初始化 Astro + Tailwind 纯静态项目并生成首页（突出源头工厂身份）",
            "电脑 + 手机同 Wi-Fi 真机预览验收，微调至满意后锁版",
        ],
        "user_action": "等待 AI 生成首页预览链接，用电脑和手机分别打开看一遍，有任何审美/文字意见直接提，满意后确认锁版。",
        "next_prompt": "首页电脑端和手机端我都看过了，确认锁版！请开始批量生成全部产品分类页和产品详情页。",
        "updated_at": "",
    },
    {
        "id": 3,
        "code": "Stage 3",
        "title": "产品目录体系与详情页批量生成",
        "subtitle": "分级目录 + 2.5x 细节放大镜 + 一键带型号跳回首页询盘",
        "status": "pending",
        "owner": "AI 开发 → 你双端验收",
        "est_time": "40 分钟",
        "tasks": [
            "生成产品总览页 /products 与各大类/系列页（底部配极简索取目录小框）",
            "批量生成全量单品详情页（桌面 2.5x 取景放大镜 + 手机全屏灯箱）",
            "实测「带产品型号跳回首页询盘 + 右上角取消」在电脑与手机均正常",
        ],
        "user_action": "抽查几个产品分类页和单品详情页（测试放大镜和点击询盘跳转），确认无误后锁版进入下一阶段。",
        "next_prompt": "产品页电脑端和手机端都验收通过！请继续制作 Projects 方案页和 About Us 工厂实力与 FAQ 页。",
        "updated_at": "",
    },
    {
        "id": 4,
        "code": "Stage 4",
        "title": "方案页（Projects）与工厂实力页（About Us）",
        "subtitle": "空间概念独立详情页 + 工厂实拍视频 + 真实生产顺序工艺与 FAQ",
        "status": "pending",
        "owner": "AI 开发 → 你双端验收",
        "est_time": "40 分钟",
        "tasks": [
            "生成 Projects 空间方案总览、独立详情页与 6 格全品类定制能力网格",
            "生成 About Us 工厂页（含原生横竖屏适配视频、4 步真实生产工艺与 6 大 FAQ）",
            "电脑 + 手机双端核查视频播放、2×2/2×3 紧凑网格与首图画面重心后锁版",
        ],
        "user_action": "检查 Projects 与 About Us 的页面图文、视频播放和手机排版，满意后回复确认锁版。",
        "next_prompt": "Projects 和 About Us 双端都没问题了！请开始接入 Formspree 真实询盘发信、GA4 统计和全站 SEO。",
        "updated_at": "",
    },
    {
        "id": 5,
        "code": "Stage 5",
        "title": "Formspree 真发信 + GA4 统计 + 全站 SEO",
        "subtitle": "防进垃圾箱表单 + 纯英文行内校验 + 自动生成网站地图",
        "status": "pending",
        "owner": "你注册免费账号 → AI 接入联调",
        "est_time": "20 分钟",
        "tasks": [
            "提供免费 Formspree 表单地址（及可选 GA4 衡量 ID / Meta Pixel ID）",
            "接入防 Spam 表单（纯英文校验 + 国家区号分离）与转化事件埋点",
            "生成 sitemap.xml / robots.txt 并在本地发一封真测试询盘确认收件",
        ],
        "user_action": "去 formspree.io 免费新建一个表单，把 https://formspree.io/f/xxxx 链接发给 AI（顺手可去 analytics.google.com 拿一个免费的 G-xxxx 统计 ID）。",
        "next_prompt": "这是我的 Formspree 链接：https://formspree.io/f/你的ID（以及我的 GA4 ID：G-你的ID），请帮我接入并测试发信。",
        "updated_at": "",
    },
    {
        "id": 6,
        "code": "Stage 6",
        "title": "SSH 一键推 GitHub + Cloudflare 全球上线",
        "subtitle": "零月租全球 300+ 节点加速 + 免费 HTTPS 锁头 + Google 收录",
        "status": "pending",
        "owner": "AI 推送代码 → 你点几下绑定域名",
        "est_time": "20 分钟",
        "tasks": [
            "清理冗余文件、生成 wrangler.jsonc 并通过本机 SSH 公钥推送到 GitHub",
            "在 Cloudflare 导入仓库一键部署（npm run build + npx wrangler deploy）",
            "清理域名商默认占坑 A/CNAME 记录、绑定正式域名并验证 HTTPS 200 生效",
        ],
        "user_action": "在 github.com/new 建一个空私有仓库把链接发给 AI，按提示粘贴 SSH 公钥，然后在 Cloudflare 点击 Deploy 并绑定你的域名！",
        "next_prompt": "开始上线吧！这是我新建的 GitHub 空仓库地址：https://github.com/你的用户名/仓库名.git，请帮我用 SSH 方式推送并指导我绑定 Cloudflare 上线。",
        "updated_at": "",
    },
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Initialize B2B factory website workspace, inbox folders, and dashboard."
    )
    parser.add_argument("project_dir", help="Target project directory path")
    parser.add_argument("--brand", default="My Factory Brand", help="Brand or company name")
    parser.add_argument("--domain", default="", help="Optional custom domain (e.g. www.example.com)")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    templates_dir = skill_root / "resources" / "templates"
    project_root = Path(args.project_dir).expanduser().resolve()

    inbox = project_root / "00_素材收件箱"
    dir_brand = inbox / "01_品牌与Logo"
    dir_products = inbox / "02_产品图片"
    dir_factory = inbox / "03_工厂与场景素材"

    for d in (project_root, dir_brand, dir_products, dir_factory):
        d.mkdir(parents=True, exist_ok=True)

    # Copy templates without overwriting if user already edited them
    brand_tpl_src = templates_dir / "01_品牌与联系方式.md"
    brand_tpl_dst = dir_brand / "01_品牌与联系方式.md"
    if brand_tpl_src.exists() and not brand_tpl_dst.exists():
        shutil.copy2(brand_tpl_src, brand_tpl_dst)

    csv_tpl_src = templates_dir / "02_产品清单模板.csv"
    csv_tpl_dst = dir_products / "02_产品清单模板.csv"
    if csv_tpl_src.exists() and not csv_tpl_dst.exists():
        shutil.copy2(csv_tpl_src, csv_tpl_dst)

    # Drop a helpful README inside factory folder
    factory_note = dir_factory / "放这里什么素材.txt"
    if not factory_note.exists():
        factory_note.write_text(
            "直接把以下素材拖进这个文件夹即可（不用自己改文件名，AI 会自动帮你规范重命名和压缩）：\n"
            "1. 高清场景氛围图 / 应用效果图（用于首页首图、Projects 空间概念）\n"
            "2. 工厂车间实拍图、工艺细节图、材质色板图、包装发货图（用于 About Us）\n"
            "3. 工厂生产短视频或产品实拍视频（.mp4 / .mov 都可以，AI 会自动压缩到 10MB 以内）\n",
            encoding="utf-8",
        )

    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    progress_path = project_root / "progress.json"

    if not progress_path.exists():
        stages = [dict(s) for s in DEFAULT_STAGES]
        stages[0]["updated_at"] = now
        stages[1]["updated_at"] = now
        data = {
            "brand": args.brand,
            "domain": args.domain,
            "project_dir": str(project_root),
            "created_at": now,
            "updated_at": now,
            "links": {
                "local_desktop": "",
                "local_mobile": "",
                "live_url": f"https://{args.domain}" if args.domain else "",
                "github_repo": "",
                "formspree_url": "https://formspree.io/forms",
                "ga4_url": "https://analytics.google.com/",
                "cloudflare_url": "https://dash.cloudflare.com/",
                "gsc_url": "https://search.google.com/search-console",
            },
            "notes": "初始化完成！请先打开「00_素材收件箱」填写两份中文模板，并把照片/视频拖进对应文件夹。",
            "stages": stages,
            "media_log": [],
        }
        progress_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # Render dashboard.html immediately
    render_script = Path(__file__).resolve().parent / "render_dashboard.py"
    subprocess.run([sys.executable, str(render_script), str(project_root)], check=True)

    print(f"WORKSPACE_READY: {project_root}")
    print(f"DASHBOARD_HTML:  {project_root / 'dashboard.html'}")
    print(f"MATERIAL_INBOX:  {inbox}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
