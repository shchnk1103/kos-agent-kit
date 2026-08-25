#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
bash "$script_dir/test_h01_validation.sh"
python3 -m unittest discover -s "$script_dir" -p 'test_*.py' -v
