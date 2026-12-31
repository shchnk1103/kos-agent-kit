#!/bin/bash
# KOS-KIT-MIGRATION-531 one-command offline replay (kit-only, default OFF).
# Replays golden fixture check + capture determinism + product-vs-kit shadow
# comparison under explicit private paths.  No live tree, no network, no
# simulator.  Divergence between product and kit is EXPECTED and reported as
# a nonzero shadow status; this wrapper exits 0 when the fixture check and
# capture replay succeed, and exits 1 when capture does not reproduce the
# committed fixtures or when --require-equal is given and shadow diverges.
# Usage:
#   scripts/replay_migration_531.sh --product-scripts ABS --kit-scripts ABS \
#     --fixture ABS --work-dir ABS [--require-equal]
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
product=""; kit=""; fixture=""; work=""; require_equal=0
while [ $# -gt 0 ]; do
  case "$1" in
    --product-scripts) product="$2"; shift 2;;
    --kit-scripts) kit="$2"; shift 2;;
    --fixture) fixture="$2"; shift 2;;
    --work-dir) work="$2"; shift 2;;
    --require-equal) require_equal=1; shift;;
    *) echo "unknown argument: $1" >&2; exit 2;;
  esac
done
if [ -z "$product" ] || [ -z "$kit" ] || [ -z "$fixture" ] || [ -z "$work" ]; then
  echo "usage: replay_migration_531.sh --product-scripts ABS --kit-scripts ABS --fixture ABS --work-dir ABS [--require-equal]" >&2
  exit 2
fi
case "$product$kit$fixture$work" in
  /*) ;;
  *) echo "all paths must be absolute" >&2; exit 12;;
esac
if [ -e "$work" ]; then echo "work-dir must not exist: $work" >&2; exit 12; fi
mkdir -p "$work"
export KOS_KIT_PRODUCT_CONTRACT=1
MOD="$HERE/kos_product_contract.py"
python3 -B "$MOD" check --fixture "$fixture"
python3 -B "$MOD" capture --product-scripts "$product" --out "$work/fixtures" --work-dir "$work/capture"
python3 - "$work/fixtures" "$fixture" <<'CMPPY'
import os, sys
a, b = sys.argv[1], sys.argv[2]

def inventory(root):
    out = {}
    for r, _dirs, files in os.walk(root):
        for name in files:
            p = os.path.join(r, name)
            out[os.path.relpath(p, root)] = open(p, "rb").read()
    return out

ia, ib = inventory(a), inventory(b)
bad = []
for name in sorted(set(ia) | set(ib)):
    if ia.get(name) != ib.get(name):
        bad.append(name)
if bad:
    print("CAPTURE_REPLAY_MISMATCH " + ",".join(bad))
    sys.exit(1)
print("CAPTURE_REPLAY_OK files=%d" % len(ib))
CMPPY
set +e
python3 -B "$MOD" shadow --product-scripts "$product" --kit-scripts "$kit" --work-dir "$work/shadow" > "$work/shadow.json"
shadow_rc=$?
set -e
python3 - "$work/shadow.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
print("SHADOW_STATUS=%s DIVERGENCES=%s" % (d.get("status"), ",".join(d.get("divergences", []))))
PY
if [ "$require_equal" = "1" ] && [ "$shadow_rc" != "0" ]; then
  echo "shadow diverged (expected for current pins; --require-equal requested)" >&2
  exit 1
fi
echo "REPLAY_OK"
