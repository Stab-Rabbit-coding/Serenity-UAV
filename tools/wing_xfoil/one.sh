#!/bin/bash
# one.sh NAME RE ALPHA -> prints "alpha CL CD Cm" for one converged XFOIL point, or nothing.
# Run from a directory holding NAME_s.dat.  Needs xfoil and xvfb-run.  See
# docs/WING_SECTION_XFOIL_2026-12-14.md.  License: MIT (SPDX-License-Identifier: MIT)
n=$1
re=$2
a=$3
cmds="LOAD ${n}_s.dat
PANE
OPER
VISC ${re}
VPAR
N 9

ITER 300
ALFA ${a}

QUIT
"
out=$(printf '%s' "$cmds" | timeout 120 xvfb-run -a xfoil 2>&1)
echo "$out" | grep -q "VISCAL:  Convergence failed" && exit 0
cl=$(echo "$out" | grep -E "^ +a = " | tail -1)
cm=$(echo "$out" | grep -E "Cm = " | tail -1)
[ -n "$cl" ] && echo "$a $(echo "$cl" | awk '{print $6}') $(echo "$cm" | awk '{print $6}') $(echo "$cm" | awk '{print $3}')"
