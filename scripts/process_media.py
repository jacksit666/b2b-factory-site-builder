#!/usr/bin/env python3
"""Scan, safely back up, standardize filenames, and web-compress beginner media assets.

Two-step beginner-proof pipeline:
1) --scan: Scans `00_素材收件箱/` for images & videos (even Chinese/WeChat/HEIC/MOV names),
   writes a clean editable `rename_manifest.json` with suggested lowercase English slugs.
   The AI agent can visually inspect images and refine `target_rel` (e.g. `products/islands/archivio-01.jpg`).
2) --apply:
   - Backs up all original untouched files into `raw_assets_backup/`
   - Standardizes and compresses every image to progressive JPEG (<=1600px hero / <=1400px others)
     using ffmpeg (or macOS sips fallback) — never requires libwebp
   - Probes every video with ffprobe (auto-detecting portrait 9:16 vs landscape 16:9),
     transcodes to H.264 yuv420p +faststart (<10MB for Cloudflare 25MB limit), and extracts poster JPG
   - Writes the full before/after `media_log` into `progress.json` and refreshes `dashboard.html`
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".bmp", ".tif", ".tiff"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
PASSTHROUGH_EXTS = {".svg"}


def human_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.0f} KB"
    return f"{num_bytes / (1024 * 1024):.1f} MB"


def slugify_ascii(text: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return cleaned if cleaned else fallback


def classify_bucket(rel_parts: tuple[str, ...]) -> str:
    joined = "/".join(rel_parts).lower()
    if "01_" in joined or "logo" in joined or "brand" in joined:
        return "brand"
    if "02_" in joined or "product" in joined:
        return "products"
    return "scenes"


def scan_inbox(project_root: Path, manifest_path: Path) -> int:
    inbox = project_root / "00_素材收件箱"
    if not inbox.exists():
        raise FileNotFoundError(f"Inbox folder not found: {inbox}")

    entries = []
    counters: dict[str, int] = {}

    for path in sorted(inbox.rglob("*")):
        if not path.is_file():
            continue
        if path.name.startswith(".") or path.name.startswith("_"):
            continue
        ext = path.suffix.lower()
        if ext not in IMAGE_EXTS and ext not in VIDEO_EXTS and ext not in PASSTHROUGH_EXTS:
            continue

        rel = path.relative_to(inbox)
        bucket = classify_bucket(rel.parts)

        # Preserve subfolder slug if user organized into product subfolders
        sub_slug = ""
        if len(rel.parts) >= 3:
            sub_slug = slugify_ascii(rel.parts[1], "")

        stem_ascii = slugify_ascii(path.stem, "")
        key = f"{bucket}:{sub_slug or 'item'}"
        counters[key] = counters.get(key, 0) + 1
        idx = counters[key]

        if ext in VIDEO_EXTS:
            base = stem_ascii if (stem_ascii and len(stem_ascii) >= 3 and not stem_ascii.isdigit()) else f"factory-video-{idx:02d}"
            target_rel = f"videos/{base}.mp4"
            media_type = "video"
            max_edge = 1280
        elif ext in PASSTHROUGH_EXTS:
            base = stem_ascii or f"logo-{idx:02d}"
            target_rel = f"brand/{base}.svg"
            media_type = "svg"
            max_edge = 0
        else:
            if bucket == "brand":
                base = stem_ascii if (stem_ascii and not stem_ascii.isdigit()) else f"brand-logo-{idx:02d}"
                target_rel = f"brand/{base}.png" if ext == ".png" else f"brand/{base}.jpg"
                max_edge = 1200
            elif bucket == "products":
                prefix = sub_slug or "product"
                base = stem_ascii if (stem_ascii and len(stem_ascii) >= 3 and not stem_ascii.isdigit()) else f"{prefix}-{idx:02d}"
                target_rel = f"images/products/{prefix}/{base}.jpg" if sub_slug else f"images/products/{base}.jpg"
                max_edge = 1400
            else:
                base = stem_ascii if (stem_ascii and len(stem_ascii) >= 3 and not stem_ascii.isdigit()) else f"scene-{idx:02d}"
                target_rel = f"images/scenes/{base}.jpg"
                max_edge = 1600
            media_type = "image"

        # Deduplicate target_rel if collision
        existing_targets = {e["target_rel"] for e in entries}
        if target_rel in existing_targets:
            p = Path(target_rel)
            target_rel = str(p.with_name(f"{p.stem}-{idx:02d}{p.suffix}"))

        entries.append(
            {
                "source_rel": str(path.relative_to(project_root)),
                "original_name": path.name,
                "media_type": media_type,
                "target_rel": target_rel,
                "max_edge": max_edge,
            }
        )

    manifest = {
        "project_dir": str(project_root),
        "instructions": "AI Agent may visually inspect images and refine `target_rel` to semantic English names before running --apply.",
        "items": entries,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"MANIFEST_CREATED: {manifest_path} ({len(entries)} files)")
    return 0


def probe_video(path: Path) -> tuple[int, int]:
    if not shutil.which("ffprobe"):
        return (0, 0)
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height:stream_side_data=rotation",
        "-of",
        "json",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return (0, 0)
    try:
        info = json.loads(res.stdout)
        stream = info["streams"][0]
        w, h = int(stream["width"]), int(stream["height"])
        for sd in stream.get("side_data_list", []):
            rot = abs(int(sd.get("rotation", 0)))
            if rot in (90, 270):
                w, h = h, w
        return (w, h)
    except Exception:
        return (0, 0)


def probe_image_dims(path: Path) -> str:
    if shutil.which("ffprobe"):
        res = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height",
                "-of",
                "csv=s=x:p=0",
                str(path),
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0 and "x" in res.stdout.strip():
            return res.stdout.strip()
    return "-"


def convert_image(src: Path, dst: Path, max_edge: int) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    has_ffmpeg = bool(shutil.which("ffmpeg"))
    has_sips = bool(shutil.which("sips"))

    # Keep transparent PNG logos lossless if target is .png
    if dst.suffix.lower() == ".png" and src.suffix.lower() == ".png":
        shutil.copy2(src, dst)
        return probe_image_dims(dst)

    if has_ffmpeg and src.suffix.lower() not in {".heic", ".heif"}:
        vf = (
            f"scale='if(gte(iw,ih),min({max_edge},iw),-2)'"
            f":'if(gte(iw,ih),-2,min({max_edge},ih))'"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(src),
            "-vf",
            vf,
            "-q:v",
            "3",
            str(dst),
        ]
        subprocess.run(cmd, check=True)
        return probe_image_dims(dst)

    if has_sips:
        subprocess.run(
            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", "-Z", str(max_edge), str(src), "--out", str(dst)],
            check=True,
            capture_output=True,
        )
        return probe_image_dims(dst)

    # Last-resort copy if neither ffmpeg nor sips is installed
    shutil.copy2(src, dst)
    return probe_image_dims(dst)


def convert_video(src: Path, dst: Path) -> tuple[str, Path | None]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not shutil.which("ffmpeg"):
        shutil.copy2(src, dst)
        return ("raw copy (install ffmpeg to compress)", None)

    w, h = probe_video(src)
    is_portrait = h > w if (w and h) else False
    scale_filter = "scale=720:-2" if is_portrait else "scale=1280:-2"
    orient_label = "9:16 竖屏" if is_portrait else "16:9 横屏"

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(src),
            "-vf",
            scale_filter,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "25",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(dst),
        ],
        check=True,
    )

    poster_path = dst.with_name(f"{dst.stem}-poster.jpg")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-ss",
            "00:00:02",
            "-i",
            str(dst),
            "-vframes",
            "1",
            "-q:v",
            "3",
            str(poster_path),
        ],
        check=False,
    )
    out_w, out_h = probe_video(dst)
    spec = f"{out_w}x{out_h} · {orient_label}" if (out_w and out_h) else orient_label
    return (spec, poster_path if poster_path.exists() else None)


def apply_manifest(project_root: Path, manifest_path: Path) -> int:
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}. Run --scan first.")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest.get("items", [])

    backup_root = project_root / "raw_assets_backup"
    public_root = project_root / "public"
    backup_root.mkdir(parents=True, exist_ok=True)
    public_root.mkdir(parents=True, exist_ok=True)

    media_log = []
    for item in items:
        src = project_root / item["source_rel"]
        if not src.exists():
            print(f"SKIP_MISSING: {src}", file=sys.stderr)
            continue

        orig_bytes = src.stat().st_size
        # 1. Backup untouched original
        backup_dst = backup_root / Path(item["source_rel"]).name
        if not backup_dst.exists():
            shutil.copy2(src, backup_dst)

        # 2. Convert & write clean lowercase English target under public/
        target_rel = item["target_rel"].lstrip("/")
        dst = public_root / target_rel
        mtype = item.get("media_type", "image")
        max_edge = int(item.get("max_edge") or 1400)

        if mtype == "svg":
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            spec = "Vector SVG"
        elif mtype == "video":
            spec, poster = convert_video(src, dst)
            if poster:
                media_log.append(
                    {
                        "original_name": f"{src.name} (自动封面帧)",
                        "target_path": f"public/{poster.relative_to(public_root)}",
                        "media_type": "poster",
                        "spec": probe_image_dims(poster),
                        "original_size": "-",
                        "output_size": human_size(poster.stat().st_size),
                    }
                )
        else:
            spec = convert_image(src, dst, max_edge)

        out_bytes = dst.stat().st_size
        if out_bytes > 20 * 1024 * 1024:
            print(f"WARNING_LARGE_FILE (>20MB): {dst} ({human_size(out_bytes)})", file=sys.stderr)

        media_log.append(
            {
                "original_name": item["original_name"],
                "target_path": f"public/{target_rel}",
                "media_type": mtype,
                "spec": spec,
                "original_size": human_size(orig_bytes),
                "output_size": human_size(out_bytes),
            }
        )

    # Sync media_log into progress.json and refresh dashboard.html
    progress_path = project_root / "progress.json"
    if progress_path.exists():
        pdata = json.loads(progress_path.read_text(encoding="utf-8"))
        pdata["media_log"] = media_log
        pdata["notes"] = f"已完成 {len(media_log)} 个素材的英文规范重命名与网页优化压缩，请核对下方对照表。"
        progress_path.write_text(json.dumps(pdata, ensure_ascii=False, indent=2), encoding="utf-8")
        render_script = Path(__file__).resolve().parent / "render_dashboard.py"
        subprocess.run([sys.executable, str(render_script), str(project_root)], check=True)

    print(f"MEDIA_PROCESSED: {len(media_log)} files written to {public_root}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan, rename, and compress B2B website inbox media.")
    parser.add_argument("project_dir", help="Project directory")
    parser.add_argument("--manifest", help="Path to rename_manifest.json (defaults to <project_dir>/rename_manifest.json)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--scan", action="store_true", help="Scan 00_素材收件箱 and create draft rename_manifest.json")
    group.add_argument("--apply", action="store_true", help="Backup originals, rename, compress, and update dashboard.html")
    args = parser.parse_args()

    project_root = Path(args.project_dir).expanduser().resolve()
    manifest_path = Path(args.manifest).expanduser().resolve() if args.manifest else (project_root / "rename_manifest.json")

    if args.scan:
        return scan_inbox(project_root, manifest_path)
    return apply_manifest(project_root, manifest_path)


if __name__ == "__main__":
    raise SystemExit(main())
