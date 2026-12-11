# ry-ops project site playbook

How this site is built, and the bar every ry-ops project site on GitHub Pages has to clear.

m0n0's site was the first benchmark. proxmox-mcp-server, fortigate-mcp-server, unifi-mcp-server,
k3s-mcp-server and Cairn each raised the bar, and each wrote its additions into its own copy of
this file. Cairn merged the four MCP checklists into one; this file carries that whole checklist,
adds what Spudger raised, and is the benchmark for the next site. Copy it whole into the next repo
and add to it there; don't fork a shorter list.

Spudger is the first site for a plain docs-and-shell-tools repository: no app, no server, no
version, no changelog. Where a line below is about a changelog, a version, a product's shipped art
or a variant picker, this site says in its pull request why it doesn't apply rather than dropping
the line.

## How this site works

- `site/build.py` writes the whole site into one folder (`_site` by default) with the Python
  standard library and nothing else, on Python 3.11 or newer. `python3 site/build.py /tmp/site`.
- `site/source.py` reads the repository: the README's five sections, tables and steps; `RUNBOOK.md`;
  the docs under `docs/` (the findings log, the device ceiling, the first-mile and final-mile
  guides, and the ADR `0001-sanctioned-techniques-not-piracy.md`); the three tools under `tools/`;
  the device variables in `device.example.env`; and the last commit's date from git. If something
  it reads moves or is renamed, the build stops and names it instead of shipping a gap.
- `site/art.py` draws the page's SVG: five scenes — the hero (laptop → sdb link → the TV running
  Volumio), connect (a broken IDE path vs a plain `sdb connect`), sideload (the four-step
  package → sign → install → launch pipeline), ceiling (what you can do with no root vs what stays
  locked) and trail (the roadmap ridge). Each scene has a wide and a separate narrow (phone)
  drawing, telling a true story from the README and the docs, with no invented numbers.
- `site/style.css` is the shared ry-ops.dev stylesheet, inlined into each page; `site/spudger.css`
  is inlined after it and carries Spudger's copper accent, its layout classes, and the **scene
  stylesheet** (see "Added by Spudger"). `site/site.js` is the one deferred script: theme, scenes,
  the Pause control, per-scene Replay, copy buttons, the star count and the share sheet. Nothing
  needs it to read the page.
- `site/og.png` is the social card, a self-contained drawing with its own baked-in light palette
  (librsvg honours no CSS variables). It shows counts but no version. `python3 site/build.py --og`
  redraws it (with `rsvg-convert`, or librsvg through ctypes) and stamps `site/og.json`; the tests
  fail when the stamp no longer matches what the repository says. Both files are committed.
- `site/test_site.py` builds the site twice and checks it against the repository:
  `python3 -m unittest discover -s site -p "test_*.py"`.
- `site/render_stills.py` is a developer aid, not part of the build or the tests: where a session
  has no browser, it renders each scene to `site/stills/*.png` so the art can be checked. It
  flattens `light-dark()` and every `var()` to a light palette and rewrites named HTML entities as
  numeric, because librsvg honours neither CSS variables nor named entities — the live Pages site,
  which serves HTML, needs none of that.
- `.github/workflows/pages.yml` runs the tests and builds on pull requests (download the
  `github-pages` artifact to look) and builds and deploys on pushes to `main`.
- Look locally: `python3 site/build.py /tmp/site && python3 -m http.server -d /tmp/site`.

## Design rules (ry-ops.dev style)

- Palette: ivory, paper, clay, ink, stone, hairline rules, and one accent per project. Spudger's
  accent is copper (`#c15a24`, `#f0924e` in dark), with a darker ink shade for text and marks that
  passes WCAG AA in both themes. Dark mode follows the system; the header toggle overrides it and
  is remembered.
- Type: Schibsted Grotesk for text, Source Serif 4 for ledes and quotes, JetBrains Mono for labels
  and code, self-hosted with `font-display: swap` and the main face preloaded.
- Structure from m0n0: numbered runs (`000 / …`), 1px rules, one idea per band, alternating bands.
- Copy is first person singular. ry-ops is one person: "I", never "we", "our" or "us". See the
  authoring note under "Added by Spudger" for how this site handles docs that are written in "we".
- Family, not clone: each site keeps the ry-ops frame and draws its own world (proxmox's racks,
  k3s's hexagon pods, Cairn's kraft notebooks, Spudger's TV, sdb link and pry tool).

## Benchmark checklist

Each new site meets every line, or says in its pull request why a line doesn't apply.

**Brand**
- [ ] The ry-ops mark, copied unchanged from ry-ops.dev (`public/logo-black.svg` in
      fabric-forge/blog), in the header linking to https://ry-ops.dev, in the footer with
      "ry-ops", and on the social card with "ry-ops.dev". Drawn in `currentColor`.
- [ ] The mark is the favicon and (`ry-ops.png`, 512 px) the apple-touch icon and JSON-LD logo.
- [ ] ry-ops is the `Organization` in JSON-LD (`url` https://ry-ops.dev, `logo`, `sameAs`
      GitHub), and the author and publisher of the work, the source code and each page.
- [ ] llms.txt and llms-full.txt name ry-ops and link https://ry-ops.dev.
- [ ] Credit for upstream work (a fork's original author, a bundled font) and a trademark line
      when the project works with someone else's product (Spudger: Samsung, Tizen).

**GitHub stars and sharing**
- [ ] Live star count from `api.github.com/repos/OWNER/REPO`, fetched in the browser with no
      token, cached in localStorage for an hour, in a slot whose width is reserved so nothing
      moves when the number arrives. If the API is unreachable the count is hidden and the
      button still works. Without JavaScript the button shows no empty slot.
- [ ] A "Star on GitHub" button in the header, in the hero and in the share row.
- [ ] Share links as plain intent URLs, nothing loaded until clicked: X, LinkedIn, Bluesky,
      Hacker News, Reddit, Copy link, and the native share sheet where the browser has one.
      No third-party scripts, widgets or trackers anywhere.

**Motion and art**
- [ ] Original SVG art inline in the page, drawn with the page's CSS variables so it follows
      light and dark mode, telling a true story from the README (no invented features or numbers).
- [ ] Where the README or docs show a flow, the scene shows what that flow shows: its words, its
      names, its numbers (Spudger: the real `tizen package` / `sdb install` command line, the real
      model number on the TV).
- [ ] Where the product has its own art (covers, icons, stickers), use the product's own files,
      inlined from the source, not a redrawing. (Spudger has none to inline; see the divergence.)
- [ ] The art's default styles are its final frame: with `prefers-reduced-motion`, the pause
      control, no JavaScript, printing, or a still render (the social card), every outcome shows.
- [ ] A separate phone layout of every wide scene, not a scaled-down desktop one.
- [ ] Every story band with a picture or flow gets its own animated scene.
- [ ] Motion has a purpose, plays when its scene comes into view, and a visible "Pause motion"
      control stops all of it and is remembered.

**Answer engines (AEO)**
- [ ] Section headings are the questions people ask; the first paragraph under each answers it.
      Every README section maps to a question, and an unmapped one fails the build.
- [ ] One JSON-LD `@graph` per page with `@id`s that join up: WebSite, Organization, WebPage
      with BreadcrumbList, SoftwareApplication, SoftwareSourceCode, FAQPage and HowTo, plus
      CollectionPage with an ItemList on reference pages.
- [ ] Every FAQ answer, HowTo step and in-page `url` in the JSON-LD is visible on the page.
- [ ] FAQ answers are doc passages, word for word, and a test checks each one against the repo.
      Write the questions people ask; take the answers from the docs, so the FAQ can't promise
      more.
- [ ] Copy is taken from the repository's own sentences wherever it states a fact.
- [ ] `llms.txt` (short, with links), `llms-full.txt` (everything in one file) and a JSON export
      of the reference data.
- [ ] The WebPage names what it is about (`mentions`), which parts a voice assistant should read
      (`speakable`) and when it changed (`dateModified`); every step-by-step section in the
      docs becomes a HowTo.

**Search (SEO)**
- [ ] Unique title and description per page, the description 160 characters or fewer, canonical
      URL, `robots` meta, `theme-color` for light and dark, Open Graph and Twitter tags with a
      1200x630 PNG card and its alt text.
- [ ] `sitemap.xml` with every page and its `lastmod`, `robots.txt` pointing at it, `.nojekyll`,
      a `404.html` marked `noindex` whose links work from any path, and a `site.webmanifest`.
- [ ] Deep links: every section and every reference item has a stable `id`.

**Security**
- [ ] A Content-Security-Policy meta on every page: scripts only from the site plus the hash of
      the one inline theme script, `connect-src` only `api.github.com`, no objects, no frames, no
      forms. A test checks the hash matches the script.

**Quality**
- [ ] Generated from the repository, with a test that fails when the site and the repository
      disagree (summary, FAQ, steps, counts, tools, social card stamp, links, anchors, links into
      the repository).
- [ ] Reference pages carry the facts a reader needs to act, from the docs, and a test fails if
      one is missing.
- [ ] The build is reproducible: dates come from git, and a test builds twice and compares.
- [ ] Tests for: no third-party `src`, no iframes, page weight, one inline script, first-person
      copy, meta description length, no leftover Markdown, no placeholders.
- [ ] Accessible: skip link, landmarks, one `h1`, every SVG labelled (`role="img"` with a title
      and desc) or `aria-hidden`, visible focus, tables that stack on phones, nothing conveyed by
      colour alone, text contrast of at least 4.5:1 in both themes, checked by a test.
- [ ] Fast: no framework, CSS inlined, one small deferred script, self-hosted fonts, no external
      requests before first paint.
- [ ] Desktop and phone screenshots in the pull request. Where the session has no browser, say
      so, render the art's still frames instead, and point at the `github-pages` artifact.
- [ ] The Pages workflow runs the tests, builds on pull requests even before Pages is turned on
      (`configure-pages` runs only when deploying), and pins every action to a commit.

**Added by Cairn**
- [ ] Each scene moves once. It plays when it comes into view, then holds its final frame;
      nothing loops (a test fails on `repeatCount="indefinite"` or `infinite` in the CSS), and
      every SMIL animation waits with `begin="indefinite"` until the script starts it.
- [ ] Each moving scene has a Replay button, hidden when motion is off.
- [ ] Where the product has variants a reader would want to try, one object shows them all with
      the product's own data, and a picker switches it. (Spudger has no such variants; see the
      divergence.)
- [ ] No duplicate `id`s on any page, checked by a test; art drawn twice gets prefixed ids.
- [ ] A releases page from the changelog, with dates from git and an Atom `feed.xml`. (Spudger has
      no changelog and no version; see the divergence.)
- [ ] A print stylesheet: the bands print as a document, motion off, no controls.
- [ ] The test suite uses the standard library only and runs on every pull request.

**Added by Spudger**
- [ ] **Scene stylesheet.** The scenes are styled from one block in `site/spudger.css` scoped under
      `.art`, not with per-element inline fills. Real-world objects a reader must recognise (the TV,
      the laptop, a server) are drawn in fixed dark hex so a TV reads as a TV in both themes; only
      the accent marks, links and highlights use the theme variable. The still render exposed the
      failure this prevents: an element with no rule paints black on the live page, and a label
      filled with the page colour vanishes. A scene element with no rule is a bug to catch before
      shipping.
- [ ] **First-person over we-voiced docs.** Spudger's own docs are written in the first person
      plural ("we"). Ryan's rule is first person singular. So the site *authors* its band prose in
      "I"; the only verbatim doc quotes on the page are we-free passages (the FAQ answers and the
      ethos pull-quote) and code blocks. `llms-full.txt` keeps the raw docs verbatim as the machine
      source of truth, so it does contain "we"; a test (`test_copy_says_i`) forbids we/our/us in the
      authored HTML copy and leaves the raw-docs mirror alone. When the next docs repo is voiced in
      "we", do the same: author in "I", quote only we-free lines, mirror the raw docs untouched.
- [ ] **Offline still render.** `site/render_stills.py` renders each scene to a PNG for review
      where no browser is available, flattening `light-dark()`/`var()` and named entities for
      librsvg. It is not part of the build or the tests.

### Divergences (why some lines above don't apply)

- **No releases page, no `feed.xml`, no version anywhere.** The repo keeps no `CHANGELOG.md`, no
  `package.json` and no version file; it is docs and shell scripts, not a released artifact. A
  releases page would be empty and a version string would be invented. The roadmap scene and the
  Status band carry "what has shipped" instead, taken from the docs.
- **No product art to inline, no variant picker.** Spudger ships no SVG of its own (no app covers,
  no icons) and has no variants a reader would try on. Its world — the TV, the Volumio app, the sdb
  link, the pry tool — is original SVG drawn for the site, true to the README and the device.

## What each site added

**proxmox-mcp-server over m0n0**: the ry-ops mark and ry-ops.dev links, the live star count, Star
buttons and share links; a generated reference page with its own ItemList; HowTo and
BreadcrumbList data, `llms-full.txt` and a JSON export; light and dark mode with a remembered
toggle; inline SVG art with a designed still frame and a site-wide pause; a pull-request build
and a social card checked by tests.

**fortigate-mcp-server**: an animated diagram for every story band with its own phone layout; a
read-only preview on the tool map; four tool kinds on the reference page; MCP resources and
prompts listed from the code; `speakable`, `mentions` and a web manifest; `configure-pages` only
when deploying.

**unifi-mcp-server**: a Content-Security-Policy; README sentences as copy; fork credit and a
trademark line; a settings preview; each tool's HTTP call with a link to the vendor's docs; a
terminal replay parsed from the repository's recorded test; view transitions between pages; a
stdlib-only builder.

**k3s-mcp-server**: FAQ answers checked word for word against the README; reference facts a
reader needs to act; a reproducible build with dates from the last commit; its own identity
inside the family.

**Cairn**: the first site for an app rather than an MCP server — the product's own covers,
stickers and badges inlined from `src/` and recolored by the app's own rule; scenes taken from the
README's pictures; one-shot motion with a Replay button per scene; a paper picker; a releases page
and Atom feed from `CHANGELOG.md`; and tests for duplicate ids, text contrast in both themes,
looping motion, labelled SVG and resolving JSON-LD `url`s. Merged the four MCP playbooks into one.

**Spudger** (this site, the current benchmark):
- The first site for a plain docs-and-shell-tools repo: no app, no server, no version, no
  changelog. It shows what divergence that forces (no releases page or feed, a roadmap band
  instead) and keeps the rest of the checklist.
- A scene stylesheet: scenes styled from one `.art`-scoped block, real objects in fixed dark hex so
  a TV reads as a TV in both themes, accent marks on the theme variable. Catches the "unstyled
  element paints black" and "label vanishes into the page colour" bugs before shipping.
- First-person authoring over we-voiced docs: author in "I", quote only we-free doc passages
  verbatim, mirror the raw docs untouched in `llms-full.txt`, and a test keeps the authored copy
  singular.
- Scenes true to the device: the real `tizen package` / `sdb install` command line, the real model
  number on the TV, the "you can with no root vs locked without root" ceiling, and the roadmap
  ridge — all from the README, the findings log and the device ceiling doc.
- An offline still render (`render_stills.py`) for reviewing art where no browser is available.
