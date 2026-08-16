"""Local Lovart config. Secrets live only in ~/.config, never in the repo."""
from __future__ import annotations

import os
import pathlib

CONFIG_DIR = (
    pathlib.Path(os.environ.get("XDG_CONFIG_HOME", str(pathlib.Path.home() / ".config")))
    / "xiaohu-ip-studio"
)
CONFIG_PATH = CONFIG_DIR / "config.yaml"

DEFAULT_LOVART_BASE = "https://lgw.lovart.ai"
DEFAULT_MODEL = "generate_image_gpt_image_2_high"
DEFAULT_TIMEOUT_S = 240
DEFAULT_IMAGE_SIZE = "1024"

LOVART_SCRIPT_CANDIDATES = (
    pathlib.Path.home() / ".agents/skills/lovart-skill/skills/lovart-skill/agent_skill.py",
    pathlib.Path.home() / ".claude/skills/lovart-skill/skills/lovart-skill/agent_skill.py",
    pathlib.Path.home() / "AgentSkills/design/lovart-skill/skills/lovart-skill/agent_skill.py",
)


def parse_simple_yaml(text: str) -> dict:
    """Flat `key: value` yaml. Ignores comments and blank lines."""
    cfg = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or ":" not in s:
            continue
        k, v = s.split(":", 1)
        v = v.split("#", 1)[0].strip().strip('"').strip("'")
        cfg[k.strip()] = v
    return cfg


def mask_secret(value: str) -> str:
    """Never echo a key. Used if any UI must mention that a secret exists."""
    if not value:
        return "(empty)"
    return "********"


def _is_placeholder(value: str) -> bool:
    s = (value or "").strip()
    return (not s) or s.startswith("<")


def has_lovart_keys(cfg: dict) -> bool:
    return not _is_placeholder(cfg.get("access_key", "")) and not _is_placeholder(
        cfg.get("secret_key", "")
    )


def find_lovart_script(explicit: str = "") -> pathlib.Path | None:
    candidates = []
    if explicit:
        candidates.append(pathlib.Path(explicit).expanduser())
    candidates.extend(LOVART_SCRIPT_CANDIDATES)
    return next((p for p in candidates if p.exists()), None)


def load_raw_config() -> dict:
    if not CONFIG_PATH.exists():
        return {}
    return parse_simple_yaml(CONFIG_PATH.read_text(encoding="utf-8"))


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"没找到配置: {CONFIG_PATH}\n  先运行: python3 scripts/illo.py init"
        )
    cfg = load_raw_config()
    if not has_lovart_keys(cfg):
        raise ValueError(
            "config 里没有有效的 Lovart Access Key / Secret Key,"
            "跑 `python3 scripts/illo.py init`"
        )
    cfg.setdefault("backend", "lovart")
    cfg.setdefault("lovart_base_url", DEFAULT_LOVART_BASE)
    cfg.setdefault("model", DEFAULT_MODEL)
    cfg.setdefault("image_size", DEFAULT_IMAGE_SIZE)
    cfg.setdefault("timeout_s", str(DEFAULT_TIMEOUT_S))
    return cfg


def _quote(value: str) -> str:
    return str(value).replace("\\", "\\\\").replace('"', '\\"')


def render_config_yaml(cfg: dict) -> str:
    """Serialize config. Caller is responsible for not logging the result."""
    script = cfg.get("lovart_script") or ""
    return (
        "# xiaohu-ip-studio 生图配置 —— 后端: Lovart Agent OpenAPI\n"
        "# 由 scripts/illo.py init 写入。密钥只存本地(mode 600),永不入库、不打印。\n"
        'backend: "lovart"\n'
        f'lovart_base_url: "{_quote(cfg.get("lovart_base_url") or DEFAULT_LOVART_BASE)}"\n'
        f'access_key: "{_quote(cfg.get("access_key") or "")}"\n'
        f'secret_key: "{_quote(cfg.get("secret_key") or "")}"\n'
        f'lovart_script: "{_quote(script)}"\n'
        f'model: "{_quote(cfg.get("model") or DEFAULT_MODEL)}"\n'
        f'image_size: "{_quote(cfg.get("image_size") or DEFAULT_IMAGE_SIZE)}"\n'
        f'timeout_s: {int(cfg.get("timeout_s") or DEFAULT_TIMEOUT_S)}\n'
    )


def write_config(cfg: dict) -> pathlib.Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(render_config_yaml(cfg), encoding="utf-8")
    os.chmod(CONFIG_PATH, 0o600)
    return CONFIG_PATH
