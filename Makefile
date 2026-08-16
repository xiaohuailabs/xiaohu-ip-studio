PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)

.PHONY: doctor test lint pull fetch-upstream sync-skill install-dev

doctor:
	$(PYTHON) scripts/illo.py doctor

test:
	$(PYTHON) -m pytest -q

lint:
	$(PYTHON) -m compileall src scripts

install-dev:
	python3 -m venv .venv
	.venv/bin/pip install -e ".[dev]"

pull:
	git pull --ff-only origin $$(git branch --show-current)

fetch-upstream:
	git fetch upstream
	@echo "--- commits on upstream/main not in HEAD ---"
	@git log --oneline HEAD..upstream/main | head -20 || true

sync-skill:
	ln -sfn $$(pwd) $(HOME)/.grok/skills/xiaohu-ip-studio
	ln -sfn $$(pwd) $(HOME)/.agents/skills/xiaohu-ip-studio
	ln -sfn $$(pwd) $(HOME)/.claude/skills/xiaohu-ip-studio
	ln -sfn $$(pwd) $(HOME)/AgentSkills/media/xiaohu-ip-studio
	@echo "skill symlinks -> $$(pwd)"
