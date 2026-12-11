"""Build Spudger's GitHub Pages site: python3 site/build.py [OUTDIR] (default: _site).

Standard library only, so the Pages workflow needs nothing but Python. It writes one page,
index.html, whose facts come from the repository through site/source.py: the TV model and Tizen
version, the three tools in tools/, the hard-won findings, the retail access ceiling, the Quick
start, the final-mile runbook and the project's ADR. The pictures (site/art.py) are drawn in the
page's CSS variables so they follow light and dark mode.

Spudger's own docs are written in the plural; ry-ops copy is first person singular, so the site's
prose is authored in the first person from those facts, and the docs are quoted word for word only
where a passage carries no we/our/us (the FAQ, the ethics line) or is a command. The site has no
releases page or feed: the repo keeps no CHANGELOG and isn't versioned (noted in the PR).

python3 site/build.py --og redraws site/og.png from site/art.py (rsvg-convert, or librsvg through
ctypes) and stamps site/og.json; site/test_site.py fails when the stamp is stale. site/PLAYBOOK.md
is the benchmark every ry-ops project site matches.
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import art  # noqa: E402
import source as S  # noqa: E402

NAME = "Spudger"
SLUG = "ry-ops/spudger"
SITE = "https://ry-ops.github.io/spudger/"
REPO = "https://github.com/ry-ops/spudger"
BLOB = REPO + "/blob/main/"
TREE = REPO + "/tree/main/"
BRAND = "ry-ops"
BRAND_URL = "https://ry-ops.dev"
TITLE = "Spudger: sideload your own app onto a Samsung Tizen TV, with Samsung's own tools"
DESC = ("Spudger pries a Samsung QLED TV open with Samsung's own tools — Developer Mode, sdb and a "
        "Samsung certificate — to sideload your own app, no root needed.")
STAR = art.STAR

# Each README section maps to the question it answers and its anchor on the page. A README section
# that isn't listed here fails the build, so a new section can't silently go missing.
QUESTIONS = {
    "What this is": ("what", "What is Spudger?"),
    "Tools": ("tools", "What do the three tools do?"),
    "Quick start": ("start", "How do I get started?"),
    "Layout": ("layout", "What's in the repository?"),
    "Status": ("status", "Where does Spudger stand?"),
}

# Anchors for the authored bands that aren't README sections (the docs are written in "we").
EXTRA = {
    "install": "How do I install the toolchain?",
    "connect": "Why wouldn't sdb connect, and what fixed it?",
    "sideload": "How do I sign and sideload the app?",
    "cert": "Why do I need a Samsung certificate?",
    "ceiling": "What can I do on a retail TV without root?",
    "roadmap": "What's next for Spudger?",
    "ethics": "Is this piracy or jailbreaking?",
    "faq": "Spudger FAQ",
}

# FAQ answers are passages from the README and docs, word for word, and carry no we/our/us so the
# first-person site can show them as they stand. site/test_site.py checks each is in the repo.
FAQ = [
    ("Is this piracy or jailbreaking?",
     "**Spudger operates only within the vendor-sanctioned developer surface, on\nhardware the operator owns, to help owners make their own device their own.**"),
    ("Which TV does it target?",
     "The first payload is **VolumioTV** — a full-screen Volumio music front-end with\nTV-remote media controls — running on a `QN43Q60DAFXZA` (Tizen 9)."),
    ("Why wouldn't `sdb connect` work?",
     "A server auto-started as `sdb fork-server server --only-detect-tizen` (the\ndefault when a client *or the Tizen Studio IDE* spawns it) **fails every\n`connect`**."),
    ("What's the fix for the sdb server?",
     "close the IDE → `pkill -9 -f 'sdb\nfork-server'` → start a plain `sdb nodaemon server` → `sdb connect` → Allow on\nTV → `device`."),
    ("Why is a generic Tizen certificate rejected?",
     "A\n**Samsung** author+distributor cert bound to the DUID is required, and creating\nit needs the **full GUI IDE**"),
    ("Can I get root, and is that sanctioned?",
     "The sanctioned surface above does **not** include root."),
    ("Does the repo hold my DUID or any secrets?",
     "The real DUID, Wi-Fi MAC, and LAN IPs are not\nin this repo."),
    ("Can I launch the app from my Mac over the network?",
     "Can't launch apps/browser from the Mac via API."),
]


# --- Markdown (only what the few quoted passages and tables need) -------------------------------

ITALIC = r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])"
ANCHORS = {a for a, _ in list(QUESTIONS.values())} | set(EXTRA)


def _link(url: str, depth: int = 0) -> str:
    if url.startswith(("http://", "https://")):
        return url
    if url.startswith("#"):
        return url if url[1:] in ANCHORS else BLOB + "README.md" + url
    path = url.split("#")[0]
    return (TREE if (ROOT / path).is_dir() else BLOB) + url


def inline(md: str, depth: int = 0) -> str:
    codes: list[str] = []

    def stash(m: re.Match) -> str:
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, md)
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(ITALIC, r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
               lambda m: f'<a href="{html.escape(_link(html.unescape(m.group(2)), depth))}">{m.group(1)}</a>', s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def plain(md: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    s = s.replace("***", "").replace("**", "").replace("`", "")
    s = re.sub(ITALIC, r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def code_block(code: str, lang: str = "") -> str:
    cls = f' class="language-{lang}"' if lang else ""
    return f"<pre><code{cls}>{html.escape(code)}</code></pre>"


# --- Shared page parts --------------------------------------------------------------------------

CSS = (HERE / "style.css").read_text() + (HERE / "spudger.css").read_text()
FONT = "fonts/schibsted-grotesk-latin-wght-normal.woff2"
ORG_ID = SITE + "#ry-ops"
APP_ID = SITE + "#app"
ORG = {
    "@type": "Organization", "@id": ORG_ID, "name": BRAND, "url": BRAND_URL,
    "logo": {"@type": "ImageObject", "url": SITE + "ry-ops.png", "width": 512, "height": 512},
    "sameAs": ["https://github.com/ry-ops"],
}  # fmt: skip
THEME_JS = (
    'try{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t;'
    'if(localStorage.getItem("motion")==="off")document.documentElement.classList.add("still")}catch(e){}'
    'document.documentElement.classList.add("js")'
)


def csp() -> str:
    digest = base64.b64encode(hashlib.sha256(THEME_JS.encode()).digest()).decode()
    return (
        f"default-src 'self'; script-src 'self' 'sha256-{digest}'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; font-src 'self'; connect-src https://api.github.com; object-src 'none'; "
        "frame-src 'none'; base-uri 'self'; form-action 'none'"
    )


def ld_script(graph: list[dict]) -> str:
    blob = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return '<script type="application/ld+json">' + blob.replace("</", "<\\/") + "</script>"


OG_ALT = (f"Spudger by ry-ops: pry your own Samsung {S.model()} open with Samsung's own keys, with the "
          "counts of its tools, findings, shipped milestones and no-root powers.")


def head(*, title: str, desc: str, url: str, depth: int, graph: list[dict], robots: str = "") -> str:
    up = "../" * depth
    css = CSS.replace("url(fonts/", f"url({up}fonts/")
    robots = robots or "index, follow, max-image-preview:large, max-snippet:-1"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp()}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="author" content="{BRAND}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f2f0e9">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#181715">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME} by {BRAND}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}og.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(OG_ALT)}">
<meta property="og:logo" content="{SITE}ry-ops.png">
<meta property="article:author" content="{BRAND_URL}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{SITE}og.png">
<meta name="twitter:image:alt" content="{html.escape(OG_ALT)}">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}ry-ops.png">
<link rel="manifest" href="{up}site.webmanifest">
<link rel="author" href="{BRAND_URL}">
<link rel="alternate" type="text/plain" title="llms.txt" href="{up}llms.txt">
<link rel="alternate" type="application/json" title="Spudger, as JSON" href="{up}spudger.json">
<link rel="preload" href="{up}{FONT}" as="font" type="font/woff2" crossorigin>
<script>{THEME_JS}</script>
{ld_script(graph)}
<style>{css}</style>
<script src="{up}site.js" defer></script>
</head>"""


NAV = [
    ("#start", "Start", False),
    ("#connect", "The sdb fix", True),
    ("#sideload", "Sideload", True),
    ("#ceiling", "Access", True),
    ("#ethics", "Ethics", False),
    ("#faq", "FAQ", False),
]


def spudger_logo() -> str:
    """A small pry-tool mark: a spudger nudging a lifted edge."""
    return ('<svg class="logo" viewBox="0 0 44 44" aria-hidden="true" focusable="false">'
            '<g fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M7 30 L26 23 l3 8 L10 38 z"/><path d="M27 20 l10 -5 l3 5 l-10 6 z"/>'
            '<path d="M7 30 q-2 6 1 9"/></g></svg>')


def header() -> str:
    out = []
    for href, label, opt in NAV:
        out.append(f'<li{" class=opt" if opt else ""}><a href="{href}">{label}</a></li>')
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
{art.DEFS}
<header class="top">
<div class="wrap">
<a class="by" href="{BRAND_URL}" title="ry-ops.dev">{art.ryops("mark", "ry-ops")}</a>
<span class="sep" aria-hidden="true">/</span>
<a class="brand" href="./">{spudger_logo()}<span>{NAME}</span></a>
<nav aria-label="Main"><ul>
{chr(10).join(out)}
</ul></nav>
<a class="star" href="{REPO}" title="Star {NAME} on GitHub">{STAR}<span class="w">Star</span><span class="n" data-stars="{SLUG}"></span></a>
<button class="toggle" type="button" aria-label="Dark theme" aria-pressed="false">{art.SUN}{art.MOON}</button>
</div>
</header>"""


def share(url: str, text: str) -> str:
    u, t = quote(url, safe=""), quote(text, safe="")
    links = [
        ("X", f"https://x.com/intent/tweet?text={t}&url={u}"),
        ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={u}"),
        ("Bluesky", f"https://bsky.app/intent/compose?text={t}%20{u}"),
        ("Hacker News", f"https://news.ycombinator.com/submitlink?u={u}&t={t}"),
        ("Reddit", f"https://www.reddit.com/submit?url={u}&title={t}"),
    ]
    a = "".join(
        f'<a href="{html.escape(h)}" target="_blank" rel="noopener noreferrer">{n}<span class="sr"> (opens in a new tab)</span></a>'
        for n, h in links)
    return (
        f'<aside class="share" aria-label="Share this page"><span class="lbl">Share</span>{a}'
        f'<button class="copylink" type="button" data-url="{url}">Copy link</button>'
        f'<button class="native" type="button" data-url="{url}">Share…</button>'
        f'<a class="star" href="{REPO}">{STAR}Star on GitHub<span class="n" data-stars="{SLUG}"></span></a></aside>'
    )


def footer() -> str:
    project = [
        ("Source on GitHub", REPO),
        ("README", BLOB + "README.md"),
        ("Runbook", BLOB + "RUNBOOK.md"),
        ("Install guide", BLOB + "docs/INSTALL.md"),
        ("Findings", BLOB + "docs/FINDINGS.md"),
        ("Roadmap", BLOB + "docs/ROADMAP.md"),
        ("Ethics (ADR-0001)", BLOB + "docs/adr/0001-sanctioned-techniques-not-piracy.md"),
    ]
    machine = [
        ("llms.txt", "llms.txt"),
        ("llms-full.txt", "llms-full.txt"),
        ("spudger.json", "spudger.json"),
        ("sitemap.xml", "sitemap.xml"),
    ]
    upstream = [
        ("Tizen", "https://www.tizen.org"),
        ("Samsung tizen-agent-skills", "https://github.com/Samsung/tizen-agent-skills"),
        ("Volumio", "https://volumio.com"),
    ]

    def col(title: str, links: list[tuple[str, str]]) -> str:
        lis = "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in links)
        return f"<div><h2>{title}</h2><ul>{lis}</ul></div>"

    return f"""<footer>
<div class="wrap">
{share(SITE, TITLE)}
<div class="cols">
<div class="me">
<a class="by big" href="{BRAND_URL}">{art.ryops("mark")}<span>ry-ops</span></a>
<p>I'm ry-ops. I pry my own hardware open with the maker's own tools, write down what I learn, and keep it in the open. More of my work is at <a href="{BRAND_URL}">ry-ops.dev</a>.</p>
<p>I generate this page from Spudger's README and docs on every push to <code>main</code>, so it can't drift from the repository.</p>
</div>
{col("Project", project)}
{col("Built on", upstream)}
{col("For machines", machine)}
</div>
<p class="legal">Spudger by <a href="{BRAND_URL}">ry-ops</a>. It uses only Samsung's sanctioned developer surface, on hardware I own, and condones no piracy or DRM circumvention (see <a href="{BLOB}docs/adr/0001-sanctioned-techniques-not-piracy.md">ADR-0001</a>). Fonts: Schibsted Grotesk, Source Serif 4 and JetBrains Mono (SIL Open Font License). Samsung, Tizen and QLED are trademarks of Samsung Electronics; Mac and macOS are trademarks of Apple Inc.; Volumio is a trademark of Volumio S.r.l. Spudger isn't affiliated with any of them.</p>
</div>
</footer>
</body>
</html>
"""


# --- Facts -------------------------------------------------------------------------------------

def facts() -> list[tuple[int, str]]:
    return S.facts()


OG_LABELS = ("tools", "findings", "shipped", "no-root powers")


def og_facts() -> list[tuple[int, str]]:
    return [(n, label) for (n, _), label in zip(facts(), OG_LABELS)]


def og_stamp() -> dict:
    return {"facts": [[n, label] for n, label in og_facts()]}


# --- Landing bands -----------------------------------------------------------------------------

def band(aid: str, q: str, n: int, run: str, body: str, *, alt: bool = False, extra: str = "") -> str:
    return (
        f'<section class="band{" alt" if alt else ""}" id="{aid}" aria-labelledby="{aid}-h">'
        f'<div class="wrap"><span class="run"><b>{n:03d}</b> / {html.escape(run)}</span>'
        f'<h2 id="{aid}-h">{html.escape(q)}</h2>{body}</div>{extra}</section>'
    )


def hero() -> str:
    stats = "".join(
        f'<li><b data-count="{n}">{n}</b><span>{html.escape(label)}</span></li>' for n, label in facts())
    lede = S.tagline()
    return f"""<section class="hero" aria-labelledby="top-h">
<div class="wrap">
<span class="run"><b>000</b> / Samsung {html.escape(S.model())} · Tizen {html.escape(S.tizen())}</span>
<h1 id="top-h">Pry your own TV open<em>.</em> With Samsung's own keys.</h1>
<p class="lede">{inline(" ".join(lede.split()))}</p>
<ul class="cta">
<li><a class="btn on" href="#start">{art.DOWN}Get started</a></li>
<li><a class="btn" href="{REPO}">{STAR}Star on GitHub<span class="n" data-stars="{SLUG}"></span></a></li>
<li><a class="btn ghost" href="#ethics">The ethics</a></li>
</ul>
<figure class="heroart scene" data-scene>
{art.hero(S.model())}
{art.hero(S.model(), narrow=True)}
<button class="motion" type="button" aria-pressed="false">Pause motion</button>
</figure>
<ul class="facts">{stats}</ul>
</div>
</section>"""


def what() -> str:
    aid, q = QUESTIONS["What this is"]
    cards = [
        ("sanctioned", "Sanctioned tools", "I use only what Samsung ships and documents: Developer Mode, `sdb`, Tizen Studio and Samsung-issued certificates."),
        ("own", "Hardware I own", "Everything here runs on a TV I bought, to make it mine. Nothing targets a device or account I don't own."),
        ("files", "Hard-won findings", "Each obstacle and its fix is written down — the access ceiling, the certificate wall, the sdb root cause — so another owner can reproduce it."),
        ("open", "Out in the open", "Tooling, runbooks and decisions live in the repo. Device-identifying values stay in a gitignored file and never get committed."),
    ]
    lis = "".join(
        f'<li style="--i:{k}"><span class="n">{k + 1:02d}</span>{art.icon(ic)}<h3>{t}</h3><p>{inline(d)}</p></li>'
        for k, (ic, t, d) in enumerate(cards))
    answer = ("Spudger is tooling, findings and runbooks for sideloading my own apps onto a Samsung QLED TV. "
              "The first payload is VolumioTV, a full-screen Volumio music front-end with TV-remote media controls, "
              f"running on a {S.model()} (Tizen {S.tizen()}). Everything uses tools Samsung ships and documents.")
    return band(aid, q, 1, "What this is",
                f'<p class="answer lede">{inline(answer)}</p><ul class="cards scene" data-scene="quiet">{lis}</ul>', alt=True)


def start() -> str:
    aid, q = QUESTIONS["Quick start"]
    steps = S.quickstart()
    lis = []
    for k, (headp, rest) in enumerate(steps):
        body = inline(headp) + (f" — {inline(rest)}" if rest else "")
        lis.append(f'<li><div><h3>Step {k + 1}</h3><p>{body}</p></div></li>')
    note = ("The real DUID, Wi-Fi MAC and LAN IPs never get committed: they live in a gitignored "
            "`device.local.env` you copy from the template.")
    return band(aid, q, 2, "Quick start",
                f'<p class="answer">I take four steps, from a bare Mac to a signed app on the TV.</p>'
                f'<ol class="steps">{"".join(lis)}</ol>'
                f'<div class="warn" role="note"><p>{inline(note)}</p></div>'
                f'<p class="aside">The long version, with every tool and path, is in <a href="{BLOB}docs/INSTALL.md">docs/INSTALL.md</a>.</p>')


def install_band() -> str:
    rows = [(k, inline(note)) for k, note in S.device_vars()]
    trows = "".join(f'<tr><th scope="row"><code>{html.escape(k)}</code></th><td>{note}</td></tr>' for k, note in rows)
    body = (
        '<p class="answer">The toolchain is Samsung\'s: Tizen Studio (the full GUI IDE, which the '
        'Certificate Manager needs), <code>sdb</code> and the <code>tizen</code> packaging CLI. I install the GUI '
        'installer once, then add the Samsung Certificate Extension.</p>'
        '<p>My device\'s own values stay out of the repo. I copy the template and fill in mine:</p>'
        + code_block("cp device.example.env device.local.env\ncp VolumioTV/config.example.js VolumioTV/config.js", "bash")
        + '<table class="tbl stack"><caption class="sr">device.local.env values</caption>'
          '<thead><tr><th scope="col">Key</th><th scope="col">What it holds</th></tr></thead>'
          f'<tbody>{trows}</tbody></table>'
    )
    return band("install", EXTRA["install"], 3, "Install", body, alt=True)


def connect_band() -> str:
    recipe = ("# close the IDE, then:\n"
              "pkill -9 -f 'sdb fork-server'\n"
              "sdb nodaemon server &\n"
              "sdb connect <ip>:26101   # Allow on the TV -> device")
    body = (
        '<div class="split"><div>'
        '<p class="answer">After a session gap, <code>sdb connect &lt;ip&gt;:26101</code> failed every time — but the '
        'TV was healthy the whole time. A raw CNXN frame (that\'s what <code>tools/probe.py</code> sends) came back '
        f'<em>authorized</em>, <code>device::{html.escape(S.model())}::0</code>.</p>'
        '<p>The fault was a local server-mode bug. The Tizen Studio IDE auto-starts <code>sdb</code> as '
        '<code>--only-detect-tizen</code>, and that server fails every connect. A plain <code>sdb nodaemon server</code> '
        'connects fine — but while the IDE is open it respawns the broken one and wins the race. So the fix, baked into '
        f'<a href="{BLOB}tools/connect.sh">tools/connect.sh</a>, is to close the IDE and run a plain server:</p>'
        + code_block(recipe, "bash") + '</div>'
        + f'<figure class="routeart scene" data-scene>{art.connect(S.model())}{art.connect(S.model(), narrow=True)}</figure></div>'
    )
    return band("connect", EXTRA["connect"], 4, "The sdb root cause", body)


def tools_band() -> str:
    aid, q = QUESTIONS["Tools"]
    ids = {"connect.sh": "tool-connect", "sideload.sh": "tool-sideload", "probe.py": "tool-probe"}
    items = []
    for t in S.tools():
        items.append(
            f'<li id="{ids[t["name"]]}"><h3><code>{html.escape(t["name"])}</code></h3>'
            f'<p>{inline(t["desc"])}.</p><p class="src"><a href="{BLOB}tools/{t["name"]}">Read the source</a></p></li>')
    return band(aid, q, 5, "Tools",
                '<p class="answer">Three small scripts carry the work: one to open the door, one to get the app on, '
                'and one to prove where the fault is.</p>'
                f'<ul class="reference">{"".join(items)}</ul>', alt=True)


def sideload_band() -> str:
    steps = S.final_mile()
    lis = []
    titles = {0: "Reconnect over sdb", 1: "Install the GUI IDE for the cert", 2: "Create the Samsung cert", 3: "Re-sign and install"}
    summ = {
        0: "Connect to the TV and Allow the popup, so it goes from offline to device.",
        1: "The Certificate Manager is an Eclipse plugin, so the full Tizen Studio IDE is required once.",
        2: "In Certificate Manager, make a Samsung profile: author cert (Samsung account), distributor cert bound to the DUID.",
        3: "Package and sign with the Samsung profile, then install the .wgt over sdb and launch it.",
    }
    for k, _ in enumerate(steps):
        lis.append(f'<li><div><h3>{html.escape(titles[k])}</h3><p>{inline(summ[k])}</p></div></li>')
    cmd = ("tizen package -t wgt -s SamsungTV -- VolumioTV\n"
           "sdb -s <ip>:26101 install VolumioTV/Volumio.wgt   # install completed")
    body = (
        '<p class="answer">A generic Tizen certificate is rejected, so the final mile is signing with a Samsung '
        'certificate bound to the TV\'s DUID, then installing over sdb. Four steps.</p>'
        f'<figure class="routeart scene" data-scene>{art.sideload(S.model())}{art.sideload(S.model(), narrow=True)}</figure>'
        f'<ol class="steps">{"".join(lis)}</ol>'
        + code_block(cmd, "bash")
        + f'<p class="aside">The whole dance, popup and all, is in <a href="{BLOB}RUNBOOK.md">RUNBOOK.md</a>.</p>'
    )
    return band("sideload", EXTRA["sideload"], 6, "The final mile", body)


def cert_band() -> str:
    body = (
        '<p class="answer">A generic Tizen certificate is rejected by the retail TV — '
        '<code>Invalid certificate chain … [118,-12]</code>. The set wants a <strong>Samsung</strong> author and '
        'distributor certificate, and the distributor part is bound to the TV\'s DUID.</p>'
        '<p>Creating one needs the full GUI IDE: Certificate Manager is an Eclipse plugin, so the CLI-only install '
        'can\'t make it. I read the DUID from the TV\'s own REST endpoint and feed it to the distributor cert:</p>'
        + code_block("curl -s http://<ip>:8001/api/v2/   # -> duid, wifiMac, model", "bash")
        + '<p>The author and distributor <code>.p12</code> files land under <code>~/SamsungCertificate/</code> and are '
          'gitignored — they never get committed.</p>'
    )
    return band("cert", EXTRA["cert"], 7, "Certificates", body, alt=True)


def ceiling_band() -> str:
    can = S.ceiling()["can"]
    body = (
        '<div class="split"><div>'
        '<p class="answer">On a retail set with no root I can install, launch and debug apps, do sandbox file I/O, '
        'and read device info over REST. Root, an arbitrary <code>sdb shell</code> and system-path file access stay '
        'locked — and Spudger stays inside that ceiling.</p>'
        '<p>The 2024 firmware also stopped network app-launch, which is why VolumioTV registers the TV\'s own media '
        'keys itself instead of being driven from the Mac.</p></div>'
        f'<figure class="routeart scene" data-scene>{art.ceiling(can)}{art.ceiling(can, narrow=True)}</figure></div>'
    )
    return band("ceiling", EXTRA["ceiling"], 8, "Access ceiling", body)


def roadmap_band() -> str:
    done = S.roadmap()["done"]
    lis = "".join(f'<li>{inline(plain(d).split(" (")[0].rstrip("."))}</li>' for d in done[:5])
    body = (
        '<p class="answer">Developer Mode, the certificate and a live VolumioTV are done. Next I harden the scripts '
        'and evaluate Samsung\'s own agent skills as a maintained backbone.</p>'
        f'<figure class="routeart scene" data-scene>{art.trail(done)}{art.trail(done, narrow=True)}</figure>'
        f'<h3 class="sub">Shipped</h3><ul class="ticks">{lis}</ul>'
        '<p>Root and boot-into-app are a clearly-labelled, owner-choice track, held behind ADR-0001 and never the '
        f'default. The non-goals are firm: <em>{html.escape(plain(S.roadmap()["nongoals"]))}</em></p>'
    )
    return band("roadmap", EXTRA["roadmap"], 9, "Roadmap", body, alt=True)


def ethics_band() -> str:
    do = ["Hardware I own", "Samsung's own developer tools", "Sideload my own software",
          "Findings documented openly", "Signing material kept local"]
    dont = ["No piracy", "No DRM circumvention", "No breaking into others' devices",
            "No credential or identity theft", "No redistributing Samsung's IP"]
    chips = lambda items, cls: "".join(f'<li class="{cls}">{html.escape(i)}</li>' for i in items)
    body = (
        f'<p class="answer">No. Samsung gave me the keys. <strong>{html.escape(S.ethos())}.</strong></p>'
        '<p>A spudger is a pry tool, and prying a consumer TV invites the question. The answer is written down in '
        f'<a href="{BLOB}docs/adr/0001-sanctioned-techniques-not-piracy.md">ADR-0001</a>, and every new capability is '
        'checked against it before it lands.</p>'
        '<div class="ethos"><div><h3 class="sub">What I do</h3>'
        f'<ul class="chips do">{chips(do, "do")}</ul></div>'
        '<div><h3 class="sub">What I don\'t</h3>'
        f'<ul class="chips dont">{chips(dont, "dont")}</ul></div></div>'
    )
    return band("ethics", EXTRA["ethics"], 10, "Ethics (ADR-0001)", body)


def layout_band() -> str:
    aid, q = QUESTIONS["Layout"]
    m = re.search(r"```\n(spudger/.*?)\n```", S.section("Layout"), re.S)
    S.need(m, "README Layout lost its tree block")
    body = (
        '<p class="answer">A short repo: the live app, three tools, the runbook and the docs that record what I '
        'learned. Device values and signing material stay out of it.</p>'
        + code_block(m.group(1))
    )
    return band(aid, q, 11, "Layout", body, alt=True)


def status_band() -> str:
    aid, q = QUESTIONS["Status"]
    lines = [re.sub(r"^[-*]\s*", "", ln).strip() for ln in S.section("Status").splitlines() if ln.strip().startswith(("-", "✅", "🔎", "⏭"))]
    S.need(lines, "README Status lost its list")
    lis = "".join(f"<li>{inline(ln)}</li>" for ln in lines)
    return band(aid, q, 12, "Status", f'<p class="answer">Where things stand today:</p><ul class="statuslist">{lis}</ul>')


def faq_band() -> str:
    items = []
    for k, (q, a) in enumerate(FAQ):
        items.append(
            f'<div class="qa" id="faq-{k + 1}"><h3 class="q">{inline(q)}</h3>'
            f'<div class="a">{inline(" ".join(a.split()))}</div></div>')
    return band("faq", EXTRA["faq"], 13, "FAQ", f'<div class="faq">{"".join(items)}</div>')


# --- JSON-LD -----------------------------------------------------------------------------------

def howtos() -> list[dict]:
    connect_steps = [
        ("Close the Tizen Studio IDE", "Close the IDE so it stops respawning sdb in --only-detect-tizen mode."),
        ("Kill stray sdb servers", "Run pkill -9 -f 'sdb fork-server'."),
        ("Start a plain sdb server", "Run sdb nodaemon server."),
        ("Connect and Allow", "Run sdb connect <ip>:26101 and press Allow on the TV; the state goes to device."),
    ]
    sideload_steps = [
        ("Reconnect over sdb", "Connect to the TV and Allow the popup so it shows as device."),
        ("Install the GUI IDE", "Install the full Tizen Studio IDE; the Certificate Manager needs it."),
        ("Create the Samsung certificate", "Make a Samsung profile with an author cert and a distributor cert bound to the DUID."),
        ("Re-sign and install", "Package and sign with the Samsung profile, then sdb install the .wgt and launch it."),
    ]

    out = []
    for hid, name, steps, anchor in (
        ("howto-connect", "Connect sdb to a Samsung Tizen TV", connect_steps, "connect"),
        ("howto-sideload", "Sign and sideload an app onto a Samsung Tizen TV", sideload_steps, "sideload"),
    ):
        node = {
            "@type": "HowTo", "@id": SITE + "#" + hid, "name": name,
            "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t, "url": SITE + "#" + anchor}
                     for i, (n, t) in enumerate(steps)],
        }
        out.append(node)
    return out


def graph() -> list[dict]:
    when = S.last_commit_date()
    nodes = [
        {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": NAME, "inLanguage": "en", "publisher": {"@id": ORG_ID}},
        ORG,
        {
            "@type": "WebPage", "@id": SITE + "#webpage", "url": SITE, "name": TITLE, "description": DESC,
            "isPartOf": {"@id": SITE + "#website"}, "about": {"@id": APP_ID}, "inLanguage": "en",
            "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "og.png", "width": 1200, "height": 630},
            "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Spudger", "item": SITE}]},
            "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".hero .lede", ".answer", ".faq .a"]},
            "mentions": [
                {"@type": "Thing", "name": "Samsung Tizen", "sameAs": "https://www.tizen.org"},
                {"@type": "Thing", "name": "sdb (Samsung Debug Bridge)", "sameAs": "https://docs.tizen.org"},
                {"@type": "SoftwareApplication", "name": "Volumio", "url": "https://volumio.com"},
                {"@type": "Thing", "name": "Model Context Protocol", "url": "https://modelcontextprotocol.io"},
            ],
            "dateModified": when, "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID},
        },
        {
            "@type": "SoftwareApplication", "@id": APP_ID, "name": NAME,
            "description": DESC, "applicationCategory": "DeveloperApplication",
            "operatingSystem": "macOS", "downloadUrl": REPO, "installUrl": SITE + "#start",
            "softwareRequirements": "A Mac with Tizen Studio, a Samsung account, and a Samsung Tizen TV in Developer Mode",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "license": "https://github.com/ry-ops/spudger", "isAccessibleForFree": True,
            "featureList": ["Connect sdb reliably", "Sign with a Samsung certificate", "Sideload and launch a Tizen web app", "Diagnose sdbd with a raw CNXN probe"],
            "image": SITE + "og.png", "url": SITE, "sameAs": [REPO],
            "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID},
        },
        {
            "@type": "SoftwareSourceCode", "@id": SITE + "#source", "name": NAME, "codeRepository": REPO,
            "programmingLanguage": ["Shell", "Python", "JavaScript"], "runtimePlatform": "macOS, Samsung Tizen 9",
            "targetProduct": {"@id": APP_ID}, "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID},
        },
        {
            "@type": "ItemList", "@id": SITE + "#tools", "name": "Spudger's tools",
            "numberOfItems": len(S.tools()),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": t["name"], "description": plain(t["desc"]),
                 "url": SITE + "#tool-" + t["name"].split(".")[0]}
                for i, t in enumerate(S.tools())],
        },
        {
            "@type": "FAQPage", "@id": SITE + "#faq",
            "mainEntity": [
                {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)},
                 "url": SITE + f"#faq-{k + 1}"}
                for k, (q, a) in enumerate(FAQ)],
        },
    ]
    nodes += howtos()
    return nodes


# --- Page --------------------------------------------------------------------------------------

def landing() -> str:
    return (
        head(title=TITLE, desc=DESC, url=SITE, depth=0, graph=graph())
        + header()
        + '<main id="main">'
        + hero() + what() + start() + install_band() + connect_band() + tools_band() + sideload_band()
        + cert_band() + ceiling_band() + roadmap_band() + ethics_band() + layout_band() + status_band() + faq_band()
        + "</main>" + footer()
    )


def page_404() -> str:
    page = (
        head(title="Page not found · Spudger", desc="This page isn't on the Spudger site.",
             url=SITE + "404.html", depth=0,
             graph=[{"@type": "WebPage", "@id": SITE + "404.html", "url": SITE + "404.html",
                     "name": "Page not found", "isPartOf": {"@id": SITE + "#website"}, "publisher": {"@id": ORG_ID}},
                    {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": NAME, "publisher": {"@id": ORG_ID}}, ORG],
             robots="noindex")
        + header()
        + '<main id="main"><section class="hero slim"><div class="wrap"><span class="run"><b>404</b> / Off the trail</span>'
          '<h1>No pry point here.</h1><p class="lede">The page you asked for isn\'t on this site. The trail starts back at the home page.</p>'
          f'<ul class="cta"><li><a class="btn on" href="{SITE}">Back to Spudger</a></li>'
          f'<li><a class="btn" href="{SITE}#faq">FAQ</a></li></ul></div></section></main>'
        + footer()
    )
    page = re.sub(r'(href|src)="(?!https?:|#)(?:\./)?([^"]*)"', lambda m: f'{m.group(1)}="{SITE}{m.group(2)}"', page)
    page = re.sub(r'(href|src)="#(?!main)([^"]+)"', lambda m: f'{m.group(1)}="{SITE}#{m.group(2)}"', page)
    return page.replace("url(fonts/", f"url({SITE}fonts/")


# --- Machine-readable files --------------------------------------------------------------------

def llms_txt() -> str:
    return "\n".join([
        f"# {NAME}", "",
        f"> {plain(S.tagline())}", "",
        f"Made by ry-ops ({BRAND_URL}). Target: Samsung {S.model()}, Tizen {S.tizen()}. Uses only Samsung's "
        "sanctioned developer tools. No piracy or DRM circumvention (see ADR-0001).", "",
        "## Pages", "",
        f"- [{NAME}]({SITE}): what it is, install, the sdb root-cause fix, the tools, signing and sideload, "
        "certificates, the access ceiling, roadmap, ethics, FAQ",
        f"- [Everything in one file]({SITE}llms-full.txt)",
        f"- [Spudger as JSON]({SITE}spudger.json)", "",
        "## Links", "",
        f"- [Source]({REPO})",
        f"- [README]({BLOB}README.md)",
        f"- [Runbook]({BLOB}RUNBOOK.md)",
        f"- [Install]({BLOB}docs/INSTALL.md)",
        f"- [Findings]({BLOB}docs/FINDINGS.md)",
        f"- [ADR-0001 (ethics)]({BLOB}docs/adr/0001-sanctioned-techniques-not-piracy.md)",
        f"- [ry-ops]({BRAND_URL})", "",
    ])


def llms_full() -> str:
    out = [llms_txt(), "", "## README", "", S.readme().strip(), "",
           "## RUNBOOK", "", S.runbook().strip(), "",
           "## FINDINGS", "", S.doc("FINDINGS.md").strip(), "",
           "## ROADMAP", "", S.doc("ROADMAP.md").strip(), "",
           "## FAQ", ""]
    out += [f"Q: {plain(q)}\nA: {plain(a)}\n" for q, a in FAQ]
    return "\n".join(out)


def spudger_json() -> str:
    data = {
        "name": NAME, "url": SITE, "source": REPO, "by": {"name": BRAND, "url": BRAND_URL},
        "target": {"model": S.model(), "tizen": int(S.tizen())},
        "summary": plain(S.tagline()),
        "tools": [{"name": t["name"], "does": plain(t["desc"])} for t in S.tools()],
        "findings": S.findings(),
        "access_ceiling": S.ceiling(),
        "roadmap_done": [plain(d).split(" (")[0].rstrip(".") for d in S.roadmap()["done"]],
        "ethics": {"decision": S.ethos(), "do": S.adr_lists()["do"], "dont": S.adr_lists()["dont"]},
        "device_env": [{"key": k, "note": plain(n)} for k, n in S.device_vars()],
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def manifest() -> str:
    return json.dumps({
        "name": "Spudger", "short_name": "Spudger", "description": DESC,
        "start_url": "./", "scope": "./", "display": "browser",
        "background_color": "#f2f0e9", "theme_color": "#f2f0e9",
        "icons": [{"src": "ry-ops.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }, indent=2) + "\n"


def sitemap() -> str:
    when = S.last_commit_date()
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f"<url><loc>{SITE}</loc><lastmod>{when}</lastmod></url></urlset>\n")


def favicon() -> str:
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 44 44">'
            '<style>g{stroke:#161514}@media (prefers-color-scheme:dark){g{stroke:#f2f0e9}}</style>'
            '<g fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M7 30 L26 23 l3 8 L10 38 z"/><path d="M27 20 l10 -5 l3 5 l-10 6 z"/>'
            '<path d="M7 30 q-2 6 1 9"/></g></svg>\n')


# --- Social card -------------------------------------------------------------------------------

def draw_og() -> None:
    svg = art.social_card(og_facts(), S.model()).encode()
    out = HERE / "og.png"
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run([rsvg, "-w", "1200", "-h", "630", "-o", str(out)], input=svg, check=True)
    else:
        import ctypes

        lib, cairo = ctypes.CDLL("librsvg-2.so.2"), ctypes.CDLL("libcairo.so.2")

        class Rect(ctypes.Structure):
            _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double), ("w", ctypes.c_double), ("h", ctypes.c_double)]

        lib.rsvg_handle_new_from_data.restype = ctypes.c_void_p
        lib.rsvg_handle_new_from_data.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p]
        lib.rsvg_handle_render_document.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(Rect), ctypes.c_void_p]
        cairo.cairo_image_surface_create.restype = ctypes.c_void_p
        cairo.cairo_create.restype = ctypes.c_void_p
        cairo.cairo_create.argtypes = [ctypes.c_void_p]
        cairo.cairo_surface_write_to_png.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        h = lib.rsvg_handle_new_from_data(svg, len(svg), None)
        assert h, "librsvg couldn't read the social card"
        surf = cairo.cairo_image_surface_create(0, 1200, 630)
        assert lib.rsvg_handle_render_document(h, cairo.cairo_create(surf), ctypes.byref(Rect(0, 0, 1200, 630)), None)
        assert cairo.cairo_surface_write_to_png(surf, str(out).encode()) == 0
    (HERE / "og.json").write_text(json.dumps(og_stamp()) + "\n")


# --- Build -------------------------------------------------------------------------------------

def build(out: Path) -> None:
    _, secs = S.sections(S.readme())
    unknown = [k for k in secs if k not in QUESTIONS]
    S.need(not unknown, f"README has sections the site doesn't show: {unknown} (add them to QUESTIONS in site/build.py)")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    files = {
        "index.html": landing(),
        "404.html": page_404(),
        "llms.txt": llms_txt(),
        "llms-full.txt": llms_full(),
        "spudger.json": spudger_json(),
        "site.webmanifest": manifest(),
        "sitemap.xml": sitemap(),
        "robots.txt": f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n",
        "favicon.svg": favicon(),
        ".nojekyll": "",
    }
    for name, text in files.items():
        (out / name).write_text(text)
    for name in ("site.js", "og.png", "ry-ops.png"):
        shutil.copy(HERE / name, out / name)
    shutil.copytree(HERE / "fonts", out / "fonts")


if __name__ == "__main__":
    if sys.argv[1:] == ["--og"]:
        draw_og()
        print("drew", HERE / "og.png")
    else:
        dest = Path(sys.argv[1]) if sys.argv[1:] else ROOT / "_site"
        build(dest)
        print("built", dest)
