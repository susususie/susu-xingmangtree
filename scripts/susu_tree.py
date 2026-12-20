#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""苏苏星芒树：一条命令完成「拾光圣诞」3D 手势粒子树的照片装入、配色切换、
桌面快捷方式生成、服务校验与浏览器打开。

底层始终调用 shiguang-christmas-tree 技能的 deploy_tree.py，不重写网页。
默认配色为金色（champagne / 鎏金星夜）。
"""

import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

SCAN_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp", ".gif"}
BROWSER_FORMATS = {"png", "jpeg", "webp"}
MAX_PHOTOS = 21
THEMES = ("classic", "ice", "rose", "champagne")
THEME_ALIASES = {"gold": "classic", "金色": "classic"}
DEFAULT_THEME = "classic"  # 原版「松绿暖金」：绿树身 + 暖金灯光，即初始金色外观
DEFAULT_HEADLINE = "送给你的圣诞礼物"


def log(msg):
    print(msg, flush=True)


def image_size(path):
    """不依赖 Pillow，读取 PNG/JPEG/WebP/GIF/BMP 的宽高。失败返回 (0, 0)。"""
    try:
        with open(path, "rb") as f:
            head = f.read(32)
            if len(head) < 16:
                return 0, 0
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", head[16:24])
                return w, h
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(1)
                    if not b:
                        break
                    if b != b"\xff":
                        continue
                    marker = f.read(1)
                    while marker == b"\xff":
                        marker = f.read(1)
                    if not marker:
                        break
                    m = marker[0]
                    if m in (0xD8, 0xD9):
                        continue
                    seg = f.read(2)
                    if len(seg) < 2:
                        break
                    seg_len = struct.unpack(">H", seg)[0]
                    if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                        data = f.read(5)
                        if len(data) < 5:
                            break
                        h, w = struct.unpack(">HH", data[1:5])
                        return w, h
                    f.seek(seg_len - 2, 1)
                return 0, 0
            if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
                fourcc = head[12:16]
                if fourcc == b"VP8X":
                    w = int.from_bytes(head[24:27], "little") + 1
                    h = int.from_bytes(head[27:30], "little") + 1
                    return w, h
                if fourcc == b"VP8 ":
                    w = struct.unpack("<H", head[26:28])[0] & 0x3FFF
                    h = struct.unpack("<H", head[28:30])[0] & 0x3FFF
                    return w, h
                if fourcc == b"VP8L":
                    bits = int.from_bytes(head[21:25], "little")
                    w = (bits & 0x3FFF) + 1
                    h = ((bits >> 14) & 0x3FFF) + 1
                    return w, h
                return 0, 0
            if head[:6] in (b"GIF87a", b"GIF89a"):
                w, h = struct.unpack("<HH", head[6:10])
                return w, h
            if head[:2] == b"BM":
                w, h = struct.unpack("<ii", head[18:26])
                return abs(w), abs(h)
    except Exception:
        pass
    return 0, 0


def sniff_format(path):
    """按文件头判断真实格式，防止扩展名伪装（例如 TIFF 改名成 .png）。"""
    try:
        with open(path, "rb") as f:
            b = f.read(16)
    except Exception:
        return "unknown"
    if b.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if b.startswith(b"\xff\xd8"):
        return "jpeg"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "webp"
    if b[:4] in (b"II*\x00", b"MM\x00*"):
        return "tiff"
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if b[:2] == b"BM":
        return "bmp"
    return "unknown"


def convert_to_png(src: Path, staging: Path):
    """用 Windows 自带 System.Drawing 把非网页格式转成真正的 PNG。"""
    if not sys.platform.startswith("win"):
        return None
    out = staging / (src.stem[:40] + "-" + str(abs(hash(str(src))) % 100000) + ".png")
    ps = (
        "Add-Type -AssemblyName System.Drawing;"
        "$i=[System.Drawing.Image]::FromFile('{src}');"
        "$b=New-Object System.Drawing.Bitmap($i.Width,$i.Height);"
        "$g=[System.Drawing.Graphics]::FromImage($b);"
        "$g.DrawImage($i,0,0,$i.Width,$i.Height);"
        "$b.Save('{out}',[System.Drawing.Imaging.ImageFormat]::Png);"
        "$g.Dispose();$b.Dispose();$i.Dispose()"
    ).format(src=str(src).replace("'", "''"), out=str(out).replace("'", "''"))
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
        capture_output=True, text=True,
    )
    return out if proc.returncode == 0 and out.is_file() and out.stat().st_size > 0 else None


def normalize_image(src: Path, fmt: str, staging: Path):
    """把图片变成底层 deployer 认得的扩展名；非网页格式转 PNG。

    注意：以内容为准，不信任扩展名。例如 .tif 里其实是 PNG 的情况，
    直接改名成 .png 即可，不会被 deployer 的扩展名白名单丢掉。
    """
    ext = src.suffix.lower()
    proper = {"png": {".png"}, "jpeg": {".jpg", ".jpeg"}, "webp": {".webp"}}
    if fmt in proper and ext in proper[fmt]:
        return src
    if fmt in BROWSER_FORMATS:
        suffix = ".jpg" if fmt == "jpeg" else "." + fmt
        out = staging / (src.stem[:40] + "-" + str(abs(hash(str(src))) % 100000) + suffix)
        shutil.copy2(src, out)
        return out
    return convert_to_png(src, staging)


def collect_photos(folder: Path, limit: int, staging: Path):
    files = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in SCAN_EXTS]
    ranked, unsupported, converted = [], [], 0
    for p in files:
        fmt = sniff_format(p)
        src = normalize_image(p, fmt, staging)
        if not src:
            unsupported.append(p)
            continue
        if src != p and fmt not in BROWSER_FORMATS:
            converted += 1
        w, h = image_size(src)
        if not w or not h:
            unsupported.append(p)
            continue
        ranked.append({
            "path": src, "origin": p, "w": w, "h": h,
            "area": w * h, "size": src.stat().st_size,
        })
    ranked.sort(key=lambda i: (i["area"], i["size"]), reverse=True)
    dropped = ranked[limit:]
    return ranked[:limit], dropped, len(files), unsupported, converted


def find_deployer(explicit=None):
    if explicit:
        p = Path(explicit).expanduser()
        return p if p.is_file() else None
    here = Path(__file__).resolve().parent
    candidates = [
        # 仓库自带副本（克隆/安装本仓库后走这条）
        here.parent / "vendor" / "shiguang-christmas-tree" / "scripts" / "deploy_tree.py",
        # 同级技能目录里的 shiguang-christmas-tree
        here.parent.parent / "shiguang-christmas-tree" / "scripts" / "deploy_tree.py",
        here.parent / "shiguang-christmas-tree" / "scripts" / "deploy_tree.py",
    ]
    for c in candidates:
        if c.is_file():
            return c
    return None


def run_deployer(deployer, args, theme):
    cmd = [sys.executable, str(deployer), "--dest", str(args.dest)]
    if theme:
        cmd += ["--theme", theme]
    if args.headline:
        cmd += ["--headline", args.headline]
    if args.subtitle:
        cmd += ["--subtitle", args.subtitle]
    if args.shape:
        cmd += ["--shape", args.shape]
    if args.port:
        cmd += ["--port", str(args.port)]
    if args.bell:
        cmd += ["--bell-sound"]
    if args.no_bell:
        cmd += ["--no-bell-sound"]
    for key in ("tree_brightness", "cloud_brightness", "glow", "twinkle"):
        val = getattr(args, key)
        if val is not None:
            cmd += ["--" + key.replace("_", "-"), str(val)]
    if args.photos:
        cmd += ["--photo-count", str(len(args.photos))]
        for p in args.photos:
            cmd += ["--photo", str(p)]
    if args.assets_source:
        cmd += ["--assets-source", args.assets_source]
    if args.no_open:
        cmd += ["--no-open"]

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (proc.stdout or "") + (proc.stderr or "")
    info = {}
    for line in out.splitlines():
        if "=" in line and line.split("=", 1)[0] in {
            "DEST", "URL", "GESTURE_READY", "PHOTOS_LOADED", "THEME", "LAUNCHER"
        }:
            k, v = line.split("=", 1)
            info[k.strip()] = v.strip()
    if proc.returncode != 0 or "DEST" not in info:
        log(out.strip())
        raise SystemExit("部署失败：deploy_tree.py 未输出 DEST，请检查上方日志。")
    return info


def retitle_photos(config_path: Path, prefix: str):
    if not prefix:
        return 0
    data = json.loads(config_path.read_text(encoding="utf-8"))
    photos = data.get("photos", [])
    for i, p in enumerate(photos, 1):
        p["title"] = "{} · {:02d}".format(prefix, i)
    data["configVersion"] = str(int(time.time() * 1000))
    config_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(photos)


def make_shortcut(dest: Path, name: str):
    bats = sorted(dest.glob("*.bat"))
    if not bats:
        return None
    target = next((b for b in bats if "打开" in b.name), bats[0])
    desktop = Path(os.path.expanduser("~")) / "Desktop"
    if not desktop.is_dir():
        desktop = Path(os.path.expanduser("~")) / "OneDrive" / "Desktop"
    if not desktop.is_dir():
        return None
    lnk = desktop / (name + ".lnk")
    ps = (
        "$ws = New-Object -ComObject WScript.Shell;"
        "$s = $ws.CreateShortcut('{lnk}');"
        "$s.TargetPath = '{tgt}';"
        "$s.WorkingDirectory = '{wd}';"
        "$s.Description = '拾光圣诞 · 3D 手势粒子圣诞树';"
        "$s.WindowStyle = 7;"
        "$s.IconLocation = 'C:\\Windows\\System32\\shell32.dll,171';"
        "$s.Save()"
    ).format(
        lnk=str(lnk).replace("'", "''"),
        tgt=str(target).replace("'", "''"),
        wd=str(dest).replace("'", "''"),
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
        capture_output=True, text=True,
    )
    return str(lnk) if lnk.is_file() else None


def check_http(url: str, timeout=8):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status
    except Exception as exc:
        return "ERR:{}".format(exc)


def open_browser(url: str):
    try:
        if sys.platform.startswith("win"):
            os.startfile(url)  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.run(["open", url], check=False)
        else:
            subprocess.run(["xdg-open", url], check=False)
        return True
    except Exception:
        return False


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="苏苏星芒树一键部署（默认金色）")
    ap.add_argument("--photos-dir", help="照片文件夹（递归收集 jpg/png/webp，最多 21 张）")
    ap.add_argument("--photo", action="append", default=[], help="单张照片，可重复，最多 21 张")
    ap.add_argument("--headline", default=None,
                    help="首页大标题，用 \\n 换行；首次部署默认「%s」，--refresh 时不传则保留原标题" % DEFAULT_HEADLINE)
    ap.add_argument("--subtitle", help="首页副标题")
    ap.add_argument("--theme", choices=sorted(THEMES) + ["gold"],
                    help="配色：classic/gold 松绿暖金（默认金色）、champagne 鎏金星夜、rose 樱花粉、ice 冰雪蓝")
    ap.add_argument("--shape", choices=["tree", "cloud", "ring", "heart"])
    ap.add_argument("--title-prefix", default="", help="照片球标题前缀，默认空（沿用原文件名）；传「某某」则产出「某某 · 01」")
    ap.add_argument("--max-photos", type=int, default=MAX_PHOTOS)
    ap.add_argument("--dest", default=str(Path(os.path.expanduser("~")) / "Desktop" / "拾光圣诞"))
    ap.add_argument("--shortcut-name", default="拾光圣诞树")
    ap.add_argument("--port", type=int)
    ap.add_argument("--bell", action="store_true")
    ap.add_argument("--no-bell", action="store_true")
    ap.add_argument("--tree-brightness", type=int)
    ap.add_argument("--cloud-brightness", type=int)
    ap.add_argument("--glow", type=int)
    ap.add_argument("--twinkle", type=int)
    ap.add_argument("--assets-source")
    ap.add_argument("--deployer", help="shiguang 技能 deploy_tree.py 路径，默认自动查找")
    ap.add_argument("--refresh", action="store_true", help="不改照片和标题，仅按现有配置重新部署并打开")
    ap.add_argument("--no-shortcut", action="store_true")
    ap.add_argument("--no-open", action="store_true")
    return ap.parse_args(argv)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args()
    args.max_photos = max(1, min(args.max_photos, MAX_PHOTOS))

    deployer = find_deployer(args.deployer)
    if not deployer:
        raise SystemExit(
            "找不到 deploy_tree.py。本仓库自带 vendor/shiguang-christmas-tree/scripts/deploy_tree.py，"
            "若缺失说明仓库不完整，请重新 clone；也可以用 --deployer 指定路径。"
        )

    theme = None
    if args.theme:
        theme = THEME_ALIASES.get(args.theme, args.theme)
    elif not args.refresh:
        theme = DEFAULT_THEME

    if theme is None:
        # --refresh 且未指定主题：沿用现有配置，避免被底层默认值覆盖
        try:
            current = json.loads((Path(args.dest) / "custom-config.json").read_text(encoding="utf-8"))
            theme = current.get("theme") or DEFAULT_THEME
        except Exception:
            theme = DEFAULT_THEME

    if not args.headline and not args.refresh:
        args.headline = DEFAULT_HEADLINE

    args.photos = [Path(p).expanduser().resolve() for p in args.photo]
    dropped, unsupported, staging = [], [], None
    if args.photos_dir and not args.refresh:
        folder = Path(args.photos_dir).expanduser().resolve()
        if not folder.is_dir():
            raise SystemExit("照片文件夹不存在：{}".format(folder))
        staging = Path(tempfile.mkdtemp(prefix="susu-tree-photos-"))
        picked, dropped, total, unsupported, converted = collect_photos(
            folder, args.max_photos - len(args.photos), staging
        )
        if not picked and not args.photos:
            raise SystemExit("文件夹里没有可用照片：{}".format(folder))
        args.photos += [i["path"] for i in picked]
        log("扫描到 {} 个文件，可用 {} 张，选用 {} 张（格式转换 {} 张）。".format(
            total, len(picked) + len(dropped), len(args.photos), converted))
        if unsupported:
            log("UNSUPPORTED=" + ", ".join(p.name for p in unsupported))
    elif not args.refresh and not args.photos:
        raise SystemExit("请提供 --photos-dir 或 --photo；只换主题请加 --refresh。")

    try:
        info = run_deployer(deployer, args, theme)
    finally:
        if staging and staging.is_dir():
            for f in staging.glob("*"):
                try:
                    f.unlink()
                except OSError:
                    pass
            try:
                staging.rmdir()
            except OSError:
                pass

    dest = Path(info["DEST"])
    config = dest / "custom-config.json"
    retitled = 0
    if args.photos:
        retitled = retitle_photos(config, args.title_prefix.strip())

    shortcut = None
    if not args.no_shortcut:
        shortcut = make_shortcut(dest, args.shortcut_name)

    url = info.get("URL", "")
    status = check_http(url) if url else "ERR:no-url"

    opened = False
    if url and not args.no_open:
        opened = open_browser(url)

    log("DEST=" + str(dest))
    log("URL=" + url)
    log("THEME=" + info.get("THEME", theme or "unchanged"))
    log("PHOTOS=" + info.get("PHOTOS_LOADED", "0"))
    try:
        cfg = json.loads(config.read_text(encoding="utf-8"))
        log("TITLE=" + str(cfg.get("headline", "")))
    except Exception:
        log("TITLE=")
    log("GESTURE_READY=" + info.get("GESTURE_READY", "false"))
    log("SHORTCUT=" + (shortcut or "none"))
    log("TITLED=" + str(retitled))
    log("HTTP=" + str(status))
    log("OPENED=" + str(opened))
    if dropped:
        log("DROPPED=" + ", ".join(d["origin"].name for d in dropped))


if __name__ == "__main__":
    main()
