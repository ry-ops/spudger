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


# --- Hero: pry it open -----------------------------------------------------------------------

# One shared timeline. site.js begins every SMIL in the scene at once and seeks to 0; the stagger
# lives in each step's keyTimes, so the whole hero is choreographed from a single play(). Every
# element's base attributes are its final frame, so reduced motion, no JavaScript, Pause, print and
# the still render all show the finished picture: the set open, signed, linked, the app playing.
HERO_T = "3.4s"
_EASE = "0.3 0 0.2 1"


def _hk(attr: str, values: str, keytimes: str, *, splines: str = "", tag: str = "animate", extra: str = "") -> str:
    """A keyframed step on the hero timeline. With splines it eases; without, it holds and cuts."""
    mode = f'calcMode="spline" keySplines="{splines}"' if splines else 'calcMode="linear"'
    return (
        f'<{tag} begin="indefinite" attributeName="{attr}" values="{values}" '
        f'keyTimes="{keytimes}" dur="{HERO_T}" {mode} fill="freeze" {extra}/>'
    )


def _tv2(pid: str, w: float, h: float, screen: str) -> str:
    """The hero set: a deep bezel with a lit inner edge, a stand and foot, a soft screen glow that
    comes up as it opens, and the screen markup clipped inside. Drawn from 0,0."""
    bw = 12  # bezel width
    sx, sy, sw, sh = bw, bw, w - 2 * bw, h - 2 * bw
    cx = w / 2
    return (
        f'<g class="set">'
        # stand + foot, behind the bezel
        f'<rect class="stand" x="{cx - 17:.0f}" y="{h - 2:.0f}" width="34" height="26" rx="3"/>'
        f'<path class="foot" d="M{cx - 58:.0f} {h + 22:.0f} h116 l12 14 h-140 z"/>'
        # the panel glow, low by default, comes up on open
        f'<rect class="panelglow" x="{sx - 4:.0f}" y="{sy - 4:.0f}" width="{sw + 8:.0f}" height="{sh + 8:.0f}" rx="6">'
        f'{_hk("opacity", "0;0;0.55;0.55", "0;0.2;0.46;1", splines=f"0 0 1 1;{_EASE};0 0 1 1")}</rect>'
        # bezel, then a lit inner edge for depth
        f'<rect class="bezel" x="0" y="0" width="{w}" height="{h}" rx="12"/>'
        f'<rect class="bezlip" x="4" y="4" width="{w - 8:.0f}" height="{h - 8:.0f}" rx="9"/>'
        # the screen
        f'<g clip-path="inset({bw}px round 5px)"><g transform="translate({sx} {sy})">{screen}</g></g>'
        f'<rect class="bezedge" x="{sx - 1:.0f}" y="{sy - 1:.0f}" width="{sw + 2:.0f}" height="{sh + 2:.0f}" rx="4"/>'
        f'</g>'
    )


def _screen(pid: str, w: float, h: float) -> str:
    """Inside the panel: a thin developer-mode bar that lights as the set opens, then VolumioTV
    blooming in — the album mark, a growing progress bar, a now-playing label and a short queue."""
    discx, discy, r = w * 0.27, h * 0.5, min(w, h) * 0.2
    barx, bary, barw = w * 0.46, h * 0.5, w * 0.42
    # developer-mode bar across the top: dim by default, copper when the set is opened
    dev = (
        f'<g class="devbar">'
        f'<rect class="devtrack" x="0" y="0" width="{w}" height="22"/>'
        f'<circle class="devdot" cx="16" cy="11" r="4">'
        f'{_hk("opacity", "0.2;0.2;1;1", "0;0.28;0.44;1", splines=f"0 0 1 1;{_EASE};0 0 1 1")}</circle>'
        f'<text class="devlabel" x="30" y="15">Developer mode</text>'
        f'<text class="devlabel on" x="{w - 12:.0f}" y="15" text-anchor="end">ON'
        f'{_hk("opacity", "0;0;1;1", "0;0.3;0.46;1")}</text></g>'
    )
    # VolumioTV, blooming after the set opens
    app = (
        f'<g class="volapp">'
        f'{_hk("opacity", "0;0;1;1", "0;0.6;0.78;1", splines=f"0 0 1 1;{_EASE};0 0 1 1")}'
        f'<g class="voldiscg" transform="translate({discx:.0f} {discy:.0f})">'
        f'<g>{_hk("transform", "0;0;1.08;1;1", "0;0.6;0.74;0.82;1", tag="animateTransform", extra="type=\"scale\"", splines=f"0 0 1 1;0.2 0.8 0.3 1.2;{_EASE};0 0 1 1")}'
        f'<circle class="voldisc" cx="0" cy="0" r="{r:.0f}"/>'
        f'<circle class="volhole" cx="0" cy="0" r="{r * 0.26:.0f}"/>'
        f'<path class="volplay" d="M{-r * 0.16:.0f} {-r * 0.4:.0f} l{r * 0.6:.0f} {r * 0.4:.0f} l{-r * 0.6:.0f} {r * 0.4:.0f} z"/></g></g>'
        # now-playing progress bar, fills on play
        f'<rect class="volbar" x="{barx:.0f}" y="{bary:.0f}" width="{barw:.0f}" height="6" rx="3"/>'
        f'<rect class="volbar on" x="{barx:.0f}" y="{bary:.0f}" width="{barw * 0.34:.0f}" height="6" rx="3">'
        f'{_hk("width", f"0;0;{barw * 0.34:.0f};{barw * 0.34:.0f}", "0;0.72;0.95;1", splines=f"0 0 1 1;{_EASE};0 0 1 1")}</rect>'
        f'<text class="vollabel" x="{barx:.0f}" y="{bary - 12:.0f}">Now playing</text>'
        f'<text class="volname" x="{barx:.0f}" y="{bary + 30:.0f}">VolumioTV · your app</text>'
        # a short queue, for body
        + "".join(
            f'<rect class="volq" x="{barx:.0f}" y="{bary + 44 + i * 12:.0f}" width="{barw * (0.9 - i * 0.18):.0f}" height="4" rx="2"/>'
            for i in range(3)
        )
        + f'</g>'
    )
    return f'<rect class="screenbg" x="0" y="0" width="{w}" height="{h}"/>{dev}{app}'


def _seam(pid: str, height: float) -> str:
    """The pry: a seam of copper light drawn up the opening edge of the panel as the tool levers."""
    d = f"M0 {height:.0f} L0 0"
    rev = _hk("stroke-dashoffset", "100;100;0;0", "0;0.12;0.34;1", splines=f"0 0 1 1;{_EASE};0 0 1 1")
    return (
        f'<g class="seamg">'
        f'<path class="seamglow" d="{d}" pathLength="100" stroke-dasharray="100">{rev}</path>'
        f'<path class="seam" d="{d}" pathLength="100" stroke-dasharray="100">'
        f'{_hk("stroke-dashoffset", "100;100;0;0", "0;0.12;0.34;1", splines=f"0 0 1 1;{_EASE};0 0 1 1")}</path></g>'
    )


def _tool(pid: str) -> str:
    """The spudger: a flat nylon pry with a copper tip. It slides in from the left, then levers the
    seam. The tip rests at 0,0 (the top of the seam). Final frame: landed, levered."""
    blade = (
        f'<path class="tool" d="M2 2 L52 -12 L96 -22 L100 -14 L58 2 L6 12 Z"/>'
        f'<path class="tooltip" d="M2 2 L18 -2 L20 4 L6 10 Z"/>'
        f'<rect class="toolgrip" x="92" y="-30" width="54" height="20" rx="10"/>'
    )
    lever = _hk("transform", "-8;-8;2;0;0", "0;0.16;0.26;0.32;1", tag="animateTransform", extra="type=\"rotate\"", splines=f"0 0 1 1;{_EASE};{_EASE};0 0 1 1")
    slide = _hk("transform", "-150 -34;-150 -34;0 0;0 0", "0;0.02;0.2;1", tag="animateTransform", extra="type=\"translate\"", splines=f"0 0 1 1;{_EASE};0 0 1 1")
    return f'<g class="toolslide">{slide}<g class="toollever">{lever}{blade}</g></g>'


def _cert(pid: str) -> str:
    """The Samsung certificate: a small copper seal that stamps in once the set is open — the app is
    signed, not jailbroken. Centered at 0,0."""
    inner = (
        f'<circle class="certring" cx="0" cy="0" r="17"/>'
        f'<circle class="certring in" cx="0" cy="0" r="11"/>'
        f'<path class="certkey" d="M-6 0 L-2 5 L7 -6" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    pop = _hk("transform", "scale(0);scale(0);scale(1.18);scale(1);scale(1)", "0;0.26;0.36;0.42;1", tag="animateTransform", extra="type=\"scale\"", splines=f"0 0 1 1;0.2 0.8 0.3 1.2;{_EASE};0 0 1 1")
    return (
        f'<g class="certg"><g class="certpop">{pop}{inner}</g>'
        f'<text class="certlabel" x="0" y="34" text-anchor="middle">signed</text></g>'
    )


def _laptop(pid: str, w: float, h: float) -> str:
    """The developer's laptop, head-on, its terminal showing the sdb handshake. The connected line
    lights as the link reaches the set. Drawn from 0,0."""
    sw, sh = w - 16, h - 16
    line2 = (
        f'<circle class="okdot" cx="14" cy="{sh * 0.62:.0f}" r="3.5">'
        f'{_hk("opacity", "0;0;1;1", "0;0.48;0.56;1")}</circle>'
        f'<text class="cmd ok" x="24" y="{sh * 0.62 + 4:.0f}">connected'
        f'{_hk("opacity", "0;0;1;1", "0;0.48;0.56;1")}</text>'
    )
    return (
        f'<g class="laptop"><rect class="macbody" x="0" y="0" width="{w}" height="{h}" rx="7"/>'
        f'<rect class="termwin" x="8" y="8" width="{sw}" height="{sh}" rx="3"/>'
        f'<text class="cmd" x="16" y="{sh * 0.34:.0f}">$ sdb connect</text>'
        f'{line2}'
        f'<path class="macbase" d="M-9 {h + 3:.0f} h{w + 18:.0f} l7 9 h-{w + 32:.0f} z"/></g>'
    )


def _sdblink(pid: str, d: str, port: tuple[float, float]) -> str:
    """The sdb link drawing from the laptop to the set, and the .wgt package riding it in. Path and
    packet live in root coordinates so the packet can follow the path. Final frame: linked, delivered."""
    px, py = port
    draw = _hk("stroke-dashoffset", "100;100;0;0", "0;0.26;0.5;1", splines=f"0 0 1 1;{_EASE};0 0 1 1")
    motion = (
        f'<animateMotion begin="indefinite" dur="{HERO_T}" fill="freeze" keyPoints="0;0;1;1" '
        f'keyTimes="0;0.5;0.72;1" calcMode="linear"><mpath href="#{pid}-link"/></animateMotion>'
    )
    pkt = (
        f'<g class="pkt"><rect x="-19" y="-11" width="38" height="22" rx="5"/>'
        f'<text x="0" y="4" text-anchor="middle">wgt</text>{motion}'
        f'{_hk("opacity", "0;0;1;1;0;0", "0;0.49;0.52;0.69;0.73;1")}</g>'
    )
    return (
        f'<path id="{pid}-link" class="sdb" d="{d}" pathLength="100" stroke-dasharray="100">{draw}</path>'
        f'<circle class="port" cx="{px:.0f}" cy="{py:.0f}" r="4.5"/>{pkt}'
    )


def _ticks(pid: str, items: list[tuple[float, str]], y: float, starts: list[str]) -> str:
    """A thin baseline of lit steps — developer mode, link, sideload — coming up in order."""
    out = []
    for (x, label), t0 in zip(items, starts):
        out.append(
            f'<g class="tick"><circle class="tickring" cx="{x:.0f}" cy="{y:.0f}" r="5"/>'
            f'<circle class="tickdot" cx="{x:.0f}" cy="{y:.0f}" r="3">'
            f'{_hk("opacity", "0;0;1;1", f"0;{t0};{float(t0) + 0.08:.2f};1")}</circle>'
            f'<text class="ticklabel" x="{x + 12:.0f}" y="{y + 4:.0f}">{escape(label)}</text></g>'
        )
    return "".join(out)


_HERO_DESC = (
    "A nylon spudger levers a seam of copper light up the edge of a sealed Samsung TV; a laptop "
    "links to it over sdb, a signed .wgt package rides the link in, and the owner's own VolumioTV "
    "app blooms on the screen — developer mode, signing and sideload all without root."
)


def hero(model: str, *, narrow: bool = False) -> str:
    """Pry it open: a sealed Samsung set, levered along a copper seam with the sanctioned tools,
    signed with a Samsung certificate, linked over sdb, and running the owner's own app — the whole
    story in one move. Holds its final (open, signed, playing) frame when it isn't playing."""
    if narrow:
        w, h = 440, 462
        tv_w, tv_h = 360, 214
        tvx, tvy = 40, 24
        bw = 12
        screen = _screen("hn", tv_w - 2 * bw, tv_h - 2 * bw)
        port = (tvx + 150, tvy + tv_h + 18)
        link = f"M118 352 C 150 320 150 250 {port[0]:.0f} {port[1]:.0f}"
        body = (
            f'<rect class="bg" width="{w}" height="{h}"/>'
            f'<ellipse class="halo" cx="{tvx + tv_w / 2:.0f}" cy="{tvy + tv_h / 2:.0f}" rx="210" ry="150"/>'
            f'<ellipse class="shadow" cx="{tvx + tv_w / 2:.0f}" cy="{tvy + tv_h + 40:.0f}" rx="150" ry="14"/>'
            f'<g transform="translate({tvx} {tvy})">{_tv2("hn", tv_w, tv_h, screen)}</g>'
            f'<g transform="translate({tvx + bw} {tvy + bw})">{_seam("hn", tv_h - 2 * bw)}</g>'
            f'<g transform="translate({tvx + bw} {tvy + bw})">{_tool("hn")}</g>'
            f'<g transform="translate({tvx + 48} {tvy + 44})">{_cert("hn")}</g>'
            f'<g transform="translate(40 352)">{_laptop("hn", 156, 96)}</g>'
            + _sdblink("hn", link, port)
            + f'<text class="mono dim" x="16" y="18">{escape(model)} · Tizen 9</text>'
        )
        return svg(w, h, "hero narrow", "heron", f"Spudger prying open a {model}", _HERO_DESC, body)

    w, h = 1040, 430
    tv_w, tv_h = 400, 250
    tvx, tvy = 506, 54
    bw = 12
    screen = _screen("hw", tv_w - 2 * bw, tv_h - 2 * bw)
    port = (tvx + bw, tvy + tv_h - 24)
    link = f"M186 300 C 320 296 384 {port[1]:.0f} {port[0]:.0f} {port[1]:.0f}"
    body = (
        f'<rect class="bg" width="{w}" height="{h}"/>'
        f'<ellipse class="halo" cx="{tvx + tv_w / 2:.0f}" cy="{tvy + tv_h / 2:.0f}" rx="300" ry="190"/>'
        f'<ellipse class="shadow" cx="{tvx + tv_w / 2:.0f}" cy="{tvy + tv_h + 40:.0f}" rx="180" ry="16"/>'
        f'<g transform="translate({tvx} {tvy})">{_tv2("hw", tv_w, tv_h, screen)}</g>'
        f'<g transform="translate({tvx + bw} {tvy + bw})">{_seam("hw", tv_h - 2 * bw)}</g>'
        f'<g transform="translate({tvx + bw} {tvy + bw})">{_tool("hw")}</g>'
        f'<g transform="translate({tvx + 46} {tvy + 44})">{_cert("hw")}</g>'
        f'<g transform="translate(78 250)">{_laptop("hw", 190, 116)}</g>'
        + _sdblink("hw", link, port)
        + _ticks("hw", [(360, "developer mode"), (560, "sdb connect"), (760, "sideload")], 404, ["0.3", "0.5", "0.72"])
        + f'<text class="mono dim" x="24" y="34">{escape(model)} · Tizen 9 · armv7</text>'
    )
    return svg(w, h, "hero wide", "herow", f"Spudger prying open a {model}", _HERO_DESC, body)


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
