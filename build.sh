#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"

# uv reuses its isolated environment across builds. A regular Python
# environment with requirements-build.txt installed works as well.
if command -v uv >/dev/null 2>&1; then
    exec uv run --with-requirements requirements-build.txt python build.py "$@"
fi
exec python3 build.py "$@"
