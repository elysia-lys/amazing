PYTHON = .venv/bin/python
PIP = .venv/bin/pip
MAIN = a_maze_ing.py
CONFIG = config.txt
# Created at the end of a successful install: other rules depend on it,
# so they install first if needed, and never install twice.
VENV = .venv/.installed

# MLX archive, downloaded and put at the root before make install.
# It is unpacked into mlx_src/, then its prebuilt wheel is installed:
# the fedora one on Fedora, the ubuntu one everywhere else.
# Override: make install MLX_TGZ=<path> MLX_OS=fedora|ubuntu
MLX_TGZ ?= mlx-2.2.tgz
MLX_DIR = mlx_src
MLX_OS ?= $(shell grep -qi fedora /etc/os-release && echo fedora || echo ubuntu)

.PHONY: install run debug clean lint lint-strict build

install: $(VENV)

$(VENV): requirements.txt
	@python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' \
		|| { echo "Error: Python 3.10 or newer is needed"; exit 1; }
	@test -f $(MLX_TGZ) || { echo "Error: $(MLX_TGZ) not found: download it to the repository root"; exit 1; }
	python3 -m venv .venv
	$(PIP) install -r requirements.txt
	rm -rf $(MLX_DIR)
	mkdir $(MLX_DIR)
	tar xzf $(MLX_TGZ) -C $(MLX_DIR)
	$(PIP) install $(MLX_DIR)/$(MLX_OS)/mlx-2.2-py3-none-any.whl
	@touch $(VENV)

run: $(VENV)
	$(PYTHON) $(MAIN) $(CONFIG)

debug: $(VENV)
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	rm -rf .venv build dist $(MLX_DIR)
	rm -f mlx-2.2.tgz
	find . -type d \( -name "*.egg-info" -o -name "__pycache__" -o -name ".mypy_cache" -o -name ".pytest_cache" \) -prune -exec rm -rf {} +
	find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete

lint: $(VENV)
	.venv/bin/flake8 .
	.venv/bin/mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict: $(VENV)
	.venv/bin/flake8 .
	.venv/bin/mypy . --strict

build: $(VENV)
	rm -rf build
	$(PYTHON) -m build --wheel --outdir .
