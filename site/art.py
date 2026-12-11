"""Inline SVG art for the Spudger site.

The scenes are drawn for the site in the page's CSS variables, so they follow light and dark mode:
the hero (a spudger prying a sealed Samsung TV open to reveal the owner's own app), the sdb link
(the broken IDE server beside the plain one that works), the sideload pipeline, the retail access
ceiling, and the roadmap trail. They tell the true story from the README and docs: the model, the
port, the banner, the cert, what the TV lets you do and what it doesn't.

Motion rule, borrowed from the ry-ops family: every scene moves once, when it scrolls into view,
and then holds still. Each picture's default attributes are its final frame, so a reader with
reduced motion, with "Pause motion" on, without JavaScript, or in a still render sees the whole
outcome. SMIL animations get begin="indefinite" and site.js starts them; the CSS motion the family
shares only runs on a scene site.js has marked .play.
"""

from __future__ import annotations

import re
from html import escape
from pathlib import Path

HERE = Path(__file__).parent

# --- ry-ops mark and small icons (shared with every ry-ops site) -----------------------------

RYOPS_PATH = re.search(r' d="([^"]+)"', (HERE / "ry-ops.svg").read_text()).group(1)
RYOPS_BOX = "0 0 163.493 180.469"


def ryops(cls: str = "mark", title: str = "") -> str:
    label = f'role="img" aria-label="{escape(title)}"' if title else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="{RYOPS_BOX}" {label} focusable="false"><path fill="currentColor" d="{RYOPS_PATH}"/></svg>'


SUN = (
    '<svg class="sun ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/>'
    '<path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>'
)
MOON = '<svg class="moon ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>'
STAR = (
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg>'
)
DOWN = (
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<path d="M12 4v11M7 10.5l5 5 5-5M5 20h14"/></svg>'
)


def svg(w: float, h: float, cls: str, tid: str, title: str, desc: str, body: str) -> str:
    return (
        f'<svg class="art {cls}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{tid}-t {tid}-d" '
        f'xmlns="http://www.w3.org/2000/svg"><title id="{tid}-t">{escape(title)}</title>'
        f'<desc id="{tid}-d">{escape(desc)}</desc>{body}</svg>'
    )


ROTATE = 'type="rotate"'


def anim(attr: str, values: str, dur: str, tid: str, *, begin: str = "indefinite", tag: str = "animate", extra: str = "") -> str:
    """One-shot SMIL: begin held for site.js, final value frozen, so the base attribute (the final
    frame) is what shows until it plays."""
    return f'<{tag} begin="{begin}" attributeName="{attr}" values="{values}" dur="{dur}" fill="freeze" calcMode="spline" keySplines="0.3 0 0.2 1" {extra}/>'


# --- Shared defs (grain, soft shadow) --------------------------------------------------------

DEFS = (
    '<svg class="defs" width="0" height="0" aria-hidden="true" focusable="false"><defs>'
    '<filter id="grain" x="0" y="0" width="100%" height="100%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7" result="n"/>'
    '<feColorMatrix in="n" type="saturate" values="0" result="g"/>'
    '<feComponentTransfer in="g" result="a"><feFuncA type="table" tableValues="0 0.2"/></feComponentTransfer>'
    '<feComposite in="a" in2="SourceGraphic" operator="in" result="speck"/>'
    '<feBlend in="SourceGraphic" in2="speck" mode="multiply"/></filter>'
    "</defs></svg>"
)


# --- Small building blocks -------------------------------------------------------------------

def _tv(x: float, y: float, w: float, h: float, *, screen: str, pid: str, glow: bool = False) -> str:
    """A flat-panel TV: bezel, stand, and a screen holding `screen` markup."""
    r = 6
    foot = f'<path class="tvfoot" d="M{x + w * 0.32:.0f} {y + h + 6} h{w * 0.36:.0f} l6 10 h-{w * 0.36 + 12:.0f} z"/>'
    gl = f'<rect class="glow" x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="3" opacity="{1 if glow else 0}"/>' if glow else ""
    return (
        f'<g class="tv">{foot}'
        f'<rect class="bezel" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
        f'<rect class="panel" x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="3"/>'
        f"{gl}"
        f'<g clip-path="inset(0 round 3)">{screen}</g>'
        f"</g>"
    )


def _volumio(cx: float, cy: float, r: float) -> str:
    """A small Volumio-style now-playing mark: a disc with the play triangle."""
    return (
        f'<g class="vol"><circle class="voldisc" cx="{cx}" cy="{cy}" r="{r}"/>'
        f'<circle class="volhole" cx="{cx}" cy="{cy}" r="{r * 0.26:.1f}"/>'
        f'<path class="volplay" d="M{cx - r * 0.2:.1f} {cy - r * 0.42:.1f} l{r * 0.7:.1f} {r * 0.42:.1f} l-{r * 0.7:.1f} {r * 0.42:.1f} z"/></g>'
    )


def _mac(x: float, y: float, w: float, h: float) -> str:
    """A small laptop seen head-on."""
    return (
        f'<g class="mac"><rect class="macbody" x="{x}" y="{y}" width="{w}" height="{h}" rx="5"/>'
        f'<rect class="macscreen" x="{x + 5}" y="{y + 5}" width="{w - 10}" height="{h - 10}" rx="2"/>'
        f'<path class="macbase" d="M{x - 7} {y + h + 3} h{w + 14} l5 7 h-{w + 24} z"/></g>'
    )


# --- Hero: the pry ---------------------------------------------------------------------------

def hero(model: str, *, narrow: bool = False) -> str:
    """A sealed Samsung TV on the desk; a spudger pry tool lifts a corner panel and the owner's
    own app (Volumio) lights up inside. A thin sdb link runs from a laptop to the set, a pulse
    traveling along it, tagged with the debug port. Everything shows lit by default; on play the
    panel pries open, the glow comes up and the pulse runs once."""
    if narrow:
        w, h = 440, 440
        body = (
            f'<rect class="bg" width="{w}" height="{h}"/>'
            f'<g transform="translate(70 36)">{_tv(0, 0, 300, 180, pid="hn", glow=True, screen=_hero_screen(300, 180))}</g>'
            + _pry(292, 60)
            + f'<g transform="translate(150 300)">{_mac(0, 0, 150, 92)}</g>'
            + _link(150, 332, 220, 150, "hn")
            + f'<g class="tag" transform="translate(236 258)">{_chip("sdb :26101", 110)}</g>'
            + f'<text class="mono dim" x="220" y="418" text-anchor="middle">{escape(model)} · Tizen 9</text>'
        )
        return svg(w, h, "hero narrow", "heron", f"Spudger prying open a {model}", _HERO_DESC, body)
    w, h = 1000, 400
    body = (
        f'<rect class="bg" width="{w}" height="{h}"/>'
        f'<g transform="translate(96 150)">{_mac(0, 0, 150, 92)}</g>'
        + _link(246, 182, 560, 150, "hw")
        + f'<g class="tag" transform="translate(352 120)">{_chip("sdb connect :26101", 170)}</g>'
        + f'<g transform="translate(560 54)">{_tv(0, 0, 360, 216, pid="hw", glow=True, screen=_hero_screen(360, 216))}</g>'
        + _pry(912, 84)
        + f'<text class="mono dim" x="740" y="340" text-anchor="middle">{escape(model)} · Tizen 9 · armv7</text>'
    )
    return svg(w, h, "hero wide", "herow", f"Spudger prying open a {model}", _HERO_DESC, body)


_HERO_DESC = (
    "A laptop links to a Samsung TV over sdb on port 26101; a nylon spudger lifts a corner of the "
    "sealed set and the owner's own Volumio app lights up on the screen."
)


def _hero_screen(w: float, h: float) -> str:
    cx, cy = w * 0.5, h * 0.46
    return (
        f'<rect class="screenbg" x="6" y="6" width="{w - 12}" height="{h - 12}"/>'
        + _volumio(cx, cy, h * 0.2)
        + f'<rect class="volbar" x="{w * 0.2:.0f}" y="{h * 0.76:.0f}" width="{w * 0.6:.0f}" height="5" rx="2.5"/>'
        + f'<rect class="volbar on" x="{w * 0.2:.0f}" y="{h * 0.76:.0f}" width="{w * 0.33:.0f}" height="5" rx="2.5"/>'
        + f'<text class="vollabel" x="{cx:.0f}" y="{h * 0.9:.0f}" text-anchor="middle">VolumioTV</text>'
    )


def _pry(x: float, y: float) -> str:
    """The spudger tool nudging a lifted corner panel; the panel is up by default, drops in on play."""
    return (
        f'<g class="pry" transform="translate({x} {y})">'
        f'<g class="lid"><path class="lidface" d="M0 0 l64 -22 l10 26 l-64 22 z"/>'
        f'{anim("transform", "16;0", "0.9s", "pry", tag="animateTransform", extra=ROTATE)}</g>'
        f'<path class="tool" d="M58 -40 l40 -16 l8 12 l-38 20 z"/>'
        f'<circle class="toolgrip" cx="104" cy="-50" r="7"/></g>'
    )


def _link(x1: float, y1: float, x2: float, y2: float, pid: str) -> str:
    """A thin sdb link with a pulse that runs along it once."""
    return (
        f'<g class="linkg"><path id="{pid}-link" class="link" d="M{x1} {y1} C{(x1 + x2) / 2:.0f} {y1 - 30:.0f} {(x1 + x2) / 2:.0f} {y2 - 30:.0f} {x2} {y2}"/>'
        f'<circle class="pulse" r="5" cx="{x1}" cy="{y1}">'
        f'<animateMotion begin="indefinite" dur="1.3s" fill="freeze" rotate="auto"><mpath href="#{pid}-link"/></animateMotion>'
        f'{anim("opacity", "1;1;0", "1.3s", pid + "p")}</circle></g>'
    )


def _chip(label: str, w: float) -> str:
    return (
        f'<rect class="chip" x="0" y="0" width="{w}" height="26" rx="13"/>'
        f'<text class="mono" x="{w / 2:.0f}" y="17" text-anchor="middle">{escape(label)}</text>'
    )


# --- The sdb link: broken server vs plain server ---------------------------------------------

def connect(model: str, *, narrow: bool = False) -> str:
    """The root-cause finding: the IDE's --only-detect-tizen server fails every connect, while a
    plain `sdb nodaemon server` connects and the TV returns its authorized banner."""
    banner = f"device::{model}::0"
    if narrow:
        w, h = 440, 470
        body = (
            f'<rect class="bg" width="{w}" height="{h}"/>'
            + _server(40, 30, 360, "IDE: sdb --only-detect-tizen", "failed to connect", False, "cn1")
            + _server(40, 190, 360, "plain: sdb nodaemon server", "device", True, "cn2")
            + _bannerbox(40, 350, 360, banner, "cn3")
        )
        return svg(w, h, "connect narrow", "cnn", "Two sdb servers, one broken and one that works", _CONN_DESC, body)
    w, h = 1000, 320
    body = (
        f'<rect class="bg" width="{w}" height="{h}"/>'
        + _server(40, 40, 440, "IDE respawns: sdb --only-detect-tizen", "failed to connect to remote target", False, "cw1")
        + _server(520, 40, 440, "plain: sdb nodaemon server", "device", True, "cw2")
        + _bannerbox(520, 196, 440, banner, "cw3")
        + f'<text class="mono dim" x="40" y="300">probe.py proves the TV is healthy: a raw CNXN frame comes back authorized.</text>'
    )
    return svg(w, h, "connect wide", "cnw", "Two sdb servers, one broken and one that works", _CONN_DESC, body)


_CONN_DESC = (
    "The Tizen IDE auto-starts sdb in --only-detect-tizen mode, which fails every connect; a plain "
    "sdb nodaemon server connects and the TV returns its authorized banner, device::model::0."
)


def _server(x: float, y: float, w: float, title: str, result: str, ok: bool, pid: str) -> str:
    cls = "ok" if ok else "bad"
    glyph = (
        f'<path class="mk ok" d="M{x + w - 34} {y + 18} l6 6 l12 -13"/>' if ok
        else f'<path class="mk bad" d="M{x + w - 36} {y + 10} l16 16 m0 -16 l-16 16"/>'
    )
    return (
        f'<g class="srv {cls} tag">'
        f'<rect class="card" x="{x}" y="{y}" width="{w}" height="120" rx="10"/>'
        f'<text class="mono small dim" x="{x + 18}" y="{y + 30}">{escape(title)}</text>'
        f'<rect class="termline" x="{x + 18}" y="{y + 48}" width="{w - 36}" height="30" rx="5"/>'
        f'<text class="mono" x="{x + 28}" y="{y + 68}">$ sdb connect &lt;ip&gt;:26101</text>'
        f'<text class="mono {cls}lbl" x="{x + 18}" y="{y + 102}">&rarr; {escape(result)}</text>'
        f"{glyph}</g>"
    )


def _bannerbox(x: float, y: float, w: float, banner: str, pid: str) -> str:
    return (
        f'<g class="tag"><rect class="banner" x="{x}" y="{y}" width="{w}" height="86" rx="10"/>'
        f'<text class="mono small dim" x="{x + 18}" y="{y + 28}">raw CNXN &rarr; authorized banner</text>'
        f'<text class="mono acc" x="{x + 18}" y="{y + 58}">{escape(banner)}</text></g>'
    )


# --- The sideload pipeline --------------------------------------------------------------------

def sideload(model: str, *, narrow: bool = False) -> str:
    """package -> sign (Samsung cert bound to the DUID) -> install -> launch, a .wgt running along
    the line and the Volumio tile landing on the TV's Apps row."""
    steps = [("package", ".wgt"), ("sign", "DUID cert"), ("install", "sdb"), ("launch", "Apps row")]
    if narrow:
        w, h = 440, 470
        rows = []
        for i, (s, sub) in enumerate(steps):
            yy = 30 + i * 80
            flow = "" if i == 3 else f'<path class="flow" d="M220 {yy + 58} v22"/>'
            rows.append(
                f'<g class="tag"><rect class="step" x="60" y="{yy}" width="320" height="58" rx="10"/>'
                f'<text class="steplabel" x="86" y="{yy + 26}">{i + 1}. {escape(s)}</text>'
                f'<text class="mono small dim" x="86" y="{yy + 46}">{escape(sub)}</text>{flow}</g>'
            )
        body = f'<rect class="bg" width="{w}" height="{h}"/>' + "".join(rows)
        return svg(w, h, "sideload narrow", "sln", "The sideload pipeline", _SIDE_DESC, body)
    w, h = 1000, 300
    xs = [60, 300, 540, 780]
    cards = "".join(
        f'<g class="tag"><rect class="step" x="{xs[i]}" y="70" width="160" height="90" rx="10"/>'
        f'<text class="steplabel" x="{xs[i] + 20}" y="104">{i + 1}. {escape(s)}</text>'
        f'<text class="mono small dim" x="{xs[i] + 20}" y="130">{escape(sub)}</text></g>'
        for i, (s, sub) in enumerate(steps)
    )
    arrows = "".join(f'<path class="flow" d="M{xs[i] + 160} 115 h40"/>' for i in range(3))
    wgt = (
        f'<g class="wgt"><rect x="0" y="-11" width="40" height="22" rx="4"/>'
        f'<text class="mono small" x="20" y="4" text-anchor="middle">wgt</text>'
        f'<animateMotion begin="indefinite" dur="2.4s" fill="freeze" path="M80 48 H840"/>'
        f'{anim("opacity", "0;1;1;1;0", "2.4s", "wgtp")}</g>'
    )
    body = (
        f'<rect class="bg" width="{w}" height="{h}"/>' + cards + arrows + wgt
        + f'<text class="mono dim" x="60" y="210">tizen package -t wgt -s SamsungTV  &rarr;  sdb install Volumio.wgt  &rarr;  app launched</text>'
        + f'<text class="mono acc" x="60" y="244">install completed &middot; Volumio tile on the {escape(model)} Apps row</text>'
    )
    return svg(w, h, "sideload wide", "slw", "The sideload pipeline", _SIDE_DESC, body)


_SIDE_DESC = (
    "Four steps: package the app as a .wgt, sign it with a Samsung certificate bound to the TV's "
    "DUID, install it over sdb, and launch it so the Volumio tile lands on the TV's Apps row."
)


# --- The retail access ceiling ---------------------------------------------------------------

def ceiling(can: list[str], *, narrow: bool = False) -> str:
    """What the retail TV, with no root, lets you do (left) and what it keeps locked (right)."""
    cannot = ["root (sdbd_rootperm)", "arbitrary sdb shell", "system-path file I/O"]
    if narrow:
        w, h = 440, 470
        body = (
            f'<rect class="bg" width="{w}" height="{h}"/>'
            + _list_card(30, 30, 380, "You can", can, True, "cen1")
            + _list_card(30, 250, 380, "Locked without root", cannot, False, "cen2")
        )
        return svg(w, h, "ceiling narrow", "cen", "What the retail TV allows and what it locks", _CEIL_DESC, body)
    w, h = 1000, 320
    body = (
        f'<rect class="bg" width="{w}" height="{h}"/>'
        + _list_card(40, 40, 440, "You can, with no root", can, True, "cew1")
        + _list_card(520, 40, 440, "Locked without root", cannot, False, "cew2")
    )
    return svg(w, h, "ceiling wide", "cew", "What the retail TV allows and what it locks", _CEIL_DESC, body)


_CEIL_DESC = (
    "On a retail set with no root you can install, launch and debug apps, do sandbox file I/O and "
    "read device info over REST; root, an arbitrary sdb shell and system-path file access stay locked."
)


def _list_card(x: float, y: float, w: float, title: str, items: list[str], ok: bool, pid: str) -> str:
    cls = "ok" if ok else "bad"
    rows = []
    for i, it in enumerate(items):
        yy = y + 70 + i * 40
        mark = (
            f'<path class="mk ok" d="M{x + 22} {yy - 5} l6 6 l12 -13"/>' if ok
            else f'<g class="bars"><rect class="bar" x="{x + 16}" y="{yy - 13} " width="22" height="18" rx="3"/>'
            f'<path class="barshackle" d="M{x + 21} {yy - 13} v-5 a6 6 0 0 1 12 0 v5"/></g>'
        )
        rows.append(
            f'<g class="tag">{mark}<text class="item" x="{x + 48}" y="{yy}">{escape(it)}</text></g>'
        )
    return (
        f'<g class="listc {cls}"><rect class="card" x="{x}" y="{y}" width="{w}" height="{70 + len(items) * 40}" rx="10"/>'
        f'<text class="listtitle {cls}lbl" x="{x + 20}" y="{y + 36}">{escape(title)}</text>'
        f'<path class="hair" d="M{x + 20} {y + 50} H{x + w - 20}"/>' + "".join(rows) + "</g>"
    )


# --- The roadmap trail ------------------------------------------------------------------------

def trail(done: list[str], *, narrow: bool = False) -> str:
    """A ridge trail of what's shipped, then an ADR gate before the owner-choice root track. Uses
    the family's trail/waypoint motion (the line draws, the markers land)."""
    stops = ["Dev Mode + sdb", "Samsung cert", "VolumioTV live", "Samsung skills", "Root (ADR gate)"]
    if narrow:
        w, h = 440, 470
        pts = [(80, 70), (200, 150), (320, 210), (200, 300), (120, 400)]
        line = "M" + " ".join(f"{x} {y}" for x, y in pts)
        marks = _trail_marks(pts, stops, narrow=True)
        body = f'<rect class="bg" width="{w}" height="{h}"/><path class="trail" d="{line}"/>' + marks
        return svg(w, h, "trail narrow", "trn", "The Spudger roadmap trail", _TRAIL_DESC, body)
    w, h = 1000, 300
    pts = [(70, 210), (270, 150), (470, 190), (670, 120), (900, 170)]
    line = "M" + " ".join(f"{x} {y}" for x, y in pts)
    body = (
        f'<rect class="bg" width="{w}" height="{h}"/>'
        f'<path class="ridge far" d="M0 250 L180 180 L360 230 L560 160 L760 220 L1000 150"/>'
        f'<path class="trail" d="{line}"/>' + _trail_marks(pts, stops)
    )
    return svg(w, h, "trail wide", "trw", "The Spudger roadmap trail", _TRAIL_DESC, body)


_TRAIL_DESC = (
    "A trail of shipped milestones: Developer Mode and sdb, the Samsung certificate, VolumioTV live, "
    "Samsung's agent skills, and a gated owner-choice root track held behind the project's ADR."
)


def _trail_marks(pts: list[tuple[int, int]], stops: list[str], *, narrow: bool = False) -> str:
    out = []
    for i, ((x, y), label) in enumerate(zip(pts, stops)):
        gate = i == len(pts) - 1
        dot = (
            f'<path class="gate" d="M{x - 10} {y - 12} h20 v24 h-20 z"/>' if gate
            else f'<circle class="wp" cx="{x}" cy="{y}" r="7" style="--i:{i}"/>'
        )
        ty = y - 18 if (i % 2 == 0 or narrow) else y + 30
        anchor = "middle"
        out.append(
            f'<g class="tag" style="--i:{i}">{dot}'
            f'<text class="wplabel" x="{x}" y="{ty}" text-anchor="{anchor}">{escape(label)}</text></g>'
        )
    return "".join(out)


# --- "What it is" cards -----------------------------------------------------------------------

ICONS = {
    "sanctioned": '<path d="M22 5l12 5v9c0 8-5 13-12 15-7-2-12-7-12-15v-9z"/><path class="a" d="M16 21l4 4 9-9"/>',
    "own": '<rect x="7" y="12" width="30" height="20" rx="2"/><path d="M18 36h8M22 32v4"/><path class="a" d="M15 22l4 4 9-9"/>',
    "files": '<path d="M12 7h12l6 6v22H12z"/><path d="M24 7v6h6"/><path class="a" d="M17 24h10M17 30h6"/>',
    "open": '<path d="M8 34l6-20h24l-6 20z"/><path d="M8 34h24M14 14v-4h12v4"/>',
}


def icon(name: str) -> str:
    return f'<svg class="ico" viewBox="0 0 44 44" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


# --- Light-mode palette, for the still social card (rsvg has no var()) ------------------------

LIGHT = {
    "--bg": "#f2f0e9", "--panel": "#faf9f5", "--ink": "#161514", "--stone": "#5f5d57",
    "--rule": "#d8d4c9", "--accent": "#c15a24", "--accent-ink": "#9c4414", "--desk": "#e7dcc8",
    "--ink2": "#3d3c39",
}


def social_card(stats: list[tuple[int, str]], model: str) -> str:
    L = LIGHT
    cells = []
    for i, (n, label) in enumerate(stats):
        x = 70 + i * 165
        cells.append(
            f'<text x="{x}" y="534" font-family="Schibsted Grotesk" font-weight="700" font-size="46" fill="{L["--ink"]}">{n}</text>'
            f'<text x="{x}" y="564" font-family="JetBrains Mono" font-size="14" fill="{L["--stone"]}">{escape(label)}</text>'
        )
    # A small lit TV with the pry, drawn flat for the still card.
    tv = (
        f'<g transform="translate(846 150)">'
        f'<rect x="4" y="12" width="300" height="186" rx="8" fill="#000" opacity=".14"/>'
        f'<rect x="0" y="0" width="300" height="186" rx="8" fill="#1d1b19"/>'
        f'<rect x="8" y="8" width="284" height="170" rx="4" fill="#0f1a15"/>'
        f'<circle cx="150" cy="84" r="34" fill="none" stroke="{L["--accent"]}" stroke-width="5"/>'
        f'<circle cx="150" cy="84" r="9" fill="{L["--accent"]}"/>'
        f'<path d="M144 70 l20 14 l-20 14 z" fill="{L["--accent"]}"/>'
        f'<rect x="60" y="140" width="180" height="6" rx="3" fill="#2c3a33"/>'
        f'<rect x="60" y="140" width="66" height="6" rx="3" fill="{L["--accent"]}"/>'
        f'<text x="150" y="166" text-anchor="middle" font-family="JetBrains Mono" font-size="13" fill="#9fc7b5">VolumioTV</text>'
        f'<path d="M296 6 l40 -14 l8 12 l-40 16 z" fill="{L["--ink"]}"/>'
        f'</g>'
    )
    grain = DEFS[DEFS.index('<filter id="grain"'):DEFS.index("</filter>") + 9]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">'
        f"<defs>{grain}</defs>"
        f'<rect width="1200" height="630" fill="{L["--bg"]}"/>'
        f'<rect x="770" width="430" height="630" fill="{L["--desk"]}"/>'
        f'<path d="M770 0V630" stroke="{L["--rule"]}"/>'
        f'<g transform="translate(70 62)" fill="{L["--ink"]}"><svg width="33" height="37" viewBox="{RYOPS_BOX}"><path d="{RYOPS_PATH}"/></svg></g>'
        f'<text x="116" y="91" font-family="Schibsted Grotesk" font-weight="650" font-size="26" fill="{L["--ink"]}">ry-ops.dev</text>'
        f'<text x="70" y="214" font-family="Schibsted Grotesk" font-weight="700" font-size="104" letter-spacing="-4" fill="{L["--ink"]}">Spudger</text>'
        f'<text x="70" y="282" font-family="Source Serif 4" font-size="33" fill="{L["--ink"]}">Pry your own TV open with Samsung&#8217;s own keys.</text>'
        f'<text x="70" y="328" font-family="Source Serif 4" font-size="23" fill="{L["--stone"]}">Sideload your own app onto a {escape(model)},</text>'
        f'<text x="70" y="358" font-family="Source Serif 4" font-size="23" fill="{L["--stone"]}">through Developer Mode, sdb and a Samsung cert.</text>'
        f'<path d="M70 474H720" stroke="{L["--rule"]}"/>'
        + "".join(cells) + tv
        + f'<text x="1130" y="600" text-anchor="end" font-family="JetBrains Mono" font-size="14" fill="{L["--stone"]}">ry-ops.github.io/spudger</text>'
        + "</svg>"
    )
