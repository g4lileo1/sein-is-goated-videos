#!/bin/bash
# Split a music take into drums / bass / other / vocals with Demucs (htdemucs) for score.py's layer mode.
#   bash stems.sh gen/house_1.wav stems        -> stems/house_1/{drums,bass,other,vocals}.wav   (set "stems": "stems/house_1")
# Needs a Python with demucs (one-time):  python3 -m venv .venv-demucs && .venv-demucs/bin/pip install demucs==4.0.1 torch==2.5.1 torchaudio==2.5.1 soundfile
# DEMUCS_PY points at that Python (default: .venv-demucs/bin/python next to the take, then ~/.venvs/demucs). CPU only: Apple's
# mps backend fails on htdemucs; a 30 s take takes about 10-20 s.
set -e; take=$1; out=${2:-stems}; name=$(basename "${take%.*}")
PY=${DEMUCS_PY:-}
for c in "$(dirname "$take")/.venv-demucs/bin/python" "$HOME/.venvs/demucs/bin/python"; do [ -z "$PY" ] && [ -x "$c" ] && PY=$c; done
[ -z "$PY" ] && { echo "no demucs Python found: set DEMUCS_PY (see the header)"; exit 1; }
tmp=$(mktemp -d); PYTORCH_ENABLE_MPS_FALLBACK=1 "$PY" -m demucs -n htdemucs -d cpu -o "$tmp" "$take" >/dev/null 2>&1 || { echo "demucs failed on $take"; exit 1; }
mkdir -p "$out/$name"; mv "$tmp/htdemucs/$name/"*.wav "$out/$name/"; rm -rf "$tmp"; ls "$out/$name"
