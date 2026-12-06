#!/usr/bin/env bash
# Install Blender as a Python module (bpy) into a venv: install_bpy.sh [/tmp/bpyenv]. CPU only; about 1.2 GB on disk with dependencies.
set -euo pipefail
ENV_DIR="${1:-/tmp/bpyenv}"
python3 -m venv "$ENV_DIR"
"$ENV_DIR/bin/pip" install -q --no-cache-dir "bpy==5.2.5" numpy pillow
"$ENV_DIR/bin/python" -c "import bpy; print('bpy', bpy.app.version_string)"
echo "export CINEMATIC3D_PYTHON=$ENV_DIR/bin/python"
