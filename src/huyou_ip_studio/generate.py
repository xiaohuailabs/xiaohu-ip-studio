#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xiaohu-ip-studio 生图脚本

只走本机 Lovart Agent OpenAPI(AK/SK)。不直连 OpenAI,不读 openai api_key。
配置由 `python3 scripts/illo.py init` 写入 ~/.config/xiaohu-ip-studio/config.yaml。

  文生图:       python3 generate.py --prompt-file p.md --out out.png
  图生图(锁角色): python3 generate.py --prompt-file p.md --reference <锚点图> --out out.png
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys
import time

from huyou_ip_studio.config import DEFAULT_MODEL, find_lovart_script, load_config


def eprint(*a):
    print(*a, file=sys.stderr)


def read_prompt_file(p: str):
    text = pathlib.Path(p).read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---"):
        end = text.find("---", 3)
        if end != -1:
            for line in text[3:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"')
            body = text[end + 3 :].strip()
    if "aspect_ratio" not in meta:
        eprint('[错误] prompt 文件缺 YAML 头的 aspect_ratio(如 aspect_ratio: "4:3")')
        sys.exit(2)
    return meta, body


def _image_dims(data: bytes):
    import struct

    if len(data) < 24:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        try:
            w, h = struct.unpack(">II", data[16:24])
            return (w, h)
        except Exception:
            return None
    if data[:2] == b"\xff\xd8":
        i, n = 2, len(data)
        while i < n - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            m = data[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                try:
                    h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                    return (w, h)
                except Exception:
                    return None
            i += 2 + ((data[i + 2] << 8) + data[i + 3])
        return None
    return None


def sniff_ext(data: bytes) -> str:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:2] == b"\xff\xd8":
        return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    return ""


def _load_lovart_mod(script_path: str):
    p = find_lovart_script(script_path)
    if p is None:
        eprint("[错误] 找不到 lovart agent_skill.py,先确认本机装了 lovart-skill,或在 init 里填 lovart_script")
        sys.exit(2)
    spec = importlib.util.spec_from_file_location("lovart_agent_skill", p)
    if spec is None or spec.loader is None:
        eprint(f"[错误] 无法加载 {p}")
        sys.exit(2)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, p


def run_lovart(cfg, body, aspect, refs, out, timeout):
    """Upload refs → Lovart chat(include_tools=model) → download first image."""
    mod, script = _load_lovart_mod(cfg.get("lovart_script", ""))
    eprint(f"[lovart] script={script}")
    skill = mod.AgentSkill(
        base_url=cfg.get("lovart_base_url", "https://lgw.lovart.ai"),
        access_key=cfg["access_key"],
        secret_key=cfg["secret_key"],
        timeout=timeout,
    )
    attachments = []
    for r in refs:
        rp = pathlib.Path(r)
        url = skill.upload_file(str(rp.resolve()))
        attachments.append(url)
        eprint(f"[lovart] uploaded {rp.name}")
    model = cfg.get("model") or DEFAULT_MODEL
    prompt = (
        f"Generate ONE standalone {aspect} illustration from this prompt. "
        "Do not add extra panels or a second image. "
        "If reference images are attached, lock the character identity to them.\n\n"
        + body
    )
    last_err = None
    for attempt in (1, 2):
        try:
            result = skill.chat(
                prompt=prompt,
                attachments=attachments or None,
                include_tools=[model],
                mode="fast",
                timeout=timeout,
            )
        except Exception as e:
            last_err = str(e)
            eprint(f"[lovart {attempt}/2] {last_err}")
            time.sleep(2 ** (attempt - 1))
            continue
        if result.get("final_status") == "pending_confirmation":
            last_err = "pending_confirmation: 高成本操作需在 Lovart 确认"
            eprint(f"[lovart {attempt}/2] {last_err}")
            continue
        if result.get("generation_succeeded") is False:
            last_err = result.get("agent_message") or result.get("warning") or "done but no artifact"
            eprint(f"[lovart {attempt}/2] {last_err}")
            continue
        tmpdir = str(pathlib.Path(out).resolve().parent / ".lovart-tmp")
        dl = skill.download_artifacts(result, output_dir=tmpdir, prefix="xiaohu")
        imgs = [d for d in dl if d.get("local_path")]
        if not imgs:
            last_err = "任务完成但没下到图片"
            eprint(f"[lovart {attempt}/2] {last_err}")
            continue
        dest = pathlib.Path(out)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(pathlib.Path(imgs[0]["local_path"]).read_bytes())
        return str(dest.resolve())
    eprint(f"[失败] lovart 两次都没成: {last_err}")
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--reference", nargs="*", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=None)
    args = ap.parse_args()

    try:
        cfg = load_config()
    except (FileNotFoundError, ValueError) as e:
        eprint(f"[错误] {e}")
        sys.exit(2)

    model = args.model or cfg.get("model", DEFAULT_MODEL)
    timeout = int(cfg.get("timeout_s", 240))
    meta, body = read_prompt_file(args.prompt_file)
    aspect = meta.get("aspect_ratio", "1:1")
    eprint(f"[生图] backend=lovart model={model} aspect={aspect} reference={len(args.reference)} 张")

    out = run_lovart(cfg, body, aspect, args.reference, args.out, timeout)
    result = {"path": out, "backend": "lovart", "model": model, "aspect": aspect}
    try:
        raw = pathlib.Path(out).read_bytes()
        ext = sniff_ext(raw)
        cur = pathlib.Path(out).suffix.lower().lstrip(".")
        if ext and cur != ext and not (ext == "jpg" and cur == "jpeg"):
            newp = str(pathlib.Path(out).with_suffix("." + ext))
            pathlib.Path(out).rename(newp)
            out = newp
            result["path"] = out
        wh = _image_dims(raw)
        if wh:
            result["width"], result["height"] = wh
    except Exception:
        pass
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
