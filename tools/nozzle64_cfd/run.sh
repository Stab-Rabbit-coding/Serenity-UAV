#!/bin/bash
# nozzle64_cfd/run.sh -- mesh and solve one axisymmetric nozzle case (serial). License: MIT.
set -o pipefail
# shellcheck source=/dev/null
source /usr/share/openfoam/etc/bashrc >/dev/null 2>&1 || true
cd "${1:?usage: run.sh CASE}" || exit 2
blockMesh >log.blockMesh 2>&1 || {
    echo FAIL blockMesh
    exit 3
}
checkMesh >log.checkMesh 2>&1 || {
    echo FAIL checkMesh
    exit 3
}
simpleFoam >log.simpleFoam 2>&1 || {
    echo FAIL simpleFoam
    exit 4
}
simpleFoam -postProcess -func wallShearStress -latestTime >log.post 2>&1
echo OK
