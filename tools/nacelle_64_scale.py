"""Read the 64 mm nacelle's single-source shell scale (nacelle_64_scale.scad).

Every tool that places geometry on the 64 mm pod imports its scale and the
stations derived from it from here, so the 2026-10-05 uniform enlargement (and
any later resize) is one edit in the SCAD file.

Also gives PIVOT_Z_64 (pivot_z()), which is re-iterated to the rotating
assembly's CG whenever the scale changes (tools/nacelle_mass_cg_64.py).

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of
Stab-Rabbit-coding.  License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import ast
import operator
import os
import re
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCALE_SCAD = REPO / "airframe/openscad/nacelles/nacelle_64_scale.scad"
POD_SCAD = REPO / "airframe/openscad/nacelles/nacelle_pod_64mm_tandem.scad"

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv}


def _eval(node, env):
    """Evaluate a SCAD expression: numbers, strings, names, + - * /, unary -, ==, and the ternary
    (translated to a Python conditional by _py())."""
    if isinstance(node, ast.Expression):
        return _eval(node.body, env)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq):
        return _eval(node.left, env) == _eval(node.comparators[0], env)
    if isinstance(node, ast.IfExp):
        return _eval(node.body, env) if _eval(node.test, env) else _eval(node.orelse, env)
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left, env), _eval(node.right, env))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_eval(node.operand, env)
    raise ValueError(f"unsupported expression in scale file: {ast.dump(node)}")


def _top_level(expr: str, ch: str) -> int:
    """Index of the first `ch` outside strings and brackets, or -1 (code review P2-3)."""
    depth, quote = 0, None
    for i, c in enumerate(expr):
        if quote:
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ch and depth == 0:
            return i
    return -1


def _closing(expr: str, i: int) -> int:
    """Index of the bracket that closes the one at `i` (strings skipped), or -1."""
    depth, quote = 0, None
    for j in range(i, len(expr)):
        c = expr[j]
        if quote:
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return j
    return -1


def _py(expr: str) -> str:
    """SCAD `c ? a : b` -> Python `(a) if (c) else (b)`; anything else unchanged.

    The split ignores `?` and `:` inside strings and brackets, and the false branch is translated
    again, so nested (right-associative) ternaries work (code review P2-3, 2026-12-06).
    """
    e = expr.strip()
    if e.startswith("(") and _closing(e, 0) == len(e) - 1:
        return f"({_py(e[1:-1])})"           # a parenthesised ternary as a branch
    q = _top_level(e, "?")
    if q < 0:                              # no ternary here: translate inside each (...) group
        out, i = [], 0
        while i < len(e):
            if e[i] == "(" and (j := _closing(e, i)) > 0:
                out.append(f"({_py(e[i + 1:j])})")
                i = j + 1
            elif e[i] in "\"'":
                j = e.find(e[i], i + 1)
                j = len(e) - 1 if j < 0 else j
                out.append(e[i:j + 1])
                i = j + 1
            else:
                out.append(e[i])
                i += 1
        return "".join(out)
    rest = e[q + 1:]
    depth, quote, k, nest = 0, None, -1, 0
    for i, c in enumerate(rest):          # the ':' that closes THIS '?', skipping nested ones
        if quote:
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif depth == 0 and c == "?":
            nest += 1
        elif depth == 0 and c == ":":
            if nest == 0:
                k = i
                break
            nest -= 1
    if k < 0:
        raise ValueError(f"unbalanced ternary: {expr!r}")
    c_, a_, b_ = e[:q].strip(), rest[:k].strip(), rest[k + 1:].strip()
    return f"({_py(a_)}) if ({c_}) else ({_py(b_)})"


@lru_cache(maxsize=None)
def values() -> dict:
    """All `NAME = <expr>;` assignments in nacelle_64_scale.scad.

    The environment variable P64_NOZ_LAYOUT ("F0" or "F1") overrides the file's nozzle layout,
    as `-D 'P64_NOZ_LAYOUT="F1"'` does for OpenSCAD (S5 F1 build, 2026-11-29).
    """
    env: dict = {}
    over = os.environ.get("P64_NOZ_LAYOUT")
    for m in re.finditer(r"^(\w+)\s*=\s*([^;]+);", SCALE_SCAD.read_text(), re.M):
        name = m.group(1)
        env[name] = over if (name == "P64_NOZ_LAYOUT" and over) else _eval(
            ast.parse(_py(m.group(2)), mode="eval"), env)
    if env.get("P64_NOZ_LAYOUT") not in (None, "F0", "F1"):
        raise ValueError(f"P64_NOZ_LAYOUT must be F0 or F1, got {env['P64_NOZ_LAYOUT']!r}")
    return env


def get(name: str) -> float:
    """One numeric scale-file value, e.g. get("P64_K").  Raises TypeError for a string value
    (use layout() for P64_NOZ_LAYOUT)."""
    v = values()[name]
    if isinstance(v, str):
        raise TypeError(f"{name} is a string ({v!r}); use layout()")
    return float(v)


def layout() -> str:
    """The nozzle layout, "F0" or "F1" (P64_NOZ_LAYOUT, environment override applied)."""
    return str(values()["P64_NOZ_LAYOUT"])


def pivot_z() -> float:
    """PIVOT_Z_64, the tilt pivot station (re-iterated to the rotating CG).

    Single source since 2026-11-21 (S3 NAC-64-GEOM-05): nacelle_64_scale.scad
    PIVOT_Z_64; the pod wrapper sets PIVOT_Z = PIVOT_Z_64.  Raises if the pod
    stops reading it, so a re-typed literal there cannot drift silently.
    """
    if not re.search(r"^PIVOT_Z\s*=\s*PIVOT_Z_64\s*;", POD_SCAD.read_text(), re.M):
        raise ValueError("pod wrapper PIVOT_Z no longer reads PIVOT_Z_64")
    return get("PIVOT_Z_64")
