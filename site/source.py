"""Read everything the Spudger site states from the repository: README.md, RUNBOOK.md, the docs
(INSTALL, FINDINGS, ROADMAP, ADR-0001), the three tools in tools/, the device template, and the
VolumioTV app. Standard library only.

Spudger's own docs are written in the plural ("we"), but ry-ops copy is first person singular, so
the site authors its prose in the first person from the facts these readers return, and quotes the
docs word for word only where a passage carries no we/our/us (the FAQ, the ethics pull-quote) or is
code. Every reader fails loudly with the name of what it couldn't find, so a change in the
repository breaks the build instead of shipping a stale fact.
"""

from __future__ import annotations

import re
import subprocess
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def need(cond: object, what: str) -> None:
    if not cond:
        raise SystemExit(f"site/source.py: {what}")


# --- Files ---------------------------------------------------------------------------------------


@cache
def readme() -> str:
    return (ROOT / "README.md").read_text()


@cache
def runbook() -> str:
    return (ROOT / "RUNBOOK.md").read_text()


@cache
def doc(name: str) -> str:
    return (ROOT / "docs" / name).read_text()


@cache
def adr() -> str:
    return (ROOT / "docs" / "adr" / "0001-sanctioned-techniques-not-piracy.md").read_text()


def sections(md: str) -> tuple[str, dict[str, str]]:
    """The text before the first '## ' heading, and each '## ' section's body by heading."""
    parts = re.split(r"^## (.+)$", md, flags=re.M)
    out: dict[str, str] = {}
    for title, body in zip(parts[1::2], parts[2::2]):
        out[title.strip()] = body.strip().removesuffix("---").strip()
    return parts[0], out


def section(name: str) -> str:
    _, s = sections(readme())
    need(name in s, f"README.md has no '## {name}' section")
    return s[name]


# --- Facts from the README and docs --------------------------------------------------------------


@cache
def tagline() -> str:
    """The blockquote tagline under the hero image in README.md."""
    m = re.search(r"^> A spudger is[^\n]*\n(?:> [^\n]*\n)*", readme(), re.M)
    need(m, "README lost its spudger blockquote tagline")
    return re.sub(r"^> ?", "", m.group(0), flags=re.M).strip()


@cache
def model() -> str:
    m = re.search(r"\b(QN\d{2}Q\d{2}\w+)\b", readme())
    need(m, "README lost the TV model number")
    return m.group(1)


@cache
def tizen() -> str:
    m = re.search(r"Tizen (\d+)", readme())
    need(m, "README lost the Tizen version")
    return m.group(1)


@cache
def tools() -> list[dict]:
    """The three tools: name, one-line what-it-does from README's Tools list, and the real file."""
    out = []
    for m in re.finditer(r"^- \*\*`([^`]+)`\*\* — (.+?)(?=^- \*\*`|\Z)", section("Tools"), re.S | re.M):
        name, desc = m.group(1), re.sub(r"\s+", " ", m.group(2)).strip().rstrip(".")
        path = ROOT / "tools" / name
        need(path.exists(), f"README Tools lists tools/{name}, which isn't in the repo")
        out.append({"name": name, "desc": desc, "lang": "python" if name.endswith(".py") else "bash"})
    need(len(out) == 3, f"expected 3 tools in README, found {len(out)}")
    files = sorted(p.name for p in (ROOT / "tools").iterdir() if p.is_file())
    need([t["name"] for t in sorted(out, key=lambda t: t["name"])] == files, f"README Tools and tools/ differ: {files}")
    return out


@cache
def findings() -> list[str]:
    """The headings of each earned finding in docs/FINDINGS.md."""
    heads = re.findall(r"^## (.+)$", doc("FINDINGS.md"), re.M)
    need(len(heads) >= 6, "docs/FINDINGS.md lost its '## ' sections")
    return [h.strip() for h in heads]


@cache
def ceiling() -> dict[str, list[str]]:
    """The access ceiling from FINDINGS.md: what the retail TV lets you do, and what it doesn't."""
    _, secs = sections(doc("FINDINGS.md"))
    body = next(v for k, v in secs.items() if k.startswith("Access ceiling"))
    cannot = re.findall(r"\*\*no ([^*]+?)\*\*", body)
    can_m = re.search(r"\*\*CAN:\*\* (.+)", body)
    need(cannot and can_m, "FINDINGS access-ceiling list changed shape")
    can = [c.strip().rstrip(".") for c in re.split(r",(?![^(]*\))", can_m.group(1))]
    return {"can": can, "cannot": [c.strip() for c in cannot]}


@cache
def quickstart() -> list[tuple[str, str]]:
    """The README's numbered Quick start as (first clause, the rest)."""
    out = []
    for m in re.finditer(r"^\d+\. (.+?)(?=^\d+\. |\Z)", section("Quick start"), re.S | re.M):
        step = re.sub(r"\s+", " ", m.group(1)).strip()
        head, rest = (step.split(" — ", 1) + [""])[:2] if " — " in step else (step.split(". ", 1) + [""])[:2]
        out.append((head.strip().rstrip("."), rest.strip()))
    need(len(out) >= 4, "README Quick start lost its numbered steps")
    return out


@cache
def final_mile() -> list[tuple[str, str]]:
    """The RUNBOOK's 'Final mile' as (step title, body markdown)."""
    _, secs = sections(runbook())
    body = secs["Final mile"]
    out = []
    for m in re.finditer(r"^### \d+\. (.+?)\n(.*?)(?=^### |\Z)", body, re.S | re.M):
        out.append((m.group(1).strip(), m.group(2).strip()))
    need(len(out) >= 3, "RUNBOOK Final mile lost its numbered steps")
    return out


@cache
def roadmap() -> dict[str, list[str]]:
    """ROADMAP 'Done' items (one line each, markdown stripped to the lead) and the non-goals line."""
    _, secs = sections(doc("ROADMAP.md"))
    done = []
    for m in re.finditer(r"^- ✅ (.+?)(?=^- |^\n|\Z)", secs["Done"], re.S | re.M):
        line = re.sub(r"\s+", " ", m.group(1)).strip()
        done.append(line)
    need(len(done) >= 3, "ROADMAP Done list changed shape")
    nongoals = next((v for k, v in secs.items() if "non-goal" in k.lower()), "")
    return {"done": done, "nongoals": nongoals.strip()}


@cache
def adr_lists() -> dict[str, list[str]]:
    """The ADR's 'We DO' and 'We DON'T' lists, lead clause of each item."""
    out: dict[str, list[str]] = {}
    for key, head in (("do", "### We DO"), ("dont", "### We DON'T")):
        m = re.search(re.escape(head) + r"\n(.*?)(?=^### |^## |\Z)", adr(), re.S | re.M)
        need(m, f"ADR lost its {head} list")
        items = []
        for line in re.findall(r"^\d+\. (.+)$", m.group(1), re.M):
            b = re.search(r"\*\*(.+?)\*\*", line)
            lead = b.group(1) if b else re.split(r"(?<=[.:])\s", line, 1)[0]
            lead = lead.replace("**", "").strip().rstrip(".")
            items.append(re.sub(r"\s+", " ", lead))
        out[key] = items
    need(len(out["do"]) >= 4 and len(out["dont"]) >= 4, "ADR DO/DON'T lists changed shape")
    return out


@cache
def ethos() -> str:
    """The ADR's one-line decision — written without we/our, so it can be quoted verbatim."""
    m = re.search(r"\*\*(Spudger operates only within[^*]+?)\*\*", adr(), re.S)
    need(m, "ADR lost its one-line decision")
    return re.sub(r"\s+", " ", m.group(1)).strip()


# --- The device template -------------------------------------------------------------------------


@cache
def device_vars() -> list[tuple[str, str]]:
    """The device.example.env keys and their inline comments, as (KEY, note)."""
    out = []
    for line in (ROOT / "device.example.env").read_text().splitlines():
        m = re.match(r"^([A-Z_]+)=\S+\s+#\s*(.+)$", line)
        if m:
            out.append((m.group(1), m.group(2).strip()))
    need(len(out) >= 5, "device.example.env changed shape")
    return out


# --- Counts the hero and the social card show ----------------------------------------------------


def facts() -> list[tuple[int, str]]:
    return [
        (len(tools()), "scripts that do the work"),
        (len(findings()), "hard-won findings logged"),
        (len(roadmap()["done"]), "milestones already shipped"),
        (len(ceiling()["can"]), "things you can do, no root"),
    ]


# --- git -----------------------------------------------------------------------------------------


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


@cache
def last_commit_date() -> str:
    d = git("log", "-1", "--format=%cs")
    need(re.fullmatch(r"\d{4}-\d{2}-\d{2}", d), "can't read the last commit's date (run the build in the git checkout)")
    return d


# --- The FAQ corpus (the test checks every FAQ answer is in it word for word) --------------------


@cache
def corpus() -> str:
    return "\n\n".join([readme(), runbook(), doc("INSTALL.md"), doc("FINDINGS.md"), doc("ROADMAP.md"), adr()])
