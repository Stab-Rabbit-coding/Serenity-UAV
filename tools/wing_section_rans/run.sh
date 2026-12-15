#!/bin/bash
# wing_section_rans/run.sh -- build, check, solve and post-process one 2-D wing-section RANS case.
# Sources the OpenFOAM v1912 environment first: without it gmshToFoam stops with
# "Could not find mandatory etc entry 'controlDict'".  Serial simpleFoam (2-D, about 1e5 cells).
# Usage: run.sh SECTION RE ALPHA OUTDIR [mkcase.py options]
#   e.g. tools/wing_section_rans/run.sh s1223 2e5 4 /tmp/rans/s1223_re2e5_a4 --model LM
# Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-14.
# License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
set -o pipefail
if [ "$#" -lt 4 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
    sed -n '2,7p' "$0"
    exit 2
fi
here=$(cd "$(dirname "$0")" && pwd)
case_dir=$4
# shellcheck source=/dev/null
source /usr/share/openfoam/etc/bashrc >/dev/null 2>&1 || true
[ -n "$WM_PROJECT_DIR" ] || {
    echo "OpenFOAM environment not found (/usr/share/openfoam/etc/bashrc)"
    exit 3
}
/usr/bin/python3 "$here/mkcase.py" "$@" || exit 3
cd "$case_dir" || exit 3
checkMesh >log.checkMesh 2>&1 || {
    echo "checkMesh failed: $case_dir/log.checkMesh"
    exit 4
}
grep -E '^\s*\*\*\*|Mesh OK|Failed' log.checkMesh
simpleFoam >log.simpleFoam 2>&1 || {
    echo "simpleFoam failed: $case_dir/log.simpleFoam"
    exit 5
}
/usr/bin/python3 "$here/post.py" "$case_dir" || exit 6
