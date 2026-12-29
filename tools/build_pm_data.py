#!/usr/bin/env python3
"""build_pm_data.py -- derive the Rev U command-center data from a Serenity-UAV checkout.

Nothing here is a hand-kept state file (project-overseer governed mode: "count checkboxes").
Every row is read from the repo at the time of the run:

  * burndown.json  -- tools/wbs_burndown.py snapshot vs the 2026-11-07 baseline
  * sprints.json   -- sprint list parsed from the Rev U plan (§6) and the stern-stack plan,
                      with status words from the plan text and the checkbox state of every
                      WBS item ID the sprint names
  * decisions.json -- owner-decision gates parsed from plan §5
  * blocks.json    -- physical build blocks P1-P6 from plan §7
  * prs.json       -- open pull requests (GitHub API via gh; skipped if unavailable)
  * meta.json      -- snapshot time, commit, plan path

Usage:  python3 build_pm_data.py <serenity-checkout> <out-dir>
"""

from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

PLAN = "docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md"
STERN = "docs/plans/2026-11-14-001-feat-nonfo-pilot-pb2-stern-stack-plan.md"
BASELINE = "docs/plans/2026-11-07-001-burndown-baseline.json"

THEME_NAMES = {
    "S": "Setup",
    "N": "N - Nacelle mechanical",
    "H": "H - Hull and cargo",
    "G": "G - Landing gear",
    "A": "A - Avionics fab-ready",
    "PB2": "A - Stern stack (NoNFO-Pilot-PB2)",
    "C": "C - Tail EDF cooling / RCS",
    "F": "F - Firmware",
    "D": "D - Docs, BOM, compliance",
    "B": "B - Build guide",
    "L1": "L1 audit",
}


def theme_of(n: int) -> str:
    if n == 0:
        return "S"
    if 1 <= n <= 6:
        return "N"
    if 7 <= n <= 11:
        return "H"
    if n == 12:
        return "G"
    if 13 <= n <= 21:
        return "A"
    if 22 <= n <= 25:
        return "F"
    if 26 <= n <= 28:
        return "D"
    if 29 <= n <= 32:
        return "B"
    if n == 33:
        return "L1"
    if 34 <= n <= 41:
        return "PB2"
    return "C"


FILE_THEME = {
    "docs/WBS.md": "D",
    "airframe/WBS.md": "H",
    "airframe/fuselage-joints/WBS.md": "H",
    "airframe/fuselage-covers/WBS.md": "H",
    "airframe/fuselage-mid/WBS.md": "H / C",
    "airframe/wings-nacelles/WBS.md": "N",
    "airframe/landing-gear/WBS.md": "G",
    "avionics/WBS.md": "A",
    "avionics/rev-s1/WBS.md": "A",
    "avionics/emi-hardening/WBS.md": "A",
    "avionics/kicad/Observer/observer/WBS.md": "A / F",
    "avionics/firmware/WBS.md": "F",
    "graphical-build-guide/WBS.md": "B / P2",
    "graphical-build-guide/flight-phases/WBS.md": "P4-P6",
    "gcs/WBS.md": "F",
    "deferred/WBS.md": "out of scope",
}

ID_RE = re.compile(r"\b([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\b")
NOT_IDS = re.compile(
    r"^(OD-\d+|REF-|CC-BY|NASA-STD|ISO-|U-GPIO|C-GPIO|ESC-PWM|CAN-FD|RS-485|PB2-I|"
    r"STD|ADV|SAE|AWG|PA12-CF|CF-PETG|SPDX|LICENSES)"
)
LEAD_RE = re.compile(r"^(?:★\s*)?\**\s*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)")
BOX_RE = re.compile(r"^\s*[-*] \[([ xX~!])\]\s*(.*)$")


def run(cmd: list[str], cwd: Path) -> str:
    return subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, check=False
    ).stdout


def wbs_index(repo: Path) -> dict[str, str]:
    """ID -> 'closed'/'open', from the head (first 120 chars) of every checkbox line."""
    state: dict[str, tuple[str, bool]] = {}
    for f in repo.rglob("WBS.md"):
        if ".git" in f.parts or "node_modules" in f.parts:
            continue
        is_root = f.parent == repo
        for line in f.read_text(errors="replace").splitlines():
            m = BOX_RE.match(line)
            if not m:
                continue
            closed = m.group(1) in "xX"
            lead = LEAD_RE.match(m.group(2))
            for ident in [lead.group(1)] if lead else []:
                prev = state.get(ident)
                # subsystem file wins over the root mirror; a closed box wins inside a file tier
                if (
                    prev is None
                    or (prev[1] and not is_root)
                    or (prev[1] == is_root and closed)
                ):
                    state[ident] = ("closed" if closed else "open", is_root)
    return {k: v[0] for k, v in state.items()}


def parse_decisions(plan: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: dict[str, int] = {}
    sec = plan.split("## 5.", 1)[1].split("## 6.", 1)[0]
    for line in sec.splitlines():
        if not line.startswith("| OD-"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        od, text, item, need = cells[0], cells[1], cells[2], cells[3]
        low = text.lower()
        if re.search(r"\*\*(?:decided|released|closed)", low):
            state = "Decided"
        elif "**overtaken" in low:
            state = "Overtaken"
        else:
            state = "Open"
        dm = re.search(
            r"(?:DECIDED|RELEASED|CLOSED|decided|closed|overtaken|narrowed)\s*(20\d\d-\d\d-\d\d)",
            text,
        )
        short = re.split(r" — \*\*| \*\*|—", text)[0].strip().rstrip(" —")
        seen[od] = seen.get(od, 0) + 1
        rows.append(
            {
                "key": od if seen[od] == 1 else f"{od} (#{seen[od]})",
                "od": od,
                "decision": re.sub(r"[*`]", "", short)[:160],
                "state": state,
                "narrowed": "narrowed" in low,
                "date": dm.group(1) if dm else "",
                "item": re.sub(r"[*`]", "", item),
                "needed_before": need,
                "id_collision": False,
            }
        )
    for r in rows:
        r["id_collision"] = seen[r["od"]] > 1
    return rows


def sprint_sections(plan: str) -> list[tuple[int, str, str]]:
    """(number, title, body) for S0-S54 except the S34-S41 range line."""
    sec = plan.split("## 6.", 1)[1].split("## 7.", 1)[0]
    hdr = re.compile(
        r"^(?:### |- \*\*|\*\*)S(\d+)(–S\d+)? — ([^*\n]+?)(?:\*\*|$| — DONE)",
        re.MULTILINE,
    )
    hits = list(hdr.finditer(sec))
    out = []
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(sec)
        start = m.start()
        body = sec[start:end]
        # stop at a theme heading so a sprint body does not swallow the next theme's intro
        body = re.split(r"\n### Theme ", body)[0]
        if m.group(
            2
        ):  # the S34-S41 range line; the stern-stack plan supplies those sprints
            continue
        out.append((int(m.group(1)), m.group(3).strip().rstrip("."), body))
    return out


def stern_sections(text: str) -> list[tuple[int, str, str]]:
    hdr = re.compile(r"^### U\d+\. S(\d+) — (.+)$", re.MULTILINE)
    hits = list(hdr.finditer(text))
    out = []
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(text)
        start = m.start()
        body = re.split(r"\n## ", text[start:end])[0]
        out.append((int(m.group(1)), m.group(2).strip(), body))
    return out


STATUS_LINE = re.compile(
    r"\*\*(?:Current status \((?P<d1>20\d\d-\d\d-\d\d)[^)]*\)"
    r"|Status (?P<d2>20\d\d-\d\d-\d\d)[^*:]*):\s*(?P<txt>[^*]+?)\*\*"
)


def plan_status(body: str) -> tuple[str, str, str] | None:
    """Latest dated status line in a sprint body: (status, date, text), or None."""
    best = None
    for m in STATUS_LINE.finditer(body):
        date = m.group("d1") or m.group("d2")
        txt = m.group("txt").strip()
        if re.match(r"\s*(?:S\d+\s+)?(?:CLOSED|COMPLETE|done)\b", txt, re.IGNORECASE):
            verdict = "Done"
        elif re.match(r"\s*OPEN\b", txt) or re.search(r"\bOPEN on\b", txt):
            verdict = "In progress"
        else:
            continue
        if best is None or date > best[1]:
            best = (verdict, date, txt[:160])
    return best


def build_sprints(
    repo: Path, plan: str, decisions: list[dict], idx: dict[str, str]
) -> list[dict]:
    od_state: dict[str, str] = {}
    for d in decisions:  # a colliding ID is open if any of its rows is open
        if od_state.get(d["od"]) != "Open":
            od_state[d["od"]] = d["state"]
    gitlog = run(["git", "log", "--format=%s", "--since=2026-11-07"], repo)
    secs = sprint_sections(plan)
    stern = stern_sections((repo / STERN).read_text())
    rows: list[dict[str, Any]] = []
    for n, title, body in secs + stern:
        is_stern = 34 <= n <= 41
        flat = " ".join(body.split())
        est = re.search(r"Est\.\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)", flat)
        tlist = re.findall(r"−(\d+)(?:\.| \()", flat)
        tier = re.search(r"\[(STD|ADV)[^\]]*\]", body[:200])
        needs_od = sorted(
            set(re.findall(r"OD-\d+", " ".join(re.findall(r"[Nn]eeds?[^.;]*", flat)))),
            key=lambda s: int(s[3:]),
        )
        needs_s = sorted(
            ({n - 1} if 35 <= n <= 41 or 51 <= n <= 54 else set())
            | {
                int(x)
                for x in re.findall(
                    r"S(\d+)", " ".join(re.findall(r"Needs [^.]*", flat))
                )
                if int(x) != n
            }
        )
        ids = [
            i
            for i in dict.fromkeys(ID_RE.findall(flat))
            if not NOT_IDS.match(i) and i in idx
        ]
        closed = sum(idx[i] == "closed" for i in ids)
        open_od = [o for o in needs_od if od_state.get(o) == "Open"]
        head = flat[:400]
        ps = plan_status(body)
        if (re.search(r"\bDONE\b|S\d+ COMPLETE|closed with −", flat) and n != 2) or (
            is_stern and re.search(r"Status 20\d\d-\d\d-\d\d: done", flat)
        ):
            status = "Done"
        elif re.search(r"Status 20\d\d|Open, 20\d\d|Open item 20\d\d", flat) or (
            0 < closed < len(ids)
        ):
            status = "In progress"
        elif ids and closed == len(ids):
            status = "Named items closed"
        elif open_od:
            status = "Blocked (owner decision)"
        elif any(i in gitlog for i in ids) or re.search(rf"\bS{n}\b", gitlog):
            status = "In progress"
        else:
            status = "No work recorded"
        if n == 8 and status == "Not started":
            status = "Retired in part"
        evidence = (
            f"plan {ps[1]}: {ps[2]}"
            if ps
            else f"WBS {closed}/{len(ids)} named items closed (heuristic)"
        )
        if ps:
            status = ps[0]
        else:
            # a commit subject naming this sprint means work landed, even under an open owner gate
            subj = [ln for ln in gitlog.splitlines() if re.search(rf"\bS{n}\b", ln)]
            if subj and status in ("Blocked (owner decision)", "No work recorded"):
                status = "In progress"
                named = [ln for ln in subj if re.search(rf"\bS{n}:", ln)] or subj
                evidence = f"commit: {named[0][:140]}"
        last = re.findall(r"Status (20\d\d-\d\d-\d\d)", flat) + re.findall(
            r"Open, (20\d\d-\d\d-\d\d)", flat
        )
        rows.append(
            {
                "sprint": f"S{n}",
                "n": n,
                "theme": THEME_NAMES[theme_of(n)],
                "title": re.sub(
                    r"\s*\[(?:STD|ADV)[^\]]*\]", "", re.sub(r"[`*]", "", title)
                ).rstrip("."),
                "status": status,
                "tier": tier.group(1) if tier else "",
                "est_o": int(est.group(1)) if est else None,
                "est_m": int(est.group(2)) if est else None,
                "est_p": int(est.group(3)) if est else None,
                "target_closures": int(tlist[-1]) if tlist and not is_stern else None,
                "needs_od": ", ".join(needs_od),
                "open_gates": ", ".join(open_od),
                "needs_sprints": ", ".join(f"S{x}" for x in needs_s),
                "items_named": len(ids),
                "items_closed": closed,
                "items_open": ", ".join(i for i in ids if idx[i] == "open"),
                "last_status": max(last) if last else "",
                "head": head[:240],
                "evidence": evidence,
            }
        )
    rows.sort(key=lambda r: r["n"])
    done = {r["sprint"] for r in rows if r["status"] in ("Done", "Named items closed")}
    # plan §6 Theme C "Order.": S50-S54 follow in order (S51-S54 each need the one before)
    # plan §3 roadmap: F "depends on A"; B "depends on N, H, G"
    theme_deps = {"F": ["A"], "B": ["N", "H", "G"]}
    for r in rows:
        deps = [x.strip() for x in r["needs_sprints"].split(",") if x.strip()]
        deps += [
            o["sprint"]
            for o in rows
            for t in theme_deps.get(theme_of(r["n"]), [])
            if theme_of(o["n"]) == t
        ]
        waiting = [d for d in dict.fromkeys(deps) if d not in done]
        r["waiting_on"] = (
            ", ".join(waiting) if len(waiting) <= 6 else f"{len(waiting)} sprints"
        )
        r["ready"] = (
            "yes"
            if (
                r["status"] in ("No work recorded", "In progress")
                and not r["open_gates"]
                and not waiting
            )
            else "no"
        )
    return rows


def parse_blocks(plan: str) -> list[dict]:
    sec = plan.split("## 7.", 1)[1].split("## 8.", 1)[0]
    out = []
    for line in sec.splitlines():
        if re.match(r"\| P\d", line):
            c = [x.strip() for x in line.strip("|").split("|")]
            out.append(
                {
                    "block": c[0],
                    "content": re.sub(r"[`*]", "", c[1]),
                    "entry_gate": re.sub(r"[`*]", "", c[2]),
                    "records": re.sub(r"[`*]", "", c[3]),
                }
            )
    return out


def burndown(repo: Path) -> list[dict]:
    tmp = Path("/tmp/pm_burndown_now.json")
    subprocess.run(
        [sys.executable, "tools/wbs_burndown.py", "--json", str(tmp)],
        cwd=repo,
        capture_output=True,
        check=True,
    )
    now = json.loads(tmp.read_text())
    base = json.loads((repo / BASELINE).read_text())
    rows = []
    for f, v in now["files"].items():
        b = base["files"].get(f, {"open": 0, "closed": 0})
        rows.append(
            {
                "file": f,
                "theme": FILE_THEME.get(f, ""),
                "base_open": b["open"],
                "base_closed": b["closed"],
                "open": v["open"],
                "closed": v["closed"],
                "closed_gain": v["closed"] - b["closed"],
                "open_change": v["open"] - b["open"],
            }
        )
    return rows


def prs(repo: Path) -> list[dict]:
    raw = run(
        [
            "gh",
            "api",
            "repos/Stab-Rabbit-coding/Serenity-UAV/pulls?state=open&per_page=50",
        ],
        repo,
    )
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return []
    return [
        {
            "pr": f"#{p['number']}",
            "title": p["title"],
            "branch": p["head"]["ref"],
            "draft": "yes" if p["draft"] else "no",
            "updated": p["updated_at"][:10],
            "url": p["html_url"],
        }
        for p in data
    ]


def main() -> None:
    repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    plan = (repo / PLAN).read_text()
    idx = wbs_index(repo)
    decisions = parse_decisions(plan)
    sprints = build_sprints(repo, plan, decisions, idx)
    for d in decisions:
        d["gates_sprints"] = ", ".join(
            r["sprint"]
            for r in sprints
            if d["od"] in r["needs_od"].split(", ") and r["status"] != "Done"
        )
    files = {
        "burndown.json": burndown(repo),
        "sprints.json": sprints,
        "decisions.json": decisions,
        "blocks.json": parse_blocks(plan),
        "prs.json": prs(repo),
    }
    commit = run(["git", "log", "-1", "--format=%h %cI %s"], repo).strip()
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], repo).strip()
    files["meta.json"] = [
        {
            "snapshot_utc": dt.datetime.now(dt.timezone.utc).isoformat(
                timespec="seconds"
            ),
            "commit": commit,
            "branch": branch,
            "plan": PLAN,
        }
    ]
    script_text = Path(__file__).read_text()
    for name, rows in files.items():
        payload = {
            "rows": rows,
            "meta": [
                {
                    "label": "build_pm_data.py",
                    "value": script_text,
                    "type": "code",
                    "lang": "python",
                },
                {"label": "Input", "value": f"Serenity-UAV {branch} @ {commit}"},
            ],
        }
        (out / name).write_text(json.dumps(payload, indent=1))
    print(json.dumps({k: len(v) for k, v in files.items()}))


if __name__ == "__main__":
    main()
