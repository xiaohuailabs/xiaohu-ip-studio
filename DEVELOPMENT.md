# 开发手册

本仓库是 GitHub 上的可开发项目，同时也是一份 Agent Skill。改代码、提交、拉取都在这个目录完成。

## 仓库

| 项 | 值 |
|---|---|
| 本地路径 | `~/Projects/huyou-ip-studio` |
| origin | `https://github.com/lilbitty007/huyou-ip-studio.git`（你的 fork，推这里） |
| upstream | `https://github.com/xiaohuailabs/xiaohu-ip-studio.git`（上游，只拉不推） |
| Skill 名 | `xiaohu-ip-studio` |

Agent 通过符号链接读这份代码，改完立刻生效，不用再 copy：

- `~/.grok/skills/xiaohu-ip-studio`
- `~/.agents/skills/xiaohu-ip-studio`
- `~/.claude/skills/xiaohu-ip-studio`

若链接断了，在仓库根目录跑 `make sync-skill`。

## 目录

```
huyou-ip-studio/
├── SKILL.md                 # Agent 入口（必须留在仓库根）
├── src/huyou_ip_studio/     # Python 实现
│   ├── config.py            # Lovart 配置(密钥不入库)
│   ├── generate.py          # 生图(走仓库内 Lovart 客户端)
│   ├── illo.py              # init / doctor
│   └── lovart/              # vendored Lovart 依赖(agent_skill.py)
├── scripts/                 # 兼容旧命令的薄入口
│   ├── generate.py
│   └── illo.py
├── tests/                   # pytest
├── characters/              # 手绘角色库
├── food-mascots/            # 谐音梗角色库
├── references/              # 方法论（单一真源）
├── docs/                    # 文档
├── pyproject.toml
└── Makefile
```

密钥仍只存在 `~/.config/xiaohu-ip-studio/config.yaml`，不入库。

## 日常 Git

```bash
cd ~/Projects/huyou-ip-studio

# 拉自己 fork 的更新
git pull --ff-only

# 看上游有没有新提交
make fetch-upstream

# 把上游 main 合进来
git fetch upstream
git merge upstream/main
# 或 rebase：git rebase upstream/main

# 改代码后
git add -A
git status
git commit -m "feat: 说明这次改了什么"
git push -u origin HEAD
```

不要直接推 `upstream`。功能改动走分支，不要在脏的 `main` 上硬推。

## 本地检查

首次：

```bash
make install-dev    # 创建 .venv 并 pip install -e ".[dev]"
```

之后：

```bash
make doctor     # 角色库 + 本机生图配置
make test       # pytest
make lint       # 语法编译
```

没有 venv 时也可以 `python3 scripts/illo.py doctor`（shim 会把 `src/` 加进 `sys.path`）。

旧命令仍然可用：

```bash
python3 scripts/illo.py doctor
python3 scripts/generate.py --prompt-file p.md --reference characters/titi/refs/titi-锚点.png --out out.png
```
