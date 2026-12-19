#!/bin/sh
# rebuild and check everything from layout/. TOOLS = folder with circuit-json-to-gerber and @tscircuit/checks installed
set -e
TOOLS=${TOOLS:-/home/claude/tools}; J=$PWD/index.circuit.json; rm -rf /tmp/gbr
python3 scripts/finish.py layout/placement.txt layout/routes-raw.txt layout/routes.txt > /tmp/finish.log
python3 scripts/power.py layout/placement.txt layout/routes.txt | tee artifacts/power-paths.txt
python3 scripts/build.py layout/placement.txt layout/routes.txt index.circuit.json
python3 scripts/polarity.py index.circuit.json | tee artifacts/polarity.txt
grep -q 'errors 0' artifacts/polarity.txt
python3 scripts/verify.py index.circuit.json | tee artifacts/verify.txt
cp scripts/fab.mjs scripts/drc.mjs "$TOOLS/"
(cd "$TOOLS" && node fab.mjs "$J" /tmp/gbr >/dev/null && node drc.mjs "$J" /tmp/native.json | grep -v '   0')
cp /tmp/native.json artifacts/native-checks.json
python3 scripts/readback.py /tmp/gbr index.circuit.json | tee artifacts/gerber-readback.txt
python3 scripts/render.py index.circuit.json artifacts/layers.png
