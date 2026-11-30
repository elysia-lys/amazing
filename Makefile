PYTHON = .venv/bin/python
PIP = .venv/bin/pip
MAIN = a_maze_ing.py
CONFIG = config.txt
# Created at the end of a successful install: other rules depend on it,
# so they install first if needed, and never install twice.
VENV = .venv/.installed

# MLX wheel for this system: the Fedora build on Fedora-like systems, the
# Ubuntu build everywhere else. Override: make install MLX_WHEEL=<path>
OS_ID := $(shell . /etc/os-release 2>/dev/null; echo $$ID $$ID_LIKE)
ifneq ($(filter fedora rhel centos,$(OS_ID)),)
MLX_WHEEL ?= mlx_src/fedora/mlx-2.2-py3-none-any.whl
else
MLX_WHEEL ?= mlx_src/ubuntu/mlx-2.2-py3-none-any.whl
endif

.PHONY: install run debug clean lint lint-strict build

install: $(VENV)

$(VENV): requirements.txt
	@python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' \
		|| { echo "Error: Python 3.10 or newer is needed"; exit 1; }
	python3 -m venv .venv
	$(PIP) install -r requirements.txt
	$(PIP) install $(MLX_WHEEL)
	@$(PYTHON) -c "from mlx import Mlx; Mlx()" 2>/dev/null || echo \
		"Warning: MLX cannot load its system libraries (libxcb, xcb-util-keysyms, vulkan loader, zlib, libbsd): see README"
	@touch $(VENV)

run: $(VENV)
	$(PYTHON) $(MAIN) $(CONFIG)

debug: $(VENV)
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	rm -rf .venv build dist
	rm -f *.whl *.tar.gz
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
