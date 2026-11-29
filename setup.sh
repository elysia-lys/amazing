# Install everything (make install), then enter the virtual environment.
# Use:  source setup.sh
# ("bash setup.sh" cannot work: a child process cannot change your shell.)
if ! (return 0 2>/dev/null); then
    echo "Use:  source setup.sh"
    exit 1
fi
make install && . .venv/bin/activate \
    && echo "Ready: $(python --version) from .venv. Try: make run"
