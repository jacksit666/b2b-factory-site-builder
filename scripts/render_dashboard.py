#!/usr/bin/env python3
"""Update progress.json (optional) and render a standalone offline dashboard.html.

Usage:
  python3 render_dashboard.py <project_dir>
  python3 render_dashboard.py <project_dir> --set-stage 1 done --set-stage 2 in_progress
  python3 render_dashboard.py <project_dir> --local-desktop http://localhost:4321 --local-mobile http://192.168.1.60:4321
  python3 render_dashboard.py <project_dir> --live-url https://www.example.com --github-repo https://github.com/u/r
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
from pathlib import Path


STATUS_META = {
    "done": {"label": "已完成", "cls": "badge-done", "dot": "#2E7D5B"},
    "in_progress": {"label": "进行中", "cls": "badge-active", "dot": "#A85146"},
    "pending": {"label": "待开始", "cls": "badge-pending", "dot": "#9E958C"},
}


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def render_html(data: dict) -> str:
    brand = data.get("brand") or "My Factory Brand"
    domain = data.get("domain") or "待绑定正式域名"
    updated_at = data.get("updated_at") or ""
    notes = data.get("notes") or ""
    stages = data.get("stages") or []
    media_log = data.get("media_log") or []
    links = data.get("links") or {}

    total_stages = max(len(stages), 1)
    done_count = sum(1 for s in stages if s.get("status") == "done")
    pct = round((done_count / total_stages) * 100)

    active_stage = next((s for s in stages if s.get("status") == "in_progress"), None)
    if active_stage is None:
        active_stage = next((s for s in stages if s.get("status") == "pending"), None)
    if active_stage is None and stages:
        active_stage = stages[-1]

    # Spotlight card HTML
    if done_count == len(stages) and stages:
        spotlight_html = f"""
        <section class="spotlight spotlight-done">
          <div class="spotlight-top">
            <span class="pill pill-done">🎉 全部 7 阶段已圆满完工</span>
            <span class="muted-sm">最后更新：{esc(updated_at)}</span>
          </div>
          <h2>恭喜上线！您的品牌独立站已全球就绪</h2>
          <p class="spotlight-desc">以后想新增产品、替换图片或加英文博客专栏，只需把新素材放进「00_素材收件箱」，然后复制下方提示词发给 AI 即可 1 分钟自动更新上线。</p>
          <div class="prompt-box">
            <div class="prompt-label">随时更新网站 · 一键复制发给 AI</div>
            <div class="prompt-row">
              <code id="active-prompt">我往「00_素材收件箱」放了新产品素材，请帮我自动重命名压缩、添加到网站并推送上线。</code>
              <button type="button" class="btn-copy" onclick="copyPrompt('active-prompt', this)">复制发给 AI</button>
            </div>
          </div>
        </section>
        """
    elif active_stage:
        st_tasks = "".join(f"<li>{esc(t)}</li>" for t in active_stage.get("tasks", []))
        spotlight_html = f"""
        <section class="spotlight">
          <div class="spotlight-top">
            <span class="pill pill-active">当前进行中 · {esc(active_stage.get('code'))}</span>
            <span class="muted-sm">预计耗时：{esc(active_stage.get('est_time', '30 分钟'))} · 协作方式：{esc(active_stage.get('owner', ''))}</span>
          </div>
          <h2>{esc(active_stage.get('title'))}</h2>
          <p class="spotlight-desc">{esc(active_stage.get('user_action') or active_stage.get('subtitle'))}</p>
          <ul class="spotlight-list">{st_tasks}</ul>
          <div class="prompt-box">
            <div class="prompt-label">做好后不知道怎么跟 AI 说？点右边一键复制发送即可：</div>
            <div class="prompt-row">
              <code id="active-prompt">{esc(active_stage.get('next_prompt', ''))}</code>
              <button type="button" class="btn-copy" onclick="copyPrompt('active-prompt', this)">复制发给 AI</button>
            </div>
          </div>
        </section>
        """
    else:
        spotlight_html = ""

    # Quick links bar
    quick_items = []
    if links.get("live_url"):
        quick_items.append(("🌐 正式上线官网", links["live_url"], "link-primary"))
    if links.get("local_desktop"):
        quick_items.append(("💻 电脑本地预览", links["local_desktop"], "link-soft"))
    if links.get("local_mobile"):
        quick_items.append(("📱 手机局域网预览（同 Wi-Fi）", links["local_mobile"], "link-soft"))
    if links.get("github_repo"):
        quick_items.append(("📦 GitHub 仓库", links["github_repo"], "link-soft"))
    if links.get("formspree_url"):
        quick_items.append(("✉️ Formspree 询盘后台", links["formspree_url"], "link-ghost"))
    if links.get("ga4_url"):
        quick_items.append(("📊 GA4 访客数据", links["ga4_url"], "link-ghost"))
    if links.get("cloudflare_url"):
        quick_items.append(("☁️ Cloudflare 控制台", links["cloudflare_url"], "link-ghost"))
    if links.get("gsc_url"):
        quick_items.append(("🔍 Google Search Console", links["gsc_url"], "link-ghost"))

    quick_links_html = "".join(
        f'<a class="qlink {cls}" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'
        for label, url, cls in quick_items
    )

    # 7-Stage Cards
    stage_cards_html = []
    for s in stages:
        st = s.get("status", "pending")
        meta = STATUS_META.get(st, STATUS_META["pending"])
        tasks_li = "".join(f"<li>{esc(t)}</li>" for t in s.get("tasks", []))
        is_open = "open" if st == "in_progress" else ""
        pid = f"prompt-stage-{s.get('id')}"
        stage_cards_html.append(
            f"""
            <article class="stage-card stage-{esc(st)}">
              <div class="stage-head">
                <span class="stage-code">{esc(s.get('code'))}</span>
                <span class="badge {meta['cls']}">{meta['label']}</span>
              </div>
              <h3>{esc(s.get('title'))}</h3>
              <p class="stage-sub">{esc(s.get('subtitle'))}</p>
              <div class="stage-meta">
                <span>⏱ {esc(s.get('est_time', ''))}</span>
                <span>👤 {esc(s.get('owner', ''))}</span>
              </div>
              <details {is_open}>
                <summary>查看本阶段明细与提示词</summary>
                <ul class="stage-tasks">{tasks_li}</ul>
                <div class="mini-prompt">
                  <code id="{pid}">{esc(s.get('next_prompt', ''))}</code>
                  <button type="button" class="btn-mini" onclick="copyPrompt('{pid}', this)">复制</button>
                </div>
              </details>
            </article>
            """
        )

    # Media log table
    if media_log:
        rows = []
        for item in media_log:
            rows.append(
                f"""
                <tr>
                  <td><code>{esc(item.get('original_name'))}</code></td>
                  <td><code class="target-code">{esc(item.get('target_path'))}</code></td>
                  <td>{esc(item.get('media_type', 'image'))}</td>
                  <td>{esc(item.get('spec', '-'))}</td>
                  <td>{esc(item.get('original_size', '-'))} &rarr; <strong>{esc(item.get('output_size', '-'))}</strong></td>
                </tr>
                """
            )
        media_section_html = f"""
        <section class="panel">
          <div class="panel-head">
            <div>
              <p class="eyebrow">ASSET STANDARDIZATION LOG</p>
              <h2>素材自动重命名与压缩对照表（共 {len(media_log)} 个文件）</h2>
            </div>
            <span class="badge badge-done">原文件均已安全备份</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>你拖入的原文件名</th>
                  <th>AI 规范英文路径</th>
                  <th>类型</th>
                  <th>分辨率 / 方向</th>
                  <th>体积优化</th>
                </tr>
              </thead>
              <tbody>{''.join(rows)}</tbody>
            </table>
          </div>
        </section>
        """
    else:
        media_section_html = """
        <section class="panel empty-media">
          <p class="eyebrow">ASSET STANDARDIZATION LOG</p>
          <h2>素材自动重命名与压缩对照表</h2>
          <p class="muted">把照片和视频拖进 <code>00_素材收件箱</code> 并让 AI 执行 Stage 1 后，这里会自动显示每一张图/视频的「原文件名 → 规范英文名 → 压缩后体积」完整对照表。</p>
        </section>
        """

    note_banner = (
        f'<div class="note-banner"><strong>最新进度备注：</strong>{esc(notes)}</div>'
        if notes
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(brand)} · 独立站建站进度总看板</title>
  <style>
    :root {{
      --bg: #F6F1EA;
      --paper: #FFFCF8;
      --white: #FFFFFF;
      --line: #DED6CD;
      --ink: #302A25;
      --muted: #756D66;
      --accent: #A85146;
      --accent-dark: #8E4036;
      --done: #2E7D5B;
      --done-bg: #EBF5F0;
      --active-bg: #FDF1EF;
      --pending-bg: #F2EEE8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }}
    .wrap {{
      max-width: 1220px;
      margin: 0 auto;
      padding: 28px 20px 64px;
    }}
    .hero {{
      background: var(--white);
      border: 1px solid var(--line);
      padding: 28px 32px;
    }}
    .hero-row {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-end;
      gap: 20px;
    }}
    .eyebrow {{
      margin: 0 0 6px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: var(--accent);
    }}
    h1 {{
      margin: 0;
      font-size: 28px;
      line-height: 1.2;
      letter-spacing: -0.02em;
    }}
    .sub-meta {{
      margin: 8px 0 0;
      font-size: 13px;
      color: var(--muted);
    }}
    .progress-box {{
      min-width: 240px;
      flex: 0 1 320px;
    }}
    .progress-nums {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      font-size: 13px;
      margin-bottom: 8px;
    }}
    .progress-pct {{
      font-size: 26px;
      font-weight: 700;
      color: var(--accent);
    }}
    .bar-track {{
      height: 10px;
      background: var(--bg);
      border: 1px solid var(--line);
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      width: {pct}%;
      background: linear-gradient(90deg, var(--accent), #C96A5E);
      transition: width 0.35s ease;
    }}
    .note-banner {{
      margin-top: 18px;
      padding: 12px 16px;
      background: var(--paper);
      border-left: 3px solid var(--accent);
      font-size: 13px;
      color: var(--ink);
    }}
    .quick-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 18px;
      padding-top: 18px;
      border-top: 1px solid var(--line);
    }}
    .qlink {{
      display: inline-flex;
      align-items: center;
      padding: 7px 13px;
      font-size: 12px;
      font-weight: 600;
      text-decoration: none;
      border-radius: 4px;
      border: 1px solid var(--line);
      transition: all 0.15s ease;
    }}
    .link-primary {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
    .link-primary:hover {{ background: var(--accent-dark); }}
    .link-soft {{ background: var(--paper); color: var(--ink); }}
    .link-soft:hover {{ border-color: var(--accent); color: var(--accent); }}
    .link-ghost {{ background: var(--white); color: var(--muted); }}
    .link-ghost:hover {{ border-color: var(--ink); color: var(--ink); }}

    .spotlight {{
      margin-top: 22px;
      background: var(--white);
      border: 1px solid var(--accent);
      box-shadow: 0 12px 32px rgba(48, 42, 37, 0.06);
      padding: 26px 30px;
    }}
    .spotlight-done {{ border-color: var(--done); }}
    .spotlight-top {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }}
    .pill {{
      display: inline-block;
      padding: 4px 10px;
      font-size: 12px;
      font-weight: 700;
      border-radius: 999px;
    }}
    .pill-active {{ background: var(--active-bg); color: var(--accent); }}
    .pill-done {{ background: var(--done-bg); color: var(--done); }}
    .muted-sm {{ font-size: 12px; color: var(--muted); }}
    .spotlight h2 {{ margin: 12px 0 6px; font-size: 22px; }}
    .spotlight-desc {{ margin: 0 0 14px; font-size: 14px; color: var(--muted); }}
    .spotlight-list {{
      margin: 0 0 18px;
      padding-left: 18px;
      font-size: 14px;
    }}
    .spotlight-list li {{ margin-bottom: 5px; }}
    .prompt-box {{
      background: var(--bg);
      border: 1px solid var(--line);
      padding: 14px 16px;
      border-radius: 4px;
    }}
    .prompt-label {{
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
      margin-bottom: 8px;
    }}
    .prompt-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
    }}
    .prompt-row code {{
      flex: 1 1 320px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 13px;
      background: var(--white);
      border: 1px solid var(--line);
      padding: 10px 12px;
      border-radius: 4px;
      color: var(--ink);
      word-break: break-word;
    }}
    .btn-copy {{
      cursor: pointer;
      border: none;
      background: var(--accent);
      color: #fff;
      font-size: 13px;
      font-weight: 600;
      padding: 10px 18px;
      border-radius: 4px;
      white-space: nowrap;
    }}
    .btn-copy:hover {{ background: var(--accent-dark); }}

    .section-title {{
      margin: 32px 0 14px;
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .section-title h2 {{ margin: 0; font-size: 20px; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 16px;
    }}
    .stage-card {{
      background: var(--white);
      border: 1px solid var(--line);
      padding: 20px;
      display: flex;
      flex-direction: column;
    }}
    .stage-in_progress {{
      border-color: var(--accent);
      background: var(--paper);
    }}
    .stage-done {{
      border-top: 3px solid var(--done);
    }}
    .stage-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
    }}
    .stage-code {{
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--muted);
    }}
    .badge {{
      font-size: 11px;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 999px;
    }}
    .badge-done {{ background: var(--done-bg); color: var(--done); }}
    .badge-active {{ background: var(--active-bg); color: var(--accent); }}
    .badge-pending {{ background: var(--pending-bg); color: var(--muted); }}
    .stage-card h3 {{ margin: 0 0 6px; font-size: 16px; }}
    .stage-sub {{ margin: 0 0 12px; font-size: 13px; color: var(--muted); }}
    .stage-meta {{
      display: flex;
      justify-content: space-between;
      gap: 8px;
      font-size: 12px;
      color: var(--muted);
      padding-top: 10px;
      border-top: 1px solid var(--line);
      margin-top: auto;
    }}
    details {{
      margin-top: 12px;
      padding-top: 10px;
      border-top: 1px dashed var(--line);
      font-size: 13px;
    }}
    summary {{
      cursor: pointer;
      color: var(--accent);
      font-weight: 600;
      font-size: 12px;
    }}
    .stage-tasks {{
      margin: 10px 0;
      padding-left: 16px;
      color: var(--ink);
    }}
    .stage-tasks li {{ margin-bottom: 4px; }}
    .mini-prompt {{
      display: flex;
      gap: 6px;
      align-items: center;
      margin-top: 8px;
    }}
    .mini-prompt code {{
      flex: 1;
      font-size: 11px;
      background: var(--bg);
      padding: 6px 8px;
      border-radius: 3px;
      word-break: break-word;
    }}
    .btn-mini {{
      cursor: pointer;
      border: 1px solid var(--line);
      background: var(--white);
      color: var(--ink);
      font-size: 11px;
      font-weight: 600;
      padding: 5px 9px;
      border-radius: 3px;
    }}
    .btn-mini:hover {{ border-color: var(--accent); color: var(--accent); }}

    .panel {{
      margin-top: 28px;
      background: var(--white);
      border: 1px solid var(--line);
      padding: 24px 28px;
    }}
    .panel-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      margin-bottom: 14px;
    }}
    .panel h2 {{ margin: 0; font-size: 19px; }}
    .muted {{ color: var(--muted); font-size: 13px; margin: 8px 0 0; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
      white-space: nowrap;
    }}
    th {{
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      background: var(--paper);
    }}
    .target-code {{ color: var(--done); font-weight: 600; }}
    footer {{
      margin-top: 32px;
      text-align: center;
      font-size: 12px;
      color: var(--muted);
    }}
    @media (max-width: 640px) {{
      .hero, .spotlight, .panel {{ padding: 20px 16px; }}
      h1 {{ font-size: 22px; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div class="hero-row">
        <div>
          <p class="eyebrow">B2B FACTORY SITE BUILDER · 独立站进度总看板</p>
          <h1>{esc(brand)} 独立站建站看板</h1>
          <p class="sub-meta">目标域名：{esc(domain)} &nbsp;|&nbsp; 刷新时间：{esc(updated_at)} &nbsp;|&nbsp; 架构：Astro + Cloudflare + Formspree + GA4</p>
        </div>
        <div class="progress-box">
          <div class="progress-nums">
            <span>总体完成进度（{done_count} / {len(stages)} 阶段）</span>
            <span class="progress-pct">{pct}%</span>
          </div>
          <div class="bar-track"><div class="bar-fill"></div></div>
        </div>
      </div>
      {note_banner}
      <div class="quick-bar">{quick_links_html}</div>
    </header>

    {spotlight_html}

    <div class="section-title">
      <h2>全流程 7 阶段路线图</h2>
      <span class="muted-sm">每完成一阶段经电脑+手机验收后锁版，AI 会自动更新此看板</span>
    </div>
    <section class="grid">
      {''.join(stage_cards_html)}
    </section>

    {media_section_html}

    <footer>
      由 <strong>b2b-factory-site-builder</strong> Skill 自动生成 · 本地离线打开，无需服务器 · 随时刷新查看最新进度
    </footer>
  </div>

  <script>
    function copyPrompt(id, btn) {{
      const el = document.getElementById(id);
      if (!el) return;
      const text = el.textContent || "";
      const finish = () => {{
        const old = btn.textContent;
        btn.textContent = "已复制 ✓";
        setTimeout(() => {{ btn.textContent = old; }}, 1800);
      }};
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(text).then(finish).catch(() => fallbackCopy(text, finish));
      }} else {{
        fallbackCopy(text, finish);
      }}
    }}
    function fallbackCopy(text, cb) {{
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {{ document.execCommand("copy"); }} catch (e) {{}}
      document.body.removeChild(ta);
      cb();
    }}
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Update progress.json and render dashboard.html.")
    parser.add_argument("project_dir", help="Project directory containing progress.json")
    parser.add_argument(
        "--set-stage",
        nargs=2,
        action="append",
        metavar=("STAGE_ID", "STATUS"),
        help="Update a stage status (done | in_progress | pending), repeatable",
    )
    parser.add_argument("--brand", help="Update brand name")
    parser.add_argument("--domain", help="Update custom domain")
    parser.add_argument("--note", help="Update top status note")
    parser.add_argument("--local-desktop", help="Set local desktop preview URL")
    parser.add_argument("--local-mobile", help="Set local LAN mobile preview URL")
    parser.add_argument("--live-url", help="Set production live URL")
    parser.add_argument("--github-repo", help="Set GitHub repo URL")
    args = parser.parse_args()

    project_root = Path(args.project_dir).expanduser().resolve()
    progress_path = project_root / "progress.json"
    if not progress_path.exists():
        raise FileNotFoundError(f"progress.json not found in {project_root}. Run init_workspace.py first.")

    data = json.loads(progress_path.read_text(encoding="utf-8"))
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    if args.brand:
        data["brand"] = args.brand
    if args.domain:
        data["domain"] = args.domain
    if args.note is not None:
        data["notes"] = args.note

    links = data.setdefault("links", {})
    if args.local_desktop is not None:
        links["local_desktop"] = args.local_desktop
    if args.local_mobile is not None:
        links["local_mobile"] = args.local_mobile
    if args.live_url is not None:
        links["live_url"] = args.live_url
    if args.github_repo is not None:
        links["github_repo"] = args.github_repo

    if args.set_stage:
        valid = {"done", "in_progress", "pending"}
        for stage_id_str, status in args.set_stage:
            if status not in valid:
                raise ValueError(f"Invalid status '{status}'. Must be one of: {valid}")
            stage_id = int(stage_id_str)
            for s in data.get("stages", []):
                if int(s["id"]) == stage_id:
                    s["status"] = status
                    s["updated_at"] = now

    data["updated_at"] = now
    progress_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    out_html = project_root / "dashboard.html"
    out_html.write_text(render_html(data), encoding="utf-8")
    print(f"DASHBOARD_UPDATED: {out_html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
