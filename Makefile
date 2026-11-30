PYTHON = .venv/bin/python
PIP = .venv/bin/pip
MAIN = a_maze_ing.py
CONFIG = config.txt
# Created at the end of a successful install: other rules depend on it,
# so they install first if needed, and never install twice.
VENV = .venv/.installed

# MLX source archive, downloaded and put at the root before make install.
# Override: make install MLX_TGZ=<path>
MLX_TGZ ?= mlx_CLXV-2.2.tgz
MLX_DIR = mlx_CLXV

.PHONY: install run debug clean lint lint-strict build

install: $(VENV)

$(VENV): requirements.txt
	@python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' \
		|| { echo "Error: Python 3.10 or newer is needed"; exit 1; }
	@test -f $(MLX_TGZ) || { echo "Error: $(MLX_TGZ) not found: download it to the repository root"; exit 1; }
	python3 -m venv .venv
	$(PIP) install -r requirements.txt
	rm -rf $(MLX_DIR)
	tar xzf $(MLX_TGZ)
	$(MAKE) -C $(MLX_DIR) config libmlx.so
	cp $(MLX_DIR)/libmlx.so $(MLX_DIR)/python/src/mlx/
	$(PIP) install ./$(MLX_DIR)/python
	@touch $(VENV)

run: $(VENV)
	$(PYTHON) $(MAIN) $(CONFIG)

debug: $(VENV)
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	rm -rf .venv build dist $(MLX_DIR)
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
