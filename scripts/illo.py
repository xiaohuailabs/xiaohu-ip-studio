#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xiaohu-ip-studio CLI: init(填 Lovart 图像 API key) / doctor(自检)。"""
from __future__ import annotations

import getpass
import pathlib
import sys

_SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from config import (
    CONFIG_PATH,
    DEFAULT_LOVART_BASE,
    DEFAULT_MODEL,
    has_lovart_keys,
    load_raw_config,
    write_config,
)


def find_skill_dir() -> pathlib.Path:
    """Repo / skill root: directory that contains SKILL.md + characters/."""
    here = pathlib.Path(__file__).resolve().parent
    for p in [here, *here.parents]:
        if (p / "SKILL.md").exists() and (p / "characters").is_dir():
            return p
    return here.parent.parent


SKILL_DIR = find_skill_dir()


def _prompt_secret(label: str, already_saved: bool) -> str:
    hint = " [已保存, 回车保留]" if already_saved else ""
    return getpass.getpass(f"{label}{hint}: ").strip()


def cmd_init():
    print("=== xiaohu-ip-studio 配置生图 ===")
    print(f"配置将写到: {CONFIG_PATH}")
    print("后端是本 skill 内的 Lovart 客户端。密钥只存本地、永不入库、输入不回显。\n")

    existing = load_raw_config()
    if has_lovart_keys(existing):
        print("检测到已有 Lovart 配置（密钥已隐藏，不会打印）。回车保留原值，输入则覆盖。\n")

    ak = _prompt_secret("Lovart Access Key", has_lovart_keys(existing))
    sk = _prompt_secret("Lovart Secret Key", has_lovart_keys(existing))
    if not ak:
        ak = existing.get("access_key", "")
    if not sk:
        sk = existing.get("secret_key", "")
    if not has_lovart_keys({"access_key": ak, "secret_key": sk}):
        print("[中止] 没填齐 Access Key / Secret Key。")
        sys.exit(2)

    default_model = existing.get("model") or DEFAULT_MODEL
    model = input(f"Lovart 图像模型 [{default_model}]: ").strip() or default_model
    default_base = existing.get("lovart_base_url") or DEFAULT_LOVART_BASE
    base = input(f"Lovart base_url [{default_base}]: ").strip() or default_base

    write_config(
        {
            "lovart_base_url": base,
            "access_key": ak,
            "secret_key": sk,
            "model": model,
            "image_size": existing.get("image_size") or "1024",
            "timeout_s": existing.get("timeout_s") or "240",
        }
    )
    print(f"\n✅ 已写入 {CONFIG_PATH} (mode 600, 密钥不回显)")
    print("  自检: python3 scripts/illo.py doctor")


def cmd_doctor():
    ok = True
    print("=== doctor 自检 ===")
    print(f"[*] python: {sys.version.split()[0]}")
    cfg = load_raw_config()
    if not cfg:
        print(f"[!!] config 不存在: {CONFIG_PATH}  → 跑 init")
        ok = False
    else:
        if has_lovart_keys(cfg):
            print(f"[OK] config: {CONFIG_PATH} (Lovart AK/SK 已填, 已隐藏)")
        elif cfg.get("api_key") and not cfg.get("access_key"):
            print(f"[!!] config: {CONFIG_PATH} 还是旧的 OpenAI api_key,请重新跑 init 改填 Lovart 图像 API key")
            ok = False
        else:
            print(f"[!!] config: {CONFIG_PATH} (缺 Lovart AK/SK → 跑 init)")
            ok = False
        print("[*] resolved backend: lovart (skill)")
        try:
            from lovart import AgentSkill  # noqa: F401

            print("[OK] lovart 依赖: scripts/lovart/")
        except Exception as e:
            print(f"[!!] lovart 依赖导入失败: {e}")
            ok = False

    chars = SKILL_DIR / "characters"
    food = SKILL_DIR / "food-mascots"
    char_dirs = [d for d in chars.iterdir() if d.is_dir()] if chars.exists() else []
    food_dirs = [d for d in food.iterdir() if d.is_dir()] if food.exists() else []
    all_dirs = char_dirs + food_dirs
    n = len(all_dirs)
    print(f"[{'OK' if n > 0 else '!!'}] 角色库: {n} 个角色(手绘线稿 {len(char_dirs)} + 谐音梗 meme {len(food_dirs)})")
    if all_dirs:
        missing_any = [
            d.name
            for d in sorted(all_dirs, key=lambda d: d.name)
            if not ((d / "refs").exists() and list((d / "refs").glob("*.png")))
        ]
        missing_std = [
            d.name
            for d in sorted(all_dirs, key=lambda d: d.name)
            if not (d / "refs" / f"{d.name}-锚点.png").exists()
        ]
        if missing_any:
            print(f"[!!] 锚点图缺失 ({len(missing_any)}): {', '.join(missing_any)}")
            ok = False
        else:
            print(f"[OK] 锚点图: {n} 个角色全部齐全")
        if missing_std:
            print(f"[!!] 标准文件名缺失 refs/<名>-锚点.png ({len(missing_std)}): {', '.join(missing_std)}")
            ok = False
        else:
            print(f"[OK] 标准锚点名: 每个角色都有 <名>-锚点.png")
    gen = SKILL_DIR / "scripts" / "generate.py"
    print(f"[{'OK' if gen.exists() else '!!'}] 生图脚本: {'在' if gen.exists() else '缺'}")
    print("=== " + ("✅ 就绪,可以配图了" if ok else "❌ 有问题,见上") + " ===")
    sys.exit(0 if ok else 1)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "doctor"
    if cmd == "init":
        cmd_init()
    elif cmd == "doctor":
        cmd_doctor()
    else:
        print("用法: python3 scripts/illo.py [init|doctor]")
        sys.exit(2)


if __name__ == "__main__":
    main()
