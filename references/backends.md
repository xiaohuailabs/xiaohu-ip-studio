# 生图后端

本技能只走**仓库内 vendored 的 Lovart 客户端**(`src/huyou_ip_studio/lovart/`)——不直连 OpenAI,不调用本机 `~/.claude/skills/lovart-skill`。**不内置任何密钥,你填自己的 Lovart Access Key / Secret Key。**

## 一次性配置

```bash
python3 scripts/illo.py init     # 引导填图像 API key(Lovart AK/SK,输入不回显)
python3 scripts/illo.py doctor   # 自检:key / Lovart 脚本 / 角色库是否就绪
```

配置写到 `~/.config/xiaohu-ip-studio/config.yaml`(mode 600,只存本地,永不入库)。`init` 和 `doctor` **不会打印密钥**。已有配置再跑 `init`,回车即可保留原值。

| 字段 | 说明 |
|---|---|
| `backend` | 固定 `lovart` |
| `lovart_base_url` | 默认 `https://lgw.lovart.ai` |
| `access_key` / `secret_key` | 你的 Lovart Access Key / Secret Key |
| `model` | Lovart IMAGE 工具名,默认 `generate_image_gpt_image_2_high` |

## 调用

```bash
# 文生图
python3 scripts/generate.py --prompt-file p.md --out out.png

# 图生图(锁角色,先 upload 锚点再当 attachment)
python3 scripts/generate.py --prompt-file p.md \
  --reference characters/<名>/refs/<名>-锚点.png --out out.png
```

prompt 文件格式(YAML 头 `aspect_ratio` 必填 + 正文):

```
---
aspect_ratio: "4:3"
---
正文 prompt……
```

## 说明

- 生图只 import 仓库内的 `huyou_ip_studio.lovart.AgentSkill`。客户端源码在 `src/huyou_ip_studio/lovart/agent_skill.py`。
- `--reference` 支持多张,先 upload 再作为 attachment 锁角色。
- 每张图新开 thread,避免上一张构图串戏。
- 失败最多重试 2 次。
- 密钥永不出现在仓库、日志和 doctor 输出里。
