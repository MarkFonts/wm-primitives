#!/usr/bin/env python3
"""Assemble every wm-primitives visualisation into ONE page.

Each source page is a standalone document with its own <style>, its own ids and its own
@font-face. Concatenating them naively would (a) blow past the 16MB artifact ceiling,
since each embeds 1.9-3.9MB of base64 font, and (b) cross-contaminate: six pages that
all style `.card`, `body` and `*` would fight.

So: strip every @font-face and declare the faces ONCE at the top; then scope each page's
CSS to its own section id, rename its ids, and run its script against its own root.
"""
import pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
SD   = HERE / "pages"
DOCS = HERE.parent
PKG  = DOCS.parent          # the repo root, where fonts/ is


# ---------------------------------------------------------------- the house faces
# docs/fonts/ used to hold its own committed copy of Cal Sans, one directory from the
# fonts/ that `calbuild --bump` publishes into. Nothing kept the two in step, so the page
# that DOCUMENTS the house faces was serving 1.999 while fonts/ beside it held 2.000 --
# 27 days, and no way to notice, because a stale font renders perfectly.
#
# So the published face is copied here at build time instead. fonts/ is the source; this
# is a derivative of it, regenerated on every build, and it can no longer drift because
# nothing writes it by hand. See MarkFonts/wm-primitives#6.
#
# It stays TRACKED, unlike most build output: GitHub Pages serves the committed docs/
# directory, and the linked build points @font-face at fonts/CalSansVF.ttf relative to
# it. Ignoring the copy would publish a page with no font. Same deal as docs/index.html
# -- generated, and committed because that is what gets served.
#
# Only the faces `--bump` publishes are synced. CalSansSpecimen.ttf and PaperMono.woff2
# are the page's own, tracked here, and are not house faces -- copying fonts/ wholesale
# would be wrong in both directions.
SYNCED_FACES = ["CalSansVF.ttf", "MaterialSymbolsOutlined.woff2"]
# Not a face: the flat PQ swatch icon.css paints an active mark with. Synced for the same
# reason -- an inlined rule's url() resolves against the HTML, not against src/.

def sync_faces():
    import shutil
    (DOCS/"fonts").mkdir(parents=True, exist_ok=True)
    for name in SYNCED_FACES:
        src = PKG/"fonts"/name
        if not src.exists():
            raise SystemExit(f"build: {src} is missing -- docs/fonts/ is built from fonts/, "
                             f"which is what `calbuild --bump` publishes into.")
        dst = DOCS/"fonts"/name
        if dst.exists() and dst.read_bytes() == src.read_bytes():
            print(f"  face {name}: already current")
            continue
        shutil.copy2(src, dst)
        print(f"  face {name}: copied from fonts/")

sync_faces()

# The accent buttons' light (src/accentButton.css) is rendered AVIF (and, for the transparent HDR path, JPEG XL)
# in assets/accent/. The CSS says
# url('../assets/accent/x.avif'), which is right from src/ and wrong from the inlined page, so the
# page gets its own copy beside it (docs/assets/accent/, tracked, like docs/fonts/) and the linked
# build points at it; the bundled build carries each file as a data: URI (accent_urls below).
def sync_accent():
    import shutil
    dst = DOCS/"assets"/"accent"; dst.mkdir(parents=True, exist_ok=True)
    for f in sorted([*(PKG/"assets"/"accent").glob("*.avif"), *(PKG/"assets"/"accent").glob("*.jxl")]):
        if not (dst/f.name).exists() or (dst/f.name).read_bytes() != f.read_bytes():
            shutil.copy2(f, dst/f.name)
sync_accent()

def accent_urls(css):
    def sub(m):
        if "--linked" in sys.argv:
            return f"url('assets/accent/{m.group(1)}')"
        import base64
        mime = "image/jxl" if m.group(1).endswith(".jxl") else "image/avif"
        return f"url('data:{mime};base64," + base64.b64encode((PKG/"assets"/"accent"/m.group(1)).read_bytes()).decode() + "')"
    return re.sub(r"url\('\.\./assets/accent/([\w.-]+)'\)", sub, css)

# The Optical Size Proof is deliberately NOT here: it is a font-proofing instrument, not
# a page about the design system. (It also embeds CalSansUI.ttf rather than the full
# variable face, so it could not have shared this page's font anyway.)
SECTIONS = [
    # The grid rides inside Type, after the page and before the favicons: it is the type's
    # own measure -- the seven roles sit on the line, and the columns are what they are set
    # in -- and the poster's count is six laws, not seven (2026-10-02).
    ("type",    "Type",          [SD/"type-tokens.built.html", SD/"grid.html"],
                                 "7 roles, 3 inks, 6 signals, 24 columns, a 3px baseline"),
    # Circles is the corner law's exclusion list, not a law of its own: it rides
    # inside 02. 03 is the control interface.
    # The button (the primary and the secondary, chosen 2026-10-08) rides in here too, last:
    # it replaced the placeholder this section used to write after its parts.
    ("corners",  "The corner law",    [SD/"corner-law.html", SD/"circles.html", SD/"button-sets.html"],
                                       "superellipse(1.2), 2^k, and what opts out"),
    # The confirm rides inside Interface: it is how every control there answers a press
    # that worked (GESTURES.md §14).
    # The accent buttons ride last: two acid buttons, Download and the Try-bar chip, each in two looks.
    # The toast rides after the confirm (2026-11-08): its action is the confirm's first customer.
    ("controls", "Interface",         [SD/"controls.html", SD/"confirm.html", SD/"toast.html", SD/"accent-buttons.html"], "one dial, five ways; the confirm; the toast"),
    ("space",   "Space",         SD/"space.html",        "the pad scale, cap + alignment"),
    # Ramps ride INSIDE Color, as circles ride inside the corner law: a gradient is
    # colour under a curve, and the page has six laws, not seven. (2026-09-19; the branch
    # that built the ramps page had it as a section of its own.) Generated by
    # scripts/build-ramps.mjs from the engine, so no figure can go stale.
    ("color",  "Color",        [SD/"color-audit.html", SD/"ramps.html"],
                               "every declaration, audited; and the ramps"),
    # 06 is Motion (2026-10-08): the durations, the curve, and the two reasons to move. It is on
    # the line -- a page written for the shell, not a stage.
    ("motion",  "Motion",        SD/"motion.html",       "three durations, one curve"),
    # Who uses what is not a law: it is the evidence under Color, so it is the APPENDIX, after
    # 06, shut until pressed (APPENDIX below). The poster's count stays six laws.
    ("usage",   "Who uses what", SD/"color-usage.html",      "the usage map"),
]
# Sections that are appendices: marked "A", not numbered, and shut behind a Collapse.
APPENDIX = {"usage"}

# ---------------------------------------------------------------- the openers
# EVERY SECTION OPENS THE SAME WAY (Mark, 2026-10-08): the marker "0N . Name" in the title role
# -- the largest heading on the page, and the only heading in that role -- then ONE lede, then,
# where the section has one, its numbers. Under it there are two heading levels and no others:
# h2, the chapter (label caps, a 1px rule, in the rail), and h3, the sub-subject (the lede role,
# sentence case, never in the rail). Nothing display-sized is a heading; display lives in figures.
# A page's own h1 is not a fourth level: it is dropped where it repeats the section's name and
# becomes an h2 chapter where it names a part (build_section).
OPENERS = {
    "readme":   "The promise: every control works and renders the same, from one source.",
    "type":     "Seven roles, one signal each, and nothing differs from its neighbor in more than one way "
                "at a time. The prose and the chrome on this page are set in them; a figure drawn to scale says so.",
    "corners":  "One curve, superellipse(1.2), and a radius ladder of 2\u1d4f. The circles are the exceptions, "
                "listed so nothing else can claim to be one.",
    "controls": "One dial, drawn five ways, and the controls that grew around it. Each answers a press "
                "the same way: acknowledge, then confirm.",
    "space":    "A pad scale in steps, a cap so small radii never pinch, and alignment that falls out of "
                "the step rather than being set.",
    "color":    "Every declaration audited against the vocabulary, and the ramps, which are color under a curve.",
    "motion":   "Three durations, one curve, and two reasons to move: to acknowledge, or to confirm. "
                "Nothing on this page animates for any other reason.",
    # usage: its page's own lede, lifted out of the page (build_section)
}
# THE KICKER (proposal v2, 2026-10-09): one short line over the name, the title role in ink-3, so the
# opener is two consecutive title lines and the name is the one in full ink. Short enough never to wrap
# in four columns.
FLEURON = ('<div class="wm-fleuron" aria-hidden="true">'
           '<i class="fl-l"><span>&#9667;</span><span>&#9667;</span><span>&#10023;</span></i>'
           '<b class="fl-wm"><span>W</span><span>M</span></b>'
           '<i class="fl-r"><span>&#10023;</span><span>&#9657;</span><span>&#9657;</span></i></div>')
# the phone opener's section break (Mark's drawing, 2026-10-11): two chevrons and a star, W over M
# tightly leaded, a star and two chevrons, all Cal Sans at GEOM 100; the gap each side of the WM
# is an M. The glyphs hang together the way the colophon's do: the cursor pushes and scales the
# ones it passes (the letterbox's own numbers, see FLEURON_JS) and a seeded share of them breathes
# toward the signal. Real glyphs, not a letter grid: at 40px a grid of 5px glyphs has no silhouette.
KICKERS = {
    "readme":   "The promise",
    "type":     "Seven roles",
    "corners":  "One curve",
    "controls": "One dial",
    "space":    "A pad scale",
    "color":    "The audit",
    "motion":   "Three durations",
    "usage":    "",   # no kicker: the appendix's numeral is the WORD Appendix, supersized across the columns, and that is its kicker too (Mark, 2026-10-11)
}
# The opener's lede: ONE sentence written for the opener, not the page's own lede lifted up -- that
# one repeated the kicker's words ("One curve" over "One curve, superellipse(1.2), and...") and
# Mark asked for real ledes, not truncations (2026-10-11). American English, Oxford commas.
LEDES = {
    "readme":   "One dial, one switch, one set of tokens, built once and proven in every app before it counts as shipped.",
    "type":     "Seven sizes with their leadings, every one on the 3px line, and a sixth signal, geom, that only the face can give.",
    "corners":  "Every corner rounds the way Cal Sans is drawn, superellipse at 1.2 on a ladder of radii, and the true circles are counted so nothing else can pass for one.",
    "controls": "Five ways to draw the same dial, the icons that travel with it, and the chips, toggles, and zoom that share its grammar.",
    "space":    "Twelve steps of padding read off the live surface, a cap at the radius, and a rule for when a row may spend a step.",
    "color":    "Six hundred and ninety-two declarations, a hundred and eighty values, and the three ramps every one of them has to come from.",
    "motion":   "Three durations and one curve, so a change reads as the same gesture wherever it happens, and the confirm that proves a press landed.",
    "usage":    "Which app draws which control, read from the source, so a change knows every place it lands before it ships.",
}
# The numbers figure, for a section that has one: (value, caption, is-a-goal). Type's strip,
# which used to sit in the type page's header.
NUMBERS = {
    "type": [("44", "sizes before", False), ("7", "text roles", True),
             ("5", "poster steps", True), ("3", "inks, from four", True)],
}

# ---------------------------------------------------------------- css scoping
def split_rules(css):
    """Yield (prelude, body_or_None, end) for top-level constructs."""
    out, i, n = [], 0, len(css)
    while i < n:
        brace = css.find("{", i)
        if brace == -1:
            out.append((css[i:], None)); break
        prelude = css[i:brace]
        depth, j = 1, brace + 1
        while j < n and depth:
            if css[j] == "{": depth += 1
            elif css[j] == "}": depth -= 1
            j += 1
        out.append((prelude, css[brace+1:j-1]))
        i = j
    return out

# :root / html / body, optionally QUALIFIED (:root[data-theme="dark"], body.past-app,
# body[data-force="on"]). The qualifier is stamped on the real root element by a theme
# toggle or a script, so it has to stay there -- the scope is appended after it. Handling
# only :root[...] here was why body.past-app and body[data-force] shipped as descendant
# selectors that match nothing.
ROOTISH = re.compile(r'^(:root|html|body)(?![-\w])((?:[.#\[:][^\s>+~,]*)*)\s*(.*)$')

def scope_selector(sel, root):
    sel = sel.strip()
    if not sel:
        return sel
    # `&` is the scope itself. The controls page carries its state on the section
    # element (.vert, .touch), and every other form here produces a DESCENDANT --
    # `#s-controls .vert`, or `body.vert #s-controls` -- neither of which is
    # `#s-controls.vert`. Without this the state toggles compile to selectors that
    # match nothing, which is how a section can look right and do nothing.
    if sel.startswith("&"):
        return root + sel[1:]
    m = ROOTISH.match(sel)
    if m:
        name, qual, rest = m.group(1), m.group(2), m.group(3).strip()
        if qual:
            return f'{name}{qual} {root}' + (f' {rest}' if rest else '')
        return f'{root} {rest}' if rest else root
    return f'{root} {sel}'

# Props the PAGE themes. src/type.css declares a FALLBACK for one inside `@layer wm.type { :root
# {...} }` ("An app on the system overrides both"), and space.html / corner-law.html carry
# pasted copies. Rescoped onto a section or part, that :root lands ON the element, and a
# declaration on the element beats the value inherited from the page whatever its layer or
# specificity -- so the dark fallback froze --text-rgb at 232,232,232 inside the part, and
# every rgba(var(--text-rgb), a) in it (icons, button sets, ink levels) stayed light on the
# light ground. Layered :root rules lose it here; the section's own page CSS (or .wm-chrome)
# declares the themed value. Untouched: UNLAYERED bare :root rules, which are a page's own
# theme (controls.html's bare :root is its light default), qualified rules, and anything in
# an @media block.
PAGE_THEMED = ("--text-rgb",)
_THEMED_DECL = re.compile(r'(?<![\w-])(?:' + "|".join(re.escape(p) for p in PAGE_THEMED) + r')\s*:[^;{}]*;?')

def scope_css(css, root, depth=0, bare=False):
    parts = []
    for prelude, body in split_rules(css):
        if body is None:
            parts.append(prelude); continue
        p = prelude.strip()
        low = p.lower()
        if low.startswith("@keyframes") or low.startswith("@-webkit-keyframes") or low.startswith("@property"):
            parts.append(f"{p}{{{body}}}")           # keyframe steps and a registered property's descriptors are not selectors
        elif low.startswith("@font-face"):
            continue                                  # declared once, globally
        elif low.startswith("@"):
            parts.append(f"{p}{{{scope_css(body, root, depth+1, low.startswith('@layer') and (depth == 0 or bare))}}}")
        else:
            sels = ",".join(scope_selector(s, root) for s in p.split(",") if s.strip())
            m = [ROOTISH.match(x.strip()) for x in p.split(",") if x.strip()]
            if bare and any(x and not x.group(2) and not x.group(3).strip() for x in m):
                body = _THEMED_DECL.sub("", body)
            parts.append(f"{sels}{{{body}}}")
    return "".join(parts)

# Which primitives each section demonstrates. Their CSS is read from src/ at build time,
# so the published page and the shipped component cannot disagree -- the page was 73%
# hand-written copies of these rules, and every one was a place to drift.
PRIMITIVE_CSS = {
    # type.css FIRST: the controls read --type-ui-size / --type-micro-size and their
    # fallbacks are the page's inherited size, so without it every label renders at body
    # size and the rows grow to match -- which looks like touch sizing and is not.
    # chevron.css carries the stepper stroke and its rollover; without it the docs page
    # draws chevrons at the browser's default stroke-width of 1, thinner than anything
    # that ships, since the weight left the SVG attribute so it could answer :hover.
    "color": ("icon.css", "themeSwitch.css"),
    "controls": ("type.css", "motion.css", "chevron.css", "icon.css", "AxisSlider.css", "AxisTriplet.css", "chip.css", "dialHandle.css",
                 "themeSwitch.css", "zoomControl.css"),
}
# The same for scripts: a chapter that DEMONSTRATES a plain-script primitive runs the file
# from src/, inlined ahead of its own code, so the demo is the shipped thing.
PRIMITIVE_JS = {
    # zoomControl.js and themeStack.js are the SHELL's now (CHROME_JS below): the page's own zoom
    # uses them, and one copy mounts every control on the page, the chapter's demos included.
    # Two copies would each run a page-level + - 0 handler over their own controls.
    # confirm.js is the shell's too (CHROME_JS), for the same reason: one window.wmConfirm.
    "controls": ("dialHandle.js",),
}
# A part folded into a section (an extra source) names its primitives by file, and they are
# scoped to the part alone -- the grid's roles demo needs type.css's .t-* classes and the
# chip, and the type page beside it must not get them. grid.css and gridSnap.js are NOT
# here: the whole page is on the line, so the shell carries them once (GRID_CSS, GRID_JS
# below). A section-scoped copy of gridSnap.js would have its document queries rewritten
# to the section and snap nothing but the demo, and two snappers would fight over --snap.
PRIMITIVE_CSS_PART = {
    "grid.html": ("type.css", "chip.css"),
    "confirm.html": ("type.css", "motion.css", "button-sets.css", "chip.css", "icon.css"),
    "button-sets.html": ("type.css", "space.css", "icon.css", "themeSwitch.css", "button.css", "button-sets.css"),
    "accent-buttons.html": ("accentButton.css",),
    "toast.html": ("type.css", "motion.css", "icon.css", "button-sets.css", "toast.css"),
}

# ---------------------------------------------------------------- the line
# The page is on the grid (GRID.md): <main> is the .wm-lines root. What is on the line is the
# shell's own copy -- chapter openers, the README -- and the Grid part of Type, which is
# about it. Every other chapter is a STAGE, marked data-nosnap: it sets its own type, and
# putting it on the line means setting a --lh wherever it sets a size, chapter by chapter.
# Measured 2026-10-02 at 1440 / 800 / 390 with every chapter on, what each would need:
OFF_LINE = {
    # 210 leadings change; the GEOM chart is SVG <text>, which the snapper measures and
    # cannot move (91 blocks 2px off at 900); the favicon heads are line-height: normal
    # Type is not a whole-section stage: the Grid part rides inside it and is ON the line.
    # Its own page and the favicons are data-nosnap individually (build_section) -- the
    # .wrap itself, because `#s-type>.wrap` is a reset a wrapper div would break. Why the
    # page is a stage: 210 leadings change; the GEOM chart is SVG text the snapper cannot move.
    "space":    "the pad scale's page sets its own leadings (13 x 1.5); the step bars are a stage",
    # h1 and lede at line-height: normal (the grid would make them 24); notes at 1.4 / 1.5
    # of 12-13px, which are 16.8-19.5, off the unit
    "corners":  "the corner law and circles set their own leadings, off the unit",
    # 864 blocks of audit tables and the ramps' specimens (1.42, 1.34 -- they ARE the
    # demo); notes at 13.5 x 1.5 = 20.25
    "color":    "the audit is tables and the ramps are specimens",
    # 3,704 blocks of table. With every chapter on, a snapper pass measured 5,569 blocks and
    # took 1.7s, and it reruns whenever <main> changes size; with the stages skipped, 22ms
    "usage":    "the usage map is 3,700 table cells",
}
# A section whose OWN page is a stage while a part folded into it is on the line: the page's
# html is wrapped instead. Type does it on its .wrap, see above.
OFF_LINE_PART = {
    # Interface: its own page is a stage -- the h1 is 40px at normal (51.2), the grid would set
    # it solid at 24 and a wrap would collide; .card-note is 13 x 1.45 = 18.85; the dials are
    # components with their own rows -- and so is the WIP chapter under it (build_section). The
    # Confirm part between them is ON the line: it is the Grid part's try-it card, restated.
    "controls.html": "the dials and their notes set their own leadings; the h1 would collapse",
}

def asset_src(m):
    if "--linked" in sys.argv:
        return f'src="assets/{m.group(1)}"'
    import base64, mimetypes
    f = HERE.parent / "assets" / m.group(1)
    mime = mimetypes.guess_type(f.name)[0] or ("image/webp" if f.suffix == ".webp" else "application/octet-stream")
    return f'src="data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}"'

# ---------------------------------------------------------------- per section
def fill_icon_census(raw):
    """The Icons part of Interface: the used / ready / missing lists and the subset's size.
    docs/system/icons.json is written by scripts/gen-index.mjs from the subset font and the
    apps' sources; the size is read from the font here, so no number on the page is typed."""
    import importlib.util, json
    census = json.loads((HERE / "icons.json").read_text())
    try:
        spec = importlib.util.spec_from_file_location("lint_icons", PKG / "scripts" / "lint-icons.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        n = len(mod.shipped_names())
    except Exception:
        n = len(census["used"]) + len(census["ready"])      # fontTools missing: the census was cut from the same font
    assert "/*ICON_CENSUS*/null" in raw and "__SUBSET_N__" in raw
    return raw.replace("/*ICON_CENSUS*/null", json.dumps(census)).replace("__SUBSET_N__", str(n))


def build_section(sid, label, path, kicker):
    """`path` may be a list. Extra sources fold into the SAME section under a wrapper
    class -- corner-law and circles share fourteen class names (.bar, .grid, .tag,
    .zone-chip ...), so merging them at one scope would let the host page's rules
    reach into the guest's markup."""
    if isinstance(path, (list, tuple)):
        extras = list(path[1:]); path = path[0]
    else:
        extras = []
    raw = path.read_text(errors="replace")
    if path.name == "controls.html":
        raw = fill_icon_census(raw)
    raw = re.sub(r'@font-face\s*\{.*?\}', '', raw, flags=re.S)
    # A page may link the primitives' own stylesheets so it renders standalone. Those are
    # inlined below from src/ instead, so the link would be a second copy and a 404 in the
    # assembled page, where ../../src/ is outside docs/.
    raw = re.sub(r'<link[^>]+href="\.\./\.\./src/[^"]+"[^>]*>', '', raw)
    raw = re.sub(r'<script src="\.\./\.\./src/[^"]+"[^>]*></script>', '', raw)
    title = (re.search(r'<title>(.*?)</title>', raw, re.S) or [None, label])[1]

    css = "\n".join(re.findall(r'<style[^>]*>(.*?)</style>', raw, re.S))
    # The primitives a page DEMONSTRATES bring their own CSS, read from src/ so the page
    # cannot drift from what ships. The section styles the page; it does not style a
    # control. scope_css recurses into @layer, so wm.controls survives being scoped here.
    css = "".join((HERE.parent.parent / "src" / f).read_text()
                  for f in PRIMITIVE_CSS.get(sid, ())) + css
    # NOTE: this rewrite is belt-and-braces only. Every @font-face is stripped a few lines
    # down -- the whole point of this build is that the faces are declared ONCE at the top
    # rather than per page -- so icon.css's own Material Symbols face never survives the
    # inline. It is re-declared in the FONTS block instead, pointing at the copy
    # SYNCED_FACES puts in docs/fonts/. If that pairing is broken, every mark on the page
    # renders as its own name in words, which is the visible symptom to look for.
    css = css.replace("url('../fonts/", "url('fonts/").replace('url("../fonts/', 'url("fonts/')
    css = css.replace("url('../assets/", "url('assets/").replace('url("../assets/', 'url("assets/')
    # Strip CSS comments BEFORE scoping. split_rules() treats everything up to '{' as the
    # selector, so a comment sitting above a rule became part of its prelude -- and then
    # ':root' no longer compared equal to ':root', fell through to the descendant branch,
    # and shipped as '#s-x /*...*/ :root', which matches nothing. Every commented :root /
    # body / * rule silently lost its declarations; --radius-pill was one, which left
    # .zone-chip at border-radius 0 and therefore square, since corner-shape is a no-op
    # without a radius.
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    # SVG <style> is CDATA-wrapped. Those markers are legal in SVG and INVALID inside an
    # HTML <style>, so the CSS parser stops dead at '<![CDATA[' and silently drops every
    # rule after it -- which is how the GEOM map lost all its --g-* colors and painted
    # black while --radius, declared earlier, still resolved.
    css = css.replace('<![CDATA[', '').replace(']]>', '')
    js  = "".join(re.sub(r'^export ', '', (HERE.parent.parent / "src" / f).read_text(), flags=re.M) + "\n"
                  for f in PRIMITIVE_JS.get(sid, ())) \
        + "\n".join(re.findall(r'<script[^>]*>(.*?)</script>', raw, re.S))

    html = re.sub(r'<style[^>]*>.*?</style>', '', raw, flags=re.S)
    html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.S)
    html = re.sub(r'<title>.*?</title>', '', html, flags=re.S)
    html = re.sub(r'<!doctype[^>]*>', '', html, flags=re.I)
    html = re.sub(r'</?(html|head|body)[^>]*>', '', html, flags=re.I)
    # an image the page itself shows (the zoom control's morph, docs/assets/zoom-morph.svg): the same
    # rewrite as a part's, below
    html = re.sub(r'src="\.\./\.\./assets/([\w.-]+)"', asset_src, html)
    if path.name in OFF_LINE_PART:
        html = f'<div data-nosnap data-stage>{html}</div>'

    root = f"#s-{sid}"
    css = scope_css(css, root)

    for n, ex in enumerate(extras, 1):
        ex_raw = re.sub(r'@font-face\s*\{.*?\}', '', ex.read_text(errors="replace"), flags=re.S)
        ex_raw = re.sub(r'<link[^>]+href="\.\./\.\./src/[^"]+"[^>]*>', '', ex_raw)
        ex_raw = re.sub(r'<script src="\.\./\.\./src/[^"]+"[^>]*></script>', '', ex_raw)
        ex_css = "".join((HERE.parent.parent / "src" / f).read_text()
                         for f in PRIMITIVE_CSS_PART.get(ex.name, ())) \
               + "\n".join(re.findall(r'<style[^>]*>(.*?)</style>', ex_raw, re.S))
        ex_css = re.sub(r'/\*.*?\*/', '', ex_css, flags=re.S)
        ex_css = ex_css.replace('<![CDATA[', '').replace(']]>', '')
        ex_css = accent_urls(ex_css)
        ex_js  = "\n".join(re.findall(r'<script[^>]*>(.*?)</script>', ex_raw, re.S))
        ex_html = re.sub(r'<style[^>]*>.*?</style>', '', ex_raw, flags=re.S)
        ex_html = re.sub(r'<script[^>]*>.*?</script>', '', ex_html, flags=re.S)
        ex_html = re.sub(r'<title>.*?</title>', '', ex_html, flags=re.S)
        ex_html = re.sub(r'<!doctype[^>]*>', '', ex_html, flags=re.I)
        ex_html = re.sub(r'</?(html|head|body)[^>]*>', '', ex_html, flags=re.I)
        # an image a part shows (the Grid part's macOS screenshot): ../../assets/ from
        # docs/system/pages/, assets/ from the linked page in docs/; the bundled artifact has no
        # docs/ beside it, so it carries the file as a data: URI.
        ex_html = re.sub(r'src="\.\./\.\./assets/([\w.-]+)"', asset_src, ex_html)
        part = f"part-{n}"
        css += scope_css(ex_css, f"{root} .{part}")
        html += f'<div class="{part}">{ex_html}</div>'
        js  += "\n" + ex_js


    # A PAGE'S H1 IS NOT A HEADING LEVEL HERE. The section's marker is the opener; a page h1
    # that repeats it ("The corner law" under "02 . The corner law") goes, and one that names a
    # part ("Ramps" inside Color, "Five ways to draw one dial" inside Interface) is a chapter.
    def page_h1(m):
        text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1))).strip()
        return '' if text.lower() == label.lower() else f'<h2>{m.group(1)}</h2>'
    html = re.sub(r'<h1[^>]*>(.*?)</h1>', page_h1, html, flags=re.S)
    lede = OPENERS.get(sid, "")
    if not lede:
        # the appendix keeps its page's own lede, as its opener's
        m = re.search(r'<p class="lede">(.*?)</p>', html, re.S)
        assert m, f"build: {sid} has no opener lede and no page lede to lift"
        lede = re.sub(r'\s+', ' ', m.group(1)).strip()
        html = html[:m.start()] + html[m.end():]

    if sid == "type":
        # the page and the favicons are stages; the Grid part between them is on the line
        assert html.count('<div class="wrap"') == 1
        html = html.replace('<div class="wrap"', '<div class="wrap" data-nosnap data-stage', 1)
        html += '<div data-nosnap data-stage>' + favicons_html() + '</div>'

        css += scope_css(FAV_CSS, root)

    if sid == "controls":
        html += '<div data-nosnap data-stage>' + wip_html() + '</div>'   # a stage, like the chapter's own page
        css += scope_css(WIP_CSS, root)

    # ids are document-global: prefix them, and every reference to them.
    ids = set(re.findall(r'\bid="([^"]+)"', html))
    for old in sorted(ids, key=len, reverse=True):
        new = f"{sid}-{old}"
        html = html.replace(f'id="{old}"', f'id="{new}"')
        html = html.replace(f'href="#{old}"', f'href="#{new}"')
        html = html.replace(f'for="{old}"', f'for="{new}"')
        js = js.replace(f"'{old}'", f"'{new}'").replace(f'"{old}"', f'"{new}"')
        css = css.replace(f"#{old}", f"#{new}")

    # Commented-out markup is parked, not published: it does not render, and it must not
    # reach the rail either, which the h2 scan below would otherwise do.
    html = re.sub(r'<!--.*?-->', '', html, flags=re.S)

    # Chapters: every h2 the page already writes becomes an anchor in the floating
    # outline. Ids are assigned here so the outline and the document cannot drift apart.
    chapters = []
    def tag_h2(m):
        # These headings carry a right-aligned note in a nested span ("THE 5 PILLS" +
        # "999px in situ - k comes from the toggle"). Flattening the whole element glued
        # the two together, so take only the heading's own leading text.
        inner = m.group(2)
        lead = inner.split("<")[0]
        text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', lead)).strip()
        if not text:
            text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', inner)).strip()
        if len(text) > 38:
            text = text[:37].rstrip(" ,.;:-") + "…"
        if not text:
            return m.group(0)
        cid = f"{sid}-c{len(chapters)+1}"
        chapters.append((cid, text))
        return f'<h2 id="{cid}"{heading_class(m.group(1), "wm-h2")}>{m.group(2)}</h2>'
    html = re.sub(r'<h2([^>]*)>(.*?)</h2>', tag_h2, html, flags=re.S)
    # AN H3 OVER ONE PARAGRAPH IS A RUN-IN (2026-10-09): the sub-subject that heads a single paragraph and
    # then yields to the next heading names that paragraph, so it hangs as its label instead.
    html = re.sub(r'<h3[^>]*>(.*?)</h3>\s*<p>(?=(?:(?!<h[23]\b|<p\b).)*?<h[23]\b)',
                  lambda m: f'<p><b>{RUN_IN_LABELS.get(m.group(1), m.group(1))}</b> ', html, flags=re.S)
    html = re.sub(r'<h3([^>]*)>(.*?)</h3>', tag_h3, html, flags=re.S)
    # THE RUN-IN (2026-10-09): a paragraph's first words in bold hang in the column before the text, in the
    # label role, right-aligned to the column's edge -- the hang column's signal, position, and no ink or
    # weight inside the paragraph. The trailing full stop goes with the words out of the sentence.
    def run_in(m):
        words = re.sub(r'[.:]\s*$', '', m.group(2).strip())
        # the hang column holds a label, not a sentence: past ~20 characters the words wrap into a
        # stack that clips at the pan's edge, so a long bold opener stays as the page wrote it
        n = len(re.sub(r'<[^>]+>', '', words))
        if n > 20 or n < 2:      # and a single letter is a key cap (the grid's G and L), not a name
            return m.group(0)
        return f'<p{heading_class(m.group(1), "wm-run")}><b class="wm-hang">{words}</b>'
    html = re.sub(r'<p([^>]*)>\s*<b>(.*?)</b>\s*', run_in, html, flags=re.S)

    # each script gets its own scope, and its document queries are rebound to the section
    if js.strip():
        js = js.replace("document.querySelectorAll", "ROOT.querySelectorAll")
        js = js.replace("document.querySelector", "ROOT.querySelector")
        # a standalone page toggles state on <body>; inside the document that is the
        # section, and it has to agree with the `&.vert` selectors above.
        js = js.replace("document.body.classList", "ROOT.classList")
        js = js.replace("document.body.dataset", "ROOT.dataset")
        js = f"(function(){{var ROOT=document.getElementById('s-{sid}');if(!ROOT)return;\n{js}\n}})();"

    # The artifact wrapper supplies the <head>, and it carries no <meta charset>, so a
    # charset-less response decodes raw UTF-8 as windows-1252 ("ReCal only a<euro>" for an
    # em dash). Escape every non-ASCII character -- but PER CONTEXT, because the three
    # languages spell escapes differently and an HTML entity inside a CSS content: string
    # would render literally as "&#8212;".
    html  = "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in html)
    title = "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in title)
    css  = "".join(c if ord(c) < 128 else f"\\{ord(c):04X} " for c in css)
    js   = "".join(c if ord(c) < 128 else f"\\u{ord(c):04X}" for c in js)

    chapters = [(cid, "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in txt))
                for cid, txt in chapters]

    lede = "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in lede)
    return dict(sid=sid, label=label, title=title, kicker=kicker,
                css=css, html=html, js=js, chapters=chapters, lede=lede)


# An h3 demoted to a run-in hangs as a label, and a label is a word or two: these are the rewrites.
RUN_IN_LABELS = {
    "Instant, fast, medium": "Three steps",
    "Transform, opacity, clip only": "No reflow",
}

# THE TWO HEADING LEVELS, as classes the shell styles (SHELL, "the openers"). Every h2 is a
# chapter, whatever class its page gave it -- the shell rule outranks the page's own -- except
# the favicons' old override, which goes. An h3 is a sub-subject unless it is a figure's words:
# the try-it cards' display lines and the dial demos' specimen.
FIGURE_H3 = re.compile(r'-tc-big\b')
def heading_class(attrs, cls):
    attrs = re.sub(r'\s*class="fav-h"', '', attrs)
    if 'class="' in attrs:
        return re.sub(r'class="([^"]*)"', lambda c: f'class="{cls} {c.group(1)}"', attrs, count=1)
    return f'{attrs} class="{cls}"'

def tag_h3(m):
    text = re.sub(r'<[^>]+>', '', m.group(2)).strip()
    if FIGURE_H3.search(m.group(1)) or text == "Hamburgefonstiv":
        return m.group(0)
    return f'<h3{heading_class(m.group(1), "wm-h3")}>{m.group(2)}</h3>'


GEOM_TOKENS = """<style>
:root{
  /* the GEOM chart's palette. The axis hues are the DISPLAY-P3 colour in OKLCH, so a
     wide-gamut screen gets the chroma each was picked at and sRGB gamut-maps back.
     They hold across both themes; only the twelve neutrals move. */
  --g-a11y:#ff6b35; --g-a11y:oklch(71.85% 0.2279 37.82);
  --g-base:#00a0ff; --g-base:oklch(68.25% 0.2027 239.51);
  --g-geo:#00c700; --g-geo:oklch(70.40% 0.3056 145.66);
  --g-bg:#f8f8f8; --g-bg:oklch(97.91% 0 0);
  --g-fg:#242424; --g-fg:oklch(26.03% 0 0);
  --g-fg2:#454545; --g-fg2:oklch(39.04% 0 0);
  --g-dim:#a1a1a1; --g-dim:oklch(70.90% 0 0);
  --g-rule:#e0e0e0; --g-rule:oklch(90.67% 0 0);
  --g-grid:#dcdcdc; --g-grid:oklch(89.45% 0 0);
  --g-tick:#d4d4d4; --g-tick:oklch(86.99% 0 0);
  --g-vgrid:#e8e8e8; --g-vgrid:oklch(93.10% 0 0);
  --g-hatch:#a1a1a1; --g-hatch:oklch(70.90% 0 0);
  --g-surface:#ffffff; --g-surface:oklch(100.00% 0 0);
  --g-onfg:#ffffff; --g-onfg:oklch(100.00% 0 0);
  --g-ui:#242424; --g-ui:oklch(26.03% 0 0);
  /* A wash is a MIX toward the ground -- the ground moves with the theme, so the wash
     has to know it. An ink level is alpha ON the colour. Neither is an opacity
     attribute: those composite against whatever is behind and keep the value out of
     the palette. 113 of them come off the chart on the way through the build. */
  --g-a11y-wash:color-mix(in oklab,var(--g-a11y),var(--g-bg) 93%);
  --g-base-wash:color-mix(in oklab,var(--g-base),var(--g-bg) 93%);
  --g-geo-wash: color-mix(in oklab,var(--g-geo), var(--g-bg) 93%);
  --g-ui-wash:  color-mix(in oklab,var(--g-ui),  var(--g-bg) 93%);
  --g-fg-wash:  color-mix(in oklab,var(--g-fg),  var(--g-bg) 93%);
  --g-a11y-45:oklch(from var(--g-a11y) l c h/.45); --g-a11y-85:oklch(from var(--g-a11y) l c h/.85);
  --g-base-45:oklch(from var(--g-base) l c h/.45); --g-base-85:oklch(from var(--g-base) l c h/.85);
  --g-geo-45: oklch(from var(--g-geo)  l c h/.45); --g-geo-85: oklch(from var(--g-geo)  l c h/.85);
  --g-ui-45:  oklch(from var(--g-ui)   l c h/.45); --g-ui-85:  oklch(from var(--g-ui)   l c h/.85);
  --g-grid-30:oklch(from var(--g-grid) l c h/.30);
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --g-bg:#151515; --g-bg:oklch(19.57% 0 0);
  --g-fg:#e6edf3; --g-fg:oklch(94.25% 0.0111 243.66);
  --g-fg2:#b8c0c8; --g-fg2:oklch(80.40% 0.0144 248.01);
  --g-dim:#6e7681; --g-dim:oklch(56.29% 0.0196 256.33);
  --g-rule:#2c3138; --g-rule:oklch(31.12% 0.0144 256.78);
  --g-grid:#262b31; --g-grid:oklch(28.66% 0.0131 253.03);
  --g-tick:#30363d; --g-tick:oklch(33.00% 0.0149 252.31);
  --g-vgrid:#22272d; --g-vgrid:oklch(27.03% 0.0133 253.05);
  --g-hatch:#7d8590; --g-hatch:oklch(61.37% 0.0191 256.32);
  --g-surface:#0d1117; --g-surface:oklch(17.63% 0.0140 258.36);
  --g-onfg:#151515; --g-onfg:oklch(19.57% 0 0);
  --g-ui:#e6edf3; --g-ui:oklch(94.25% 0.0111 243.66);
}}
:root[data-theme="dark"]{
  --g-bg:#151515; --g-bg:oklch(19.57% 0 0);
  --g-fg:#e6edf3; --g-fg:oklch(94.25% 0.0111 243.66);
  --g-fg2:#b8c0c8; --g-fg2:oklch(80.40% 0.0144 248.01);
  --g-dim:#6e7681; --g-dim:oklch(56.29% 0.0196 256.33);
  --g-rule:#2c3138; --g-rule:oklch(31.12% 0.0144 256.78);
  --g-grid:#262b31; --g-grid:oklch(28.66% 0.0131 253.03);
  --g-tick:#30363d; --g-tick:oklch(33.00% 0.0149 252.31);
  --g-vgrid:#22272d; --g-vgrid:oklch(27.03% 0.0133 253.05);
  --g-hatch:#7d8590; --g-hatch:oklch(61.37% 0.0191 256.32);
  --g-surface:#0d1117; --g-surface:oklch(17.63% 0.0140 258.36);
  --g-onfg:#151515; --g-onfg:oklch(19.57% 0 0);
  --g-ui:#e6edf3; --g-ui:oklch(94.25% 0.0111 243.66);
}
:root[data-theme="light"]{
  --g-bg:#f8f8f8; --g-bg:oklch(97.91% 0 0);
  --g-fg:#242424; --g-fg:oklch(26.03% 0 0);
  --g-fg2:#454545; --g-fg2:oklch(39.04% 0 0);
  --g-dim:#a1a1a1; --g-dim:oklch(70.90% 0 0);
  --g-rule:#e0e0e0; --g-rule:oklch(90.67% 0 0);
  --g-grid:#dcdcdc; --g-grid:oklch(89.45% 0 0);
  --g-tick:#d4d4d4; --g-tick:oklch(86.99% 0 0);
  --g-vgrid:#e8e8e8; --g-vgrid:oklch(93.10% 0 0);
  --g-hatch:#a1a1a1; --g-hatch:oklch(70.90% 0 0);
  --g-surface:#ffffff; --g-surface:oklch(100.00% 0 0);
  --g-onfg:#ffffff; --g-onfg:oklch(100.00% 0 0);
  --g-ui:#242424; --g-ui:oklch(26.03% 0 0);
}
.mono{font-family:"Face",system-ui,sans-serif;font-variation-settings:"GEOM" 0;font-feature-settings:"tnum" 1,"zero" 1}
</style>
"""

def build_type_page():
    """type-tokens.html is a template: __FACE__/__SPEC__ are font URLs and __GEOMSVG__ is
    the GEOM axis map. Fonts are referenced, not embedded -- the assembler strips every
    @font-face anyway and declares the faces once for the whole document."""
    tpl = (SD/"type-tokens.html").read_text()
    svg = (SD/"geom-themed.svg").read_text()
    svg = svg[svg.index("<svg"):]
    svg = re.sub(r"@font-face\s*\{.*?\}", "", svg, flags=re.S)
    svg = svg.replace("font-family:'CalSansVF', sans-serif;", 'font-family:"Face", sans-serif;')
    svg = svg.replace("font-family: 'CalSansVF', sans-serif;", 'font-family: "Face", sans-serif;')
    # The svgshow build is 1920x1650 and carries its own light-only token block under
    # names that collide with :root -- --bg, --fg, --surface. Strip it, rename to --g-*,
    # and emit BOTH themes from GEOM_TOKENS instead of shipping a second file.
    svg = svg.replace('viewBox="0 0 1920 1650" width="1920" height="1650"',
                      'viewBox="0 0 1920 1650" preserveAspectRatio="xMidYMid meet"')
    svg = re.sub(r'<style>svg\{.*?\}</style>\s*', '', svg, flags=re.S)
    for t in ("bg","fg2","fg","dim","rule","grid","tick","vgrid","hatch","surface",
              "onfg","a11y","ui","base","geo"):
        svg = svg.replace(f"var(--{t})", f"var(--g-{t})")
    svg = svg.replace('id="card"','id="geom-card"').replace('url(#card)','url(#geom-card)')
    # The chart's lettering is the Face at GEOM 0, as every code pill in the section is; its labels
    # read as words (no OpenType tags, no flags), and the UI pad is 16-34, which is src/type.ts's.
    svg = re.sub(r"\.mono \{ font-family:'PaperMono'[^}]*\}",
                 '.mono { font-family:"Face", sans-serif; font-variation-settings:"GEOM" 0; font-feature-settings:"tnum" 1,"zero" 1; }', svg)
    for old, new in (
        ("CAL SANS v2.000 · GEOM AXIS · 4 LANDINGS / 3 TRANSITIONS · UI=DEFAULT", "CAL SANS · THE GEOM AXIS · FOUR LANDINGS, THREE TRANSITIONS"),
        ("15 GROUPS · rclt · 6 AXES (+ital)", "15 GROUPS OF GLYPHS"),
        ("15–34  UI", "16–34  UI"),
        ('<rect x="401.6" y="220" width="308.56000000000006" height="1376" fill="var(--g-ui)" opacity="0.07"/>',
         '<rect x="417.84" y="220" width="292.32" height="1376" fill="var(--g-ui)" opacity="0.07"/>'),
        ('<text class="mono" x="401.6" y="210" font-size="22" fill="var(--g-ui)" text-anchor="start"',
         '<text class="mono" x="417.84" y="210" font-size="22" fill="var(--g-ui)" text-anchor="start"'),
        ('<rect x="401.6" y="236" width="308.56000000000006" height="8" fill="var(--g-ui)" opacity="0.85" rx="1"/>',
         '<rect x="417.84" y="236" width="292.32" height="8" fill="var(--g-ui)" opacity="0.85" rx="1"/>'),
        ('<rect x="320.4" y="236" width="81.20000000000005" height="8" fill="url(#hatch)"/>',
         '<rect x="320.4" y="236" width="97.44" height="8" fill="url(#hatch)"/>'),
        ('<line x1="401.6" y1="244" x2="401.6" y2="252" stroke="var(--g-ui)" stroke-width="1.5"/>',
         '<line x1="417.84" y1="244" x2="417.84" y2="252" stroke="var(--g-ui)" stroke-width="1.5"/>'),
        ('<text class="mono" x="401.6" y="270" font-size="22" fill="var(--g-ui)" text-anchor="middle">15</text>',
         '<text class="mono" x="417.84" y="270" font-size="22" fill="var(--g-ui)" text-anchor="middle">16</text>'),
    ):
        assert svg.count(old) == 1, old
        svg = svg.replace(old, new)
    svg = svg.replace('id="hatch"','id="geom-hatch"').replace('url(#hatch)','url(#geom-hatch)')
    for t in ("a11y","base","geo","ui","fg"):
        svg = re.sub(r'(fill|stroke)="var\(--g-%s\)"([^/>]*?)\s*opacity="0\.07"'%t,
                     r'\1="var(--g-%s-wash)"\2'%t, svg)
    for t in ("a11y","base","geo","ui"):
        for a in ("45","85"):
            svg = re.sub(r'(fill|stroke)="var\(--g-%s\)"([^/>]*?)\s*opacity="0\.%s"'%(t,a),
                         r'\1="var(--g-%s-%s)"\2'%(t,a), svg)
    svg = re.sub(r'(fill|stroke)="var\(--g-grid\)"([^/>]*?)\s*opacity="0\.3"',
                 r'\1="var(--g-grid-30)"\2', svg)
    svg = re.sub(r'\s*opacity="1\.0"', '', svg)
    svg = GEOM_TOKENS + svg
    out = (tpl.replace("__FACE__", "../fonts/CalSansVF.ttf")
              .replace("__SPEC__", "../fonts/CalSansSpecimen.ttf")
              .replace("__GEOMSVG__", svg))
    assert not re.search(r"__[A-Z]+__", out), "unsubstituted placeholder"
    (SD/"type-tokens.built.html").write_text(out)

def six_outline():
    """The hero's 6, straight out of the Face at GEOM 100 -- real contours, not a
    drawing of them. Quadratic TT is compiled form; Qu2Cu gives back the cubic
    shape of the source drawing, which is what handles should feel like."""
    import json
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.pens.qu2cuPen import Qu2CuPen
    f = TTFont(DOCS/"fonts"/"CalSansVF.ttf")
    gname = f.getBestCmap()[ord("6")]
    loc = {a.axisTag: a.defaultValue for a in f["fvar"].axes} if "fvar" in f else {}
    if "GEOM" in loc: loc["GEOM"] = 100
    gs = f.getGlyphSet(location=loc or None)
    rec = RecordingPen()
    gs[gname].draw(Qu2CuPen(rec, max_err=2.0, all_cubic=True))
    cmds, xs, ys = [], [], []
    for op, pts in rec.value:
        pts = [(round(x), round(-y)) for x, y in pts]   # y-flip once, here
        for x, y in pts: xs.append(x); ys.append(y)
        if op == "moveTo":  cmds.append(["M", *pts[0]])
        elif op == "lineTo": cmds.append(["L", *pts[0]])
        elif op == "curveTo": cmds.append(["C", *pts[0], *pts[1], *pts[2]])
        elif op == "closePath": cmds.append(["Z"])
        else: raise ValueError(f"unexpected op {op} in six outline")
    m = 70
    vb = f"{min(xs)-m} {min(ys)-m} {max(xs)-min(xs)+2*m} {max(ys)-min(ys)+2*m}"
    return json.dumps(cmds, separators=(",", ":")), vb

SIX_CMDS, SIX_VB = six_outline()

build_type_page()
# ---------------------------------------------------------------- the README, rendered
# NEXT.md E: "a public system page that is the README rendered, not a gallery beside it".
# The README is the package's front door -- the promise, what you get, what you owe, how
# to wire it, how it ships -- and this page used to be a second front door that said none
# of that. So the README is section 00 here, rendered from the same file GitHub renders,
# with a converter small enough to live in this script: headings, paragraphs, bullets,
# links, inline code, bold. It does not need more than the README uses; if the README
# grows a feature this cannot draw, the build fails on it rather than dropping it.
GITHUB = "https://github.com/MarkFonts/wm-primitives/blob/main/"

def md_inline(t):
    import html as _h
    t = _h.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'(?<![*\w])\*(?!\*)(.+?)\*(?!\*)', r'<i>\1</i>', t)
    def link(m):
        text, href = m.group(1), m.group(2)
        if not re.match(r'https?://|#', href):
            href = GITHUB + href          # DIAL.md, .github/workflows/consumers.yml, ...
        return f'<a href="{href}">{text}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, t)

def render_md(text):
    out, para, items, ordered = [], [], [], False
    def flush_p():
        if para: out.append(f"<p>{md_inline(' '.join(para))}</p>"); para.clear()
    def flush_l():
        nonlocal ordered
        if items:
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{md_inline(i)}</li>" for i in items) + f"</{tag}>")
            items.clear()
    for line in text.split("\n"):
        if line.startswith("# "):            # the H1 is the package name; the page has one
            flush_p(); flush_l(); continue
        if line.startswith("## "):
            flush_p(); flush_l(); out.append(f"<h2>{md_inline(line[3:])}</h2>"); continue
        if line.startswith("### "):
            flush_p(); flush_l(); out.append(f"<h3>{md_inline(line[4:])}</h3>"); continue
        m = re.match(r'^(\d+)\. (.*)', line) or re.match(r'^(-) (.*)', line)
        if m:
            flush_p(); flush_l() if (m.group(1) != "-") != ordered else None
            ordered = m.group(1) != "-"; items.append(m.group(2)); continue
        if line.startswith("  ") and items:    # a wrapped list item
            items[-1] += " " + line.strip(); continue
        if not line.strip():
            flush_p(); flush_l(); continue
        if line.startswith(("```", "|", ">")):
            raise SystemExit(f"build: README uses markdown this renderer does not draw: {line[:30]!r}")
        para.append(line.strip())
    flush_p(); flush_l()
    return "\n".join(out)

# On the line (the page's <main> is .wm-lines): leadings are --lh, set from grid.css's --lead-*
# tokens, and every vertical space is whole 3px units -- 39 / 9 / 15 / 3 were 40 / 8 / 14 / 4.
README_CSS = """
.readme{max-width:72ch;font-size:var(--type-body-size,1rem)}
.readme p{margin:0 0 15px}
.readme ul,.readme ol{margin:0 0 15px;padding-left:1.3em}
.readme li{margin:0 0 6px}
.readme code{font-family:"PaperMono",ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.9em}
.readme a{color:inherit;text-decoration:underline;text-underline-offset:.15em;text-decoration-color:var(--dim,currentColor)}
.readme a:hover{text-decoration-color:currentColor}
"""

def build_readme():
    html = f'<div class="readme">{render_md((PKG/"README.md").read_text())}</div>'
    # The promise is the opener's lede (OPENERS); the paragraph it opened keeps the rest, as body.
    promise = f'<p><b>{OPENERS["readme"]}</b> '
    assert promise in html, "build: README no longer opens with the promise the opener quotes"
    html = html.replace(promise, '<p>', 1)
    html = re.sub(r'<h3>(.*?)</h3>', r'<h3 class="wm-h3">\1</h3>', html, flags=re.S)
    chapters = []
    def tag_h2(m):
        text = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        cid = f"readme-c{len(chapters)+1}"
        chapters.append((cid, text if len(text) <= 38 else text[:37].rstrip(" ,.;:-") + "…"))
        return f'<h2 id="{cid}" class="wm-h2">{m.group(1)}</h2>'
    html = re.sub(r'<h2>(.*?)</h2>', tag_h2, html, flags=re.S)
    esc = lambda t: "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in t)
    return dict(sid="readme", label="The package", title="README", kicker="the promise, and what you owe it",
                lede=esc(OPENERS["readme"]),
                css=scope_css(README_CSS, "#s-readme"), html=esc(html), js="",
                chapters=[(c, esc(t)) for c, t in chapters])

# ---------------------------------------------------------------- WIP primitives
# The last chapter: what is being decided, not what is decided. Everything above it is a
# law with a lint; everything here is a page to choose from, and nothing here ships.
# Drawn in HATCH -- extremely thin 45-degree hairlines instead of a grey fill -- so a
# work-in-progress surface can never be mistaken for a finished one (Mark, 2026-09-20).
# One entry per proposal page in docs/system/pages/ that build.py does NOT assemble.
WIP = [
    # buttons.html left this list 2026-10-09: the button was chosen 2026-10-08 (06 Menu primary, 03 Rule
    # secondary, button-sets.html inside 02), so there is nothing left to decide from it.
    ("system/pages/play.html", "Seven ways to say play",
     "the one control where a press does two things, drawn seven ways by what carries the "
     "difference: the mark, the ring, the word, the ground, the enclosure, the elevation, the "
     "surface. All live on one fake ninety-second clip. Superseded in scope by the transport "
     "page below — the bar, not the button, is the instrument — and kept as the record of the "
     "button question. TRANSPORT.md."),
    ("system/pages/transport.html", "Six ways to build the bar",
     "one transport primitive — play, scrubber, readouts slot — in two registers, WORDMAKE's "
     "frames and Morf's builds, each schema drawn twice on the same live clocks: Deck, Slate, "
     "Ruler, Strip, Cells, Overlay. Decided: one primitive; no stage click; Morf's stops evenly "
     "by beat. Undecided: the schema. TRANSPORT.md has the coverage and what none has had."),
    ("system/pages/timeline.html", "A line through time",
     "the time-series chart: several series traced through dated snapshots, read by pointer, "
     "touch, or keys, pinned to compare, on six real Google Fonts families. Live toggles for "
     "the open questions, each with its cost: how series are told apart (ink, markers, dashes, "
     "or a proposed hue set), labels, data gaps, time spacing, the log range, the readout, and "
     "the active series. TIMELINE.md has the recommendation and what none has had."),
    ("system/pages/timeline-color.html", "A line through time, round 2: color",
     "round 1 found the chart unusable without color, so this round fixes its layout and asks "
     "which six colors: nine candidate palettes, light and dark, drawn live on the chart, its "
     "labels, the readout, and the pin table, each measured in the page for contrast against the "
     "ground and its closest pair, normal and deutan. Checks for color vision, line weight, glow, "
     "and faded ends; the crosshair, date pill, dimming, reveal, and axis tween are new."),
    ("system/pages/timeline-12.html", "A line through time, round 3: twelve",
     "the top twelve families of August 2026 in one fixed palette: the violet and blue ramps "
     "alternating down the final ranking, 1px lines, no glow, no faded ends. The rolled-over "
     "line takes the house acid, lifted above SDR white in dark on HDR screens; the Vision "
     "simulation sits under the chart, with the weakest contrast and closest pairs measured."),
]
WIP_CSS = """
.wip{max-width:72ch}
.wip>p{font-size:var(--type-lede-size,1.125rem);line-height:var(--type-lede-lead,1.5);margin:0 0 28px;color:var(--ink-2)}
.wip>p b{color:var(--ink);font-weight:600}
.wip-list{display:grid;gap:16px;margin:0;padding:0;list-style:none}
.wip-card{display:block;position:relative;padding:22px 24px;text-decoration:none;color:inherit;
  border:1px solid var(--line);border-radius:var(--radius,6px);corner-shape:superellipse(var(--corner-k,1.2));
  background:repeating-linear-gradient(135deg,color-mix(in srgb,var(--ink) 18%,transparent) 0 .5px,transparent .5px 3px);
  transition:border-color .15s,background-color .15s}
.wip-card:hover{border-color:var(--ink-3)}
.wip-card b{display:block;font-size:var(--type-lede-size,1.125rem);font-weight:400;line-height:1.3;margin:0 0 6px;color:var(--ink)}
.wip-card i{display:block;font-style:normal;font-size:var(--type-ui-size,.75rem);line-height:1.5;color:var(--ink-2);max-width:56ch}
.wip-card u{position:absolute;top:18px;right:20px;text-decoration:none;font-size:9px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-3)}
"""
# The last chapter of Type (01): the app favicons, each in its two fixed colourways on the
# ground it is for. The files are docs/favicons/ (scripts/make-favicon.py); they are
# inlined as data: images so the self-contained build carries them too, and so each SVG's
# own <style> (a bare `path, polygon` rule) cannot reach the page.
FAVICONS = [  # (file stem, app, the sets its two letters are drawn in)
    ("wmfp", "font-proofer",  "F default, P set 1"),
    ("wmgd", "GliffDiff",     "G set 1, D set 1"),
    ("wmop", "opsz-proofer",  "O set 1, P set 1"),
    ("wmpr", "wm-primitives", "P set 1, R set 6"),
    ("wmwm", "WORDMAKE",      "W default, M set 5"),
    ("wmcs", "ReCal",         "C set 1, S set 1"),
]
# Comments stay out of FAV_CSS: the chapter scoper splits on "}" and prefixes #s-type, so a
# comment in front of an @media eats the prefix and the rule inside loses on specificity.
# The grid runs three and three, then two by three, then one column -- never four and two.
# The tile grounds are fixed on purpose: each colourway is shown on the surface it is FOR.
# The specimen is drawn in currentColor, so it follows the theme; alternates carry the accent rule.
FAV_CSS = """
.fav{max-width:1080px}
.fav>p{font-size:var(--type-body-size,1rem);line-height:var(--type-body-lead,24px);margin:0 0 24px;color:var(--ink-2);max-width:66ch}
.fav>p b{color:var(--ink);font-weight:400}
.fav>p.fav-note{font-size:var(--type-ui-size,.75rem);line-height:var(--type-ui-lead,15px);color:var(--ink-3);margin:15px 0 0;max-width:none}
.fav-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin:0;padding:0;list-style:none}
@media (max-width:900px){.fav-grid{grid-template-columns:repeat(2,1fr)}}
@media (max-width:520px){.fav-grid{grid-template-columns:1fr}}
.fav-pair{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.fav-tile{display:grid;place-items:center;aspect-ratio:1;border-radius:var(--radius,8px);border:1px solid var(--line)}
.fav-tile--light{background:#fff}
.fav-tile--dark{background:#0f0f0f}
.fav-tile img{width:58%;height:auto;display:block}
.fav-cap{margin-top:10px;display:flex;gap:4px 8px;align-items:baseline;flex-wrap:wrap}
.fav-cap b{font-size:var(--type-ui-size,.75rem);font-weight:400;color:var(--ink)}
.fav-cap span{font-size:var(--type-ui-size,.75rem);color:var(--ink-3)}
.fav-tag{display:flex;justify-content:space-between;margin-top:6px;font-size:var(--type-micro-size,.5625rem);letter-spacing:var(--track-caps,.12em);text-transform:uppercase;color:var(--ink-3)}
.fav>h3{margin-top:48px}
.fav-caps{display:grid;grid-template-columns:repeat(13,1fr);gap:18px 10px;margin:0;padding:0;list-style:none;color:var(--ink)}
.fav-caps li{display:flex;flex-direction:column;align-items:center;gap:8px}
.fav-caps svg{width:100%;height:auto;display:block;fill:currentColor;overflow:visible}
.fav-caps u{text-decoration:none;font-size:var(--type-micro-size,.5625rem);color:var(--ink-3);border-top:2px solid transparent;padding-top:4px;min-width:18px;text-align:center}
.fav-caps .alt u{border-top-color:var(--accent,currentColor);color:var(--ink-2)}
@media (max-width:720px){.fav-caps{grid-template-columns:repeat(7,1fr)}}
"""

def favicons_html():
    import base64
    uri = lambda stem, cw: "data:image/svg+xml;base64," + base64.b64encode((DOCS/"favicons"/f"{stem}-{cw}.svg").read_bytes()).decode()
    cards = "".join(
        f'<li><div class="fav-pair">'
        f'<div class="fav-tile fav-tile--light"><img alt="{stem.upper()}, light" src="{uri(stem, "light")}"></div>'
        f'<div class="fav-tile fav-tile--dark"><img alt="{stem.upper()}, dark" src="{uri(stem, "dark")}"></div></div>'
        f'<div class="fav-tag"><span>light</span><span>dark</span></div>'
        f'<div class="fav-cap"><b>{app}</b><span>{how}</span></div></li>'
        for stem, app, how in FAVICONS)
    import json
    spec = json.loads((DOCS/"favicons"/"ss01-uppercase.json").read_text())
    caps = "".join(
        f'<li class="{"alt" if g["set"] else ""}"><svg viewBox="0 -780 {g["advance"]} 860" aria-label="{g["glyph"]}">'
        f'<path d="{g["d"]}"/></svg><u>{g["char"]}</u></li>'
        for g in spec["glyphs"])
    s6 = " ".join(g["char"] for g in spec["glyphs"] if g["set"] == "ss06")
    s1 = " ".join(g["char"] for g in spec["glyphs"] if g["set"] == "ss01")
    return ('<h2>The favicons <span>WM Mono, light and dark</span></h2>'
            '<div class="fav" id="favicons"><p><b>The drawn WM over two letters.</b> Every app&#8217;s icon is the drawn WM '
            'above its own two letters, set in WM Mono at one scale and each letter widened to its cell &#8212; '
            'mostly the square set 1.</p>'
            '<h3>The capitals</h3>'
            f'<ul class="fav-caps">{caps}</ul>'
            f'<p class="fav-note">Stylistic sets, marked by the rule above a letter: set 6 (ss06) for {s6}, whose M and W are the drawn WM; '
            f'set 1 (ss01) for {s1}; the rest default.</p>'
            '<h3>The lockups</h3>'
            '<p>Light and dark are the two fixed colorways, each shown on the ground it is for. A page links one file, '
            'which turns itself white under a dark scheme.</p>'
            f'<ul class="fav-grid">{cards}</ul></div>')

def wip_html():
    """The last chapter of Interface (03): the controls still being decided. Its own id, `wip`,
    which the assembler prefixes to `controls-wip`; the poster's button points there."""
    esc = lambda t: "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in t)
    cards = "".join(f'<li><a class="wip-card" href="{href}"><u>undecided</u><b>{esc(title)}</b><i>{esc(what)}</i></a></li>'
                    for href, title, what in WIP)
    return ('<h2>WIP primitives <span>pages to decide from</span></h2>'
            '<div class="wip" id="wip"><p><b>Nothing here ships.</b> A control above has a spec and a test; a page here '
            'has a choice still to make. Each entry is a proposal page assembled nowhere else, drawn in hairline '
            'so it cannot pass for finished.</p>'
            f'<ul class="wip-list">{cards}</ul></div>')

secs = [build_readme()] + [build_section(*s) for s in SECTIONS]

# ---------------------------------------------------------------- the faces
def face(name):
    """Base64 the TTF straight out of docs/fonts. Encoding at build time keeps the repo
    free of megabyte base64 blobs while still allowing the self-contained build."""
    import base64
    raw = (DOCS/"fonts"/name).read_bytes()
    assert raw[:4] in (b"\x00\x01\x00\x00", b"OTTO", b"true"), f"{name} is not a TTF"
    return "data:font/ttf;base64," + base64.b64encode(raw).decode()

LINKED = "--linked" in sys.argv

# ---------------------------------------------------------------- the weight ranges
# EACH RANGE IS THE FONT'S OWN, read from its fvar rather than copied between faces:
#   CalSansVF.ttf        wght 400..700   (also ital 0..1, opsz 8..45, GEOM 0..100)
#   CalSansSpecimen.ttf  wght 200..800   -- a DIFFERENT range, and the reason this is not
#                                           one shared string
#   PaperMono.woff2      STATIC, weight 400, no fvar -- so it gets NO range. Declaring one
#                                           on a static face is how you invite the
#                                           synthetic bold a range is supposed to prevent.
# Chrome reaches the wght axis without these, which was verified on the published page
# before they were added; they are here because an engine entitled to read the spec
# strictly would clamp a rangeless variable face to 400, and the descriptor costs nothing.
#
# NOT DONE HERE, and it is the one that changes what renders: Cal Sans's italic is an axis,
# and `font-style: italic` alone does not reach it -- the engine shears the roman instead.
# The fix is a SECOND @font-face per family, same src, carrying
# `font-style:italic;font-variation-settings:'ital' 1`. Measured on the published page:
# font-style alone 337.88 (the roman's own width), the descriptor 337.11. Left out because
# it changes every <i> and <em> in the assembled document and that is a typography decision,
# not a build fix. docs/system/pages/buttons.html carries the worked example.

# THE SYSTEM PAGE DRAWS FROM THE FULL FACE. The package ships a subset of
# Material Symbols (icon.css says so; scripts/lint-icons.py holds the apps to it), and this
# page draws icons the apps never do -- fit_width, format_line_spacing, line_weight -- which
# came out as the letters F, L and M with the subset (2026-09-21). So docs/fonts/ carries the
# complete variable face beside the synced subset: 3.98MB, 4284 ligatures, Google's own
# woff2 (gstatic v373), NOT in SYNCED_FACES because nothing in fonts/ is its source. The
# apps keep the subset and the lint; a page about the icons is the one place the whole
# vocabulary belongs. The self-contained build below keeps no icon face at all, as before.
if LINKED:
    FONTS = """
@font-face{font-family:"Material Symbols Outlined";src:url(fonts/MaterialSymbolsOutlined-full.woff2) format("woff2");font-weight:100 700;font-style:normal;font-display:block}
@font-face{font-family:"Face";src:url(fonts/CalSansVF.ttf) format("truetype");font-weight:400 700;font-style:normal;font-display:swap}
@font-face{font-family:"CalSansVF";src:url(fonts/CalSansVF.ttf) format("truetype");font-weight:400 700;font-style:normal;font-display:swap}
@font-face{font-family:"Specimen";src:url(fonts/CalSansSpecimen.ttf) format("truetype");font-weight:200 800;font-style:normal;font-display:swap}
@font-face{font-family:"PaperMono";src:url(fonts/PaperMono.woff2) format("woff2");font-display:swap}
"""
else:
    FACE, SPEC = face("CalSansVF.ttf"), face("CalSansSpecimen.ttf")
    FONTS = f"""
@font-face{{font-family:"Face";src:url({FACE}) format("truetype");font-weight:400 700;font-style:normal;font-display:swap}}
@font-face{{font-family:"CalSansVF";src:url({FACE}) format("truetype");font-weight:400 700;font-style:normal;font-display:swap}}
@font-face{{font-family:"Specimen";src:url({SPEC}) format("truetype");font-weight:200 800;font-style:normal;font-display:swap}}
"""

SHELL = """
/* ── THE COLOUR SYSTEM ─────────────────────────────────────────────────────────
   Four hues and one lightness ramp. A theme is not a second palette: it is where
   each role sits on that ramp, plus how hard the three inks press. Seven numbers,
   and everything else is derived with oklch(from ...) or color-mix().

   Each token is written twice, sRGB then OKLCH, so an engine without oklch() stops
   at the first line. Where a colour is an axis hue the OKLCH value is the DISPLAY-P3
   one -- a wide-gamut screen gets the chroma it was picked at, sRGB gamut-maps back.

   The --a11y/--ui/--base/--geo quartet that used to sit here was referenced nowhere
   and is gone; the axis hues that ARE used are the chart's --g-* set. */
:root{
  --hue-a11y:37.82; --hue-base:239.51; --hue-geo:145.66; --hue-signal:115.72;
  --l-ground:16.84%; --l-surface:21.78%; --l-surface-hi:26.45%; --l-ink:93.10%;
  --a-2:.62; --a-3:.38; --a-line:.14; --l-warn:74%;
  --signal:#eeff41; --signal:oklch(95.19% .2302 var(--hue-signal));
  --signal-ink:#eeff41; --signal-ink:oklch(95.19% .2302 var(--hue-signal));
  /* the roles. These lines never change between themes -- only the numbers above do. */
  --bg:#0f0f0f;         --bg:oklch(var(--l-ground) 0 0);
  --surface:#1a1a1a;    --surface:oklch(var(--l-surface) 0 0);
  --surface-hi:#252525; --surface-hi:oklch(var(--l-surface-hi) 0 0);
  --ink:#e8e8e8;        --ink:oklch(var(--l-ink) 0 0);
  --ink-2:rgba(232,232,232,.62); --ink-2:oklch(from var(--ink) l c h / var(--a-2));
  --ink-3:rgba(232,232,232,.38); --ink-3:oklch(from var(--ink) l c h / var(--a-3));
  --line:rgba(232,232,232,.14);  --line:oklch(from var(--ink) l c h / var(--a-line));
  --ui-font:"Face","CalSansVF",system-ui,sans-serif;
  /* The shell on the house columns (grid.css: 24, 12 below 1024, its gutter and its margin).
     The rail spans --rail-span columns, --rail-gap columns stay empty, and the content starts
     on the next column line and runs to the margin: 5 | 1 | 18 of the 24. Five, because the
     rail was 202px with 40 of it the axis: five columns are 165px at 1024 and 239 at 1440, so
     its words keep the measure they had. The axis rule and its ticks hang in the page margin
     (--rail-hang, the axis's own 40px) so the words sit on the column line. */
  --rail-span:5; --rail-gap:1; --rail-hang:40px;
  /* How far the colophon's glyphs may fly before the canvas raster cuts them off.
     letterbox.js READS this value and grows the canvas by it, then the negative
     margin below takes the same amount back out of the layout -- so the drawing
     surface is bigger than the box it occupies, and the box still ends on the
     wordmark's last row. Change it here and both halves follow. */
  --lb-bleed:520px;
}
@media (prefers-color-scheme: light){
  :root:not([data-theme="dark"]){
  --l-ground:96.66%; --l-surface:100%; --l-surface-hi:93.92%; --l-ink:20.02%;
    --a-2:.66; --a-3:.42; --a-line:.16; --l-warn:57%; --l-warn:57%;
    /* the light signal is two tokens: the fill (granny apple green) and the ink, the same hue
       dark enough to read as text, a rule, or a ring on a light ground */
    --signal:#96d500; --signal:color(display-p3 0.6240 0.8394 0);
    --signal-ink:#557b00; --signal-ink:color(display-p3 0.3556 0.4859 0);
  }
}
:root[data-theme="dark"]{
  --l-ground:16.84%; --l-surface:21.78%; --l-surface-hi:26.45%; --l-ink:93.10%;
  --a-2:.62; --a-3:.38; --a-line:.14; --l-warn:74%;
  --signal:#eeff41; --signal:oklch(95.19% .2302 var(--hue-signal));
  --signal-ink:#eeff41; --signal-ink:oklch(95.19% .2302 var(--hue-signal));
}
:root[data-theme="light"]{
  --l-ground:96.66%; --l-surface:100%; --l-surface-hi:93.92%; --l-ink:20.02%;
  --a-2:.66; --a-3:.42; --a-line:.16; --l-warn:57%;
  /* the light signal is two tokens: the fill (granny apple green) and the ink, the same hue
     dark enough to read as text, a rule, or a ring on a light ground */
  --signal:#96d500; --signal:color(display-p3 0.6240 0.8394 0);
  --signal-ink:#557b00; --signal-ink:color(display-p3 0.3556 0.4859 0);
}

/* The linked build ships bare — no artifact wrapper, no reset — so the UA's 8px body
   margin shows the page-default white as a hairline gutter around .wm. Own the root. */
html,body{margin:0;padding:0;background:var(--bg)}
.wm{background:var(--bg);color:var(--ink);font-family:var(--ui-font);
  font-optical-sizing:auto;-webkit-font-smoothing:antialiased;min-height:100vh}
.wm *,.wm *::before,.wm *::after{corner-shape:superellipse(1.2)}
.wm-col{max-width:1180px;margin:0;padding:0 48px 0 0}

/* ---- Header: one full viewport, set like a poster ----
   Three moves, each with a name in the system:
   -- the statement is four short capitalised strings, which is GEO's declared job,
      so the stack runs GEOM 100 with the mandatory caps tracking, staggered on the
      grid, rule-fills running out to a shared right rail;
   -- the numeral 6 (six laws) is a MONSTER SAMPLE (SS.IV: past poster-5 lives
      "another instrument"), viewport-scale, cropped by the frame;
   -- it is painted in the faint ink, whose charter says "structural only: rules,
      disabled, WATERMARKS". opsz rides auto to its ceiling up there, which is the
      documented behaviour. The eyebrow runs vertical at the right margin. */
.wm-head{position:relative;min-height:100svh;box-sizing:border-box;display:flex;
  flex-direction:column;padding:44px 0 0;overflow:visible clip}
/* visible x, clip y (Mark, 2026-10-09: "fix how the 6 is cropped"). The header ends at
   column 24 and overflow:hidden cropped the 6 at the MARGIN, which is the picture-cut-by-
   the-margin reading the negative inset below exists to avoid. The sheet's edge does the
   horizontal crop now (the pan's clip-margin is the page margin); the header still crops
   the 6's 4svh of vertical overrun. */
/* The 6 is not a picture of the Face -- it is the Face: real contours extracted at
   GEOM 100, shown the way the editor shows them. Everything at FULL ink, outlines
   only. The nodes are live: hover gets the grab hand and the signal hue -- the
   node under your cursor is literally the thing under discussion. */
/* Negative, so the glyph runs OFF the page. The crop is the point -- at a positive
   inset it read as a picture that happened to be cut by the margin, which is a
   different and worse thing than a letter too big for the sheet. */
.wm-six{position:absolute;top:50%;right:-4vw;transform:translateY(-50%);z-index:2;
  height:108svh;width:auto;overflow:visible;pointer-events:none;user-select:none;
  mix-blend-mode:difference}
/* The knockout stays in both themes. difference is |backdrop - source|, so what has
   to change on a light ground is not the BLEND but the PAINT: light ink on a light
   page differences to fog, which is why this used to fall back to normal and the 6
   went flat behind the words on a phone.

   Painted in the page's own ground colour instead, difference inverts correctly --
   |white - white| is black over the page, |black - white| is white over the type --
   so the drawing reads as a negative of the sheet and still knocks out of the
   headline. One token does it: --ink is redefined for the subtree, and every part of
   the drawing already paints from --ink. */
@media (prefers-color-scheme:light){.wm-six{mix-blend-mode:difference;--ink:var(--bg)}}
:root[data-theme="light"] .wm-six{mix-blend-mode:difference;--ink:var(--bg)}
:root[data-theme="dark"] .wm-six{mix-blend-mode:difference}
/* Outline, stems and nodes drop to 30%: they are the CONSTRUCTION, and at full ink
   they fight the headline for the same black. The combs keep their strength -- they
   are the measurement, which is what the drawing is actually saying. */
.wm6-path{fill:none;stroke:var(--ink);stroke-width:1.5px;vector-effect:non-scaling-stroke;opacity:.3}
.wm6-h{stroke:var(--ink);stroke-width:1px;vector-effect:non-scaling-stroke;opacity:.3}
.wm6-on,.wm6-off{pointer-events:auto;cursor:grab;touch-action:none;opacity:.3}
.wm6-on{fill:var(--ink)}
.wm6-off{fill:var(--bg);stroke:var(--ink);stroke-width:1.25px;vector-effect:non-scaling-stroke}
/* a node under your hand is not construction any more */
.wm6-on:hover,.wm6-off:hover,.wm6-on.drag,.wm6-off.drag{fill:var(--signal);stroke:var(--signal-ink,var(--signal));opacity:1}
.wm6-on.drag,.wm6-off.drag{cursor:grabbing}
.wm-eyebrow{position:absolute;top:44px;right:0;z-index:2;writing-mode:vertical-rl;
  font-size:.5625rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-3);
  margin:0;font-variation-settings:"GEOM" 100}
.wm-stack{position:relative;z-index:4;display:flex;flex-direction:column;
  margin:clamp(16px,7vh,84px) 24px 0 0;font-size:clamp(2.4rem,8.6vw,10rem);line-height:1.07;
  font-weight:400;letter-spacing:.12em;text-transform:uppercase;
  font-variation-settings:"GEOM" 100}
.wm-stack span{display:flex;align-items:center;gap:.38em;white-space:nowrap}
/* ONE STROKE, THREE DRAWINGS. The rule, the bend and the chevron are a single line
   that happens to be drawn by an element and two SVGs, so they must render at one
   thickness -- and matching the NUMBERS does not do it, because each has its own CTM.
   Declared here rather than in the gloss block so the stack can actually read it; it
   was set on .wm-head and used by nothing. 8px is only the value before the bend's script has
   run: position() sets it on the stack from the headline's own stem, so the line weighs what
   the letters weigh at every size. */
:root{ --wm-stroke:8px; }
/* the rule-fill runs each open line out to the shared right rail; its weight sits
   near the caps' stroke and its seat at the optical mid of a 720 cap */
/* min-width 0 and the word kept whole (nowrap, above): when the bend's margin squeezes the line the RULE
   gives way, to nothing if it must, and never runs back over the type (the EVERY rule crossed the Y, 2026-10-09) */
.wm-stack i{flex:1 1 0;min-width:0;height:var(--wm-stroke,8px);background:currentColor;
  transform:translateY(calc(var(--wm-stroke,8px) / -2));position:relative;z-index:3}
/* the rules and the bend ride ABOVE the blend layer: a hairline crossing a rule
   inverted it into a visible chop, and a rule is furniture, not type */
.wm-l2{margin-left:11vw}
.wm-l3{margin-left:0;position:relative}   /* un-indented (Mark, 2026-10-09): the line that carries the bend gets the room */
.wm-l4{margin-left:16vw}
/* the EVERY rule does not stop at the rail: it bends and runs down the page, and
   the corner it turns is a lecture: a looping G0 -> G1 -> G2 morph wearing its own
   curvature comb, teeth on the outside, envelope in the signal hue -- position,
   tangent, curvature, the house law landing on G2. The label reads along the
   descender. The chevron now lives in the 6's counter and rides it. */
.wm-l3 i{margin-right:1em}   /* the tail is only the corner now: .85em of bend + the stroke (Mark, 2026-10-09: the corner lands on the chevron) */
.wm-bendsvg{position:absolute;right:0;top:calc(50% - .071em);width:1em;height:5.6em;
  overflow:visible;pointer-events:none;z-index:3}
/* 8 is .wm6-chev's stroke-width. The bend runs INTO the chevron, so a 7.2 stroke
   meeting an 8 one drew a join rather than an arrow. */
/* ONE LINE, ONE WEIGHT. The rule runs into the bend and the bend runs into the
   chevron, so the three are a single stroke and have to render at a single
   thickness -- but they live in three coordinate systems and matching the NUMBERS
   does not match the weight. Measured before this: rule 2.76px, bend 3.07px,
   chevron 8.00px, because the bend's SVG is scaled 0.384 by its viewBox and the
   chevron's is 1.0. Changing the bend 7.2 -> 8 moved it 2.76 -> 3.07 and looked
   like nothing.

   vector-effect:non-scaling-stroke takes the CTM out of it: 8 is 8 screen pixels in
   every one of them, at any viewport, which is what "always match" has to mean when
   the three drawings scale independently. --wm-stroke is the one number. */
.wmb-path{fill:none;stroke:var(--ink);stroke-width:var(--wm-stroke-u,8)}
.wmb-tooth{stroke:var(--ink);stroke-width:1.2}
.wmb-fill{fill:var(--signal);stroke:none}
.wm6-fill{fill:var(--signal);stroke:none}
.wm-bendlbl{position:absolute;right:.35em;top:1.15em;z-index:3;writing-mode:vertical-rl;
  text-decoration:none;font-style:normal;font-size:.5625rem;letter-spacing:.12em;
  text-transform:uppercase;color:var(--ink);font-variation-settings:"GEOM" 100;
  white-space:nowrap}
.wm6-combg line{stroke:var(--ink);stroke-width:1px;vector-effect:non-scaling-stroke}
/* non-scaling-stroke after all, and the note it replaces was half right. It said
   pinning the chevron to 8 screen px made it THINNER than it had been -- true, and an
   argument about this drawing alone rather than about the three that have to agree.
   Measured on the built page: rule 7.92px, bend 8.78, chevron 7.13, because each lives
   in its own CTM (1.0, 1.098, 0.891). The bar stepped +0.86 into the bend and -1.65 into
   the chevron, and that break is visible at any size because it is a scale difference,
   not rounding. Thinner-but-equal is the whole point of one stroke crossing three
   coordinate systems. */
/* NOT non-scaling-stroke, and that was the join bug. non-scaling-stroke is DEFINED to
   ignore the CTM, so these strokes held 8px while .wm-stack i -- a CSS box in CSS px --
   grew with page zoom. At 100% the two agreed and the seam looked clean; at any other
   zoom the bar ran into a curve 1.75x thinner than itself. --wm-stroke-u is the same
   weight expressed in each svg's USER UNITS, measured per layout from the bar itself
   (see the gloss script), so the three scale together at every zoom. */
.wm6-chev{fill:none;stroke:var(--ink);stroke-width:var(--wm-stroke-u,8);
  animation:wm6chev 2.6s ease-in-out infinite}
@keyframes wm6chev{0%{transform:translateY(-26px);opacity:0}35%{opacity:1}
  100%{transform:translateY(30px);opacity:0}}
@media (prefers-reduced-motion:reduce){.wm6-chev{animation:none}}
/* the bottom of the poster is its credit line: dek, then the counts on a hairline */
/* Above the 6, not under it. The rules sat at 3 and the WORDS carried no z-index at
   all, so the hairlines crossed the drawing while the letters were swallowed by it --
   which is exactly how it reads on a phone. */
.wm-close{position:relative;z-index:3;margin-top:auto;padding-bottom:48px}
.wm-dek{font-size:var(--type-lede-size,1.125rem);line-height:var(--lead-lede,27px);color:var(--ink-2);max-width:52ch;margin:0 0 48px}
.wm-dek b{color:var(--ink);font-weight:600}
/* Counts, not a claim. The type section's strip is boxed and spends the accent hue
   because it argues 44-sizes-today AGAINST 7/5/3 -- the hue points at the thing under
   discussion. Nothing here is under discussion, so this takes neither the box nor the
   hue; otherwise two near-identical strips compete and the accent means nothing. */
/* ON THE COLUMNS (Mark, 2026-10-14: "make them align to equal number of columns"). The row is the
   main's own eighteen (the grammar's --col, 12 below 1024). The tiles are THREE columns each and
   together take the first TWELVE: the dek above is 52ch, which is 11.97 columns at 1440, so the
   counts sit inside the copy's measure and stay clear of the 6 drawing. A tile's left edge is a column
   edge; the hairline hangs in the gutter before it, half a gutter out. The captions are short enough
   to stay on one line in 3 columns from 1200 up (the widest, "columns, a 3px line", is 107px). */
.wm-stats{display:grid;grid-template-columns:repeat(18,minmax(0,1fr));column-gap:var(--grid-gutter);row-gap:24px;align-items:start}
.wm-stat{grid-column:span 3;position:relative;padding:0;border:0}
.wm-stat + .wm-stat::before{content:"";position:absolute;left:calc(var(--grid-gutter) / -2);top:0;bottom:0;border-left:1px solid var(--line)}
.wm-stat b{display:block;font-size:31.5px;line-height:1;font-weight:400;
  font-variant-numeric:tabular-nums;color:var(--ink-3);font-variation-settings:"GEOM" 50}
.wm-stat i{display:block;font-style:normal;font-size:.75rem;line-height:15px;color:var(--ink-3);margin-top:7.5px}   /* 31.5 + 7.5 + 15 = 54: the block on the 3px line (the numeral's line-height is 1) */
/* The one button on the poster, and it is not a law: the door to the pages still being
   decided. Hatched, not filled -- extremely thin 45-degree hairlines -- so a work-in-progress
   surface reads as one at a glance. It sits in the counts' row as a fifth item, at the
   counts' own gutter; an auto margin used to push it to the row's far end, which on a
   wide screen is under the drawing (2026-09-26). */
.wm-wip{display:inline-flex;align-items:baseline;gap:12px;grid-column:13 / -1;justify-self:start;align-self:center;padding:12px 16px;text-decoration:none;color:var(--ink);
  border:1px solid var(--line);border-radius:var(--radius,6px);corner-shape:superellipse(var(--corner-k,1.2));
  background:repeating-linear-gradient(135deg,color-mix(in srgb,var(--ink) 18%,transparent) 0 .5px,transparent .5px 3px);
  font-size:.75rem;line-height:15px;font-weight:600;transition:border-color var(--dur-fast,140ms) var(--ease, cubic-bezier(.2,.7,.2,1))}
.wm-wip i{font-style:normal;font-weight:400;font-size:.75rem;color:var(--ink-3)}
.wm-wip:hover{border-color:var(--ink-3)}
/* Where the six columns left of the row (13-18) are too narrow for the WIP link (265px, below about
   1317px of window) it drops to its own row on column 1, as it did on main when the row ran out. */
@media (max-width:1316px){
  .wm-wip{grid-column:1 / span 8}
}
/* One row of four at every desktop width: from 1024 to 1199 (the 3-column tiles are too narrow for
   the widest caption, 107px, below about 1198) each tile takes FOUR of the eighteen, edges on columns
   1, 5, 9, 13. Two by two was tried for this band and rejected (Mark, 2026-10-14): the row loses its
   shape and the drawing runs through the gaps. */
@media (max-width:1199px){
  .wm-stat{grid-column:span 4}
}
/* Phone, below 1024: two by two on the page's own twelve (Mark's phone, 2026-10-11: "we have a grid"),
   six columns each, the hairline in the gutter before the 2nd and 4th only, a line of 24 between rows. */
@media (max-width:1023px){
  .wm-stats{grid-template-columns:repeat(12,minmax(0,1fr))}
  .wm-stat:nth-child(odd){grid-column:1 / span 6}
  .wm-stat:nth-child(even){grid-column:7 / span 6}
  .wm-stat + .wm-stat::before{display:none}
  .wm-stat:nth-child(even)::before{display:block}
}

/* ---- The outline is an AXIS, not a sidebar. No panel, no card, no active pill: a
   hairline rule with ticks, a diamond handle that slides to the current chapter, and the
   ink scale carrying the state. It is ReCal's own rail, which is the point -- this is a
   document about the instrument, so it is navigated like one. ---- */
/* The document is a two-column grid; the colophon is NOT in it. That single fact
   does three jobs that used to need three mechanisms: the rail can be sticky instead
   of fixed, so it leaves because it ran out of document rather than because a script
   faded it; the wordmark is full-bleed structurally, with no negative margins to keep
   in sync; and neither can overlap the other, because they are no longer siblings in
   the same column. */
.wm-doc{display:grid;grid-template-columns:repeat(var(--grid-cols),minmax(0,1fr));
  column-gap:var(--grid-gutter);padding-inline:var(--grid-margin)}
/* Where the index stops. The rail travels the sections it indexes and no further: the
   closing note is not in the outline, so the outline has no business riding it down.
   That is what .wm-railcol is for -- a sticky box is bounded by its nearest ancestor's
   content box, and MEASURED, not assumed: Chrome bounds a sticky GRID ITEM by the grid
   container, so putting the footer in its own row moved nothing (verified, both unpinned
   at the same scroll). An ordinary wrapper that ends with row 1 does bound it. The
   footer keeps its own row in column 2 so the wrapper can end there without the closing
   note sliding under the rail. */
/* ITALIC IS AN AXIS HERE, NOT A SECOND FILE. <em> and <i> arrive italic from the UA
   sheet, and Face has no italic file to switch to -- so the browser slants the upright
   instead, skewing curves that were drawn, not sheared. Set the style back to normal and
   drive the axis. This lives in the shell because the trigger is the UA sheet, which
   reaches every section: fixing it per page fixed one page. */
.wm em,.wm i,.wm cite,.wm dfn,.wm var{font-style:normal;font-variation-settings:'ital' 1}
.wm-foot{grid-column:calc(var(--rail-span) + var(--rail-gap) + 1) / -1}
.wm-railcol{grid-column:1 / span var(--rail-span);grid-row:1;min-height:100%}
/* The content column, and the box the zoom control pans it in (GESTURES G80): zoomed, <main>
   keeps its 100% width and left edge and grows right, so it scrolls sideways HERE rather than
   widening the document -- which on a phone would drag the fixed theme stack with it. */
.wm-pan{grid-column:calc(var(--rail-span) + var(--rail-gap) + 1) / -1;grid-row:1;min-width:0;
  overflow:clip;overflow-clip-margin:112px}
@media (max-width:1023px){.wm-pan{overflow-clip-margin:32px}}
@media (max-width:680px){.wm-pan{overflow-clip-margin:20px}}
/* the allowance is the page margin, as a literal per breakpoint (grid.css: 20px floor under 681,
   32px above): the opener's number runs off the SCREEN, not off the column (Mark, 2026-10-11:
   "the number clipping?"). It was 0 for a day: anything past the column had widened the layout
   viewport (452 on a 414 screen); within the margin nothing can, the viewport is the crop. */
/* BOTH axes clip: Chrome honours overflow-clip-margin only when x and y are clip, so
   `overflow-x:clip` alone still cut the 6 at column 24. And a LITERAL length: Chromium 153
   rejects calc(), clamp() and a var() resolving to either (computed 0px, measured
   2026-10-09), so this is --grid-margin's ceiling written out; past the margin the viewport
   is the crop anyway. */
/* clip, not auto, at 100%: a scroll container crops at its own box and the 6 has to run to
   the sheet's edge, so at rest the pan clips a page-margin out (the viewport edge, exactly)
   and nothing can scroll it sideways. The zoom control fires wm-zoom; at any value but 100
   the pan goes back to being the scroller G80 wants. */
.wm-pan[data-zoomed]{overflow:auto}
/* A column: the index scrolls when it is taller than the viewport, and the foot sits
   BELOW it in flow. It used to be pinned to the scroller's bottom edge and the rule was
   drawn on the scroller too -- so once the index outgrew 88vh (Color took the ramps'
   six chapters, 2026-09-19) the rule stopped short of the last groups and the foot sat
   on top of them. The rule now lives on the inner box, which is as tall as the index. */
.wm-rail{position:sticky;top:0;height:100vh;z-index:90;
  display:flex;flex-direction:column;justify-content:center;pointer-events:none}
.wm-axis{width:calc(100% + var(--rail-hang));margin-left:calc(-1 * var(--rail-hang));
  max-height:calc(100vh - 56px);overflow-y:auto;flex:0 1 auto;
  scrollbar-width:none;pointer-events:auto}
.wm-axis::-webkit-scrollbar{display:none}
.wm-axis-in{position:relative;padding:0 0 0 var(--rail-hang)}
/* the rule itself, and the travelled portion of it */
.wm-axis-in::before{content:"";position:absolute;left:22px;top:6px;bottom:6px;width:2px;
  background:var(--line)}
.wm-axis-in::after{content:"";position:absolute;left:22px;top:6px;width:2px;
  height:var(--prog-px,0px);background:var(--ink-3);transition:height var(--dur-med,240ms) var(--ease, cubic-bezier(.2,.7,.2,1))}
.wm-grp{margin:0 0 24px}
.wm-grp:last-child{margin-bottom:0}
/* HIERARCHY, on the house rules: one signal per distinction.
   level  = CASE. label and ui are both 12px in the token table, so caps against sentence
            separates them at equal size. Tracking and GEOM 100 ride along as the canonical
            caps pairing (Geo exists for short caps) -- compensations, not signals.
   state  = INK, and nothing else. .38 faint -> 1.0 full.
   depth  = INDENT off the axis, which is structure rather than type.
   No diamond: the rhombus already means "your defaults, baked into the export" in ReCal,
   and spending it as a generic cursor would empty it of that. */
.wm-lvl0{position:relative;display:block;text-decoration:none;padding:3px 0;
  font-size:.75rem;line-height:15px;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-3);
  font-variation-settings:"GEOM" 100;transition:color var(--dur-fast,140ms) var(--ease, cubic-bezier(.2,.7,.2,1))}
.wm-lvl0 u{text-decoration:none;font-variant-numeric:tabular-nums;margin-right:12px;color:var(--ink-3)}
.wm-lvl1{position:relative;display:grid;grid-template-columns:1.5em 1fr;text-decoration:none;padding:3px 0;
  margin-left:16px;font-size:.75rem;line-height:15px;color:var(--ink-3);
  font-variation-settings:"GEOM" 25;transition:color var(--dur-fast,140ms) var(--ease, cubic-bezier(.2,.7,.2,1))}
.wm-lvl1 u{text-decoration:none;font-variant-numeric:tabular-nums;color:var(--ink-3)}
/* the section tick crosses the rule; the chapter tick sits clear of it, to the right */
.wm-lvl0::before{content:"";position:absolute;left:-22px;top:50%;width:14px;height:1px;
  background:var(--line)}
.wm-lvl1::before{content:"";position:absolute;left:-28px;top:50%;width:8px;height:1px;
  background:var(--line)}
.wm-lvl0:hover,.wm-lvl1:hover{color:var(--ink-2)}
.wm-lvl0.on,.wm-lvl1.on,.wm-grp.on > .wm-lvl0{color:var(--ink)}
/* No underline for "you are in this page": the chapters are already nested under their
   section, so a lit chapter shows its page by position. An underline would be a second
   device for something the grouping states, and the ink would then be doing cursor duty
   twice over. Ink marks the cursor; the thumb is that same state made physical on the
   track. */
.wm-lvl0.on::before,.wm-lvl1.on::before{width:14px;height:14px;margin-top:-7px;
  border-radius:50%;corner-shape:round;background:var(--ink)}
.wm-lvl0.on::before{left:-24px}
.wm-lvl1.on::before{left:-42px}
.wm-rail-foot{flex:0 0 auto;margin:14px 0 0;font-size:.5625rem;letter-spacing:.12em;
  text-transform:uppercase;color:var(--ink-3);pointer-events:auto}

/* content-visibility:auto was tried here and reverted. It implies contain: layout
   style paint, so every section became a containment boundary -- the bend lost the
   frame it is positioned against and landed in the wrong place, and paragraphs sat
   over the illustrations as skipped sections resolved at their placeholder height
   rather than their real one. The page IS ~59,000px and does want this, but it wants
   it on a wrapper that nothing is positioned against, not on the sections themselves. */
/* A measure. The sections ran the full remaining width from the day the page was six
   galleries; once two of them carried prose (the README prelude, the ramps notes) the
   galleries beside them read as a page that had got wider. 1080px, Mark's number,
   2026-09-20. The hero stays full-bleed: it is composed for the viewport, not a column. */
.wm-sec{padding:0;max-width:1080px}
/* FALLBACK BOX ONLY: the current opener is GRAMMAR_CSS below -- a gigantic numeral (poster-4, 135
   line, --ink-3) hung in the empty column left of the text, baseline on the name's, a kicker above
   the name in --ink-3, a one-sentence lede beside; never a small number next to a title.
   THE OPENER (build.py OPENERS): the marker, one lede, the numbers. On the line: 63 and 24 of
   padding and 57 above, the marker's box 30 (title), 9 to the lede's 27, 24 to the figure. The
   rule above is an inset shadow, not a border, so it adds no height and the opener stays whole units.
   The marker is the title role, 26/30 at 400, and the largest heading on the page: its number
   in faint ink, its name in full. 9 + the lede's ascent keeps one body step (24) of white under
   the marker's baseline to the lede's x-height (GRID.md recommendation 4, check 12). */
.wm-sec-head{padding:63px 0 24px;margin-top:57px;box-shadow:inset 0 1px var(--line)}
.wm-sec:first-of-type .wm-sec-head{box-shadow:none;margin-top:9px}
/* the heading inks, resolved HERE, outside the page: a stage restates --ink for its own ground,
   and a chapter head is the shell's, not the stage's */
.wm-sec{--h-ink:var(--ink);--h-ink-3:var(--ink-3);--h-line:var(--line)}
.wm-mark{margin:0;font-size:var(--type-title-size,1.625rem);--lh:var(--lead-title);font-weight:400;
  letter-spacing:0;color:var(--ink);font-variant-numeric:tabular-nums}
.wm-mark u{text-decoration:none;color:var(--ink-3)}   /* dead: no markup emits it since 2026-10-11 */
.wm-lede{margin:9px 0 0;max-width:60ch;font-size:var(--type-lede-size,1.125rem);--lh:var(--lead-lede);
  color:var(--ink);text-wrap:pretty}
/* code in a lede (the appendix's holo.css) at line-height 1, so a second face cannot grow the line */
.wm-lede code{font-family:"PaperMono",ui-monospace,Menlo,monospace;font-size:.85em;line-height:1}
/* THE NUMBERS: a caption in the label role, then one row of value over caption -- the title role
   over the ui role, 15 + 30 + 6 + 15 + 15 = 81, so the row is 27 units and every cell shares its
   first baseline (.wm-baselines). Dividers are shadows: a 1px border would put the row off the unit. */
.wm-nums{margin:24px 0 0}
.wm-nums figcaption{font-size:var(--type-label-size,.75rem);--lh:var(--lead-ui);letter-spacing:var(--track-caps,.12em);
  text-transform:uppercase;font-variation-settings:"GEOM" 100;color:var(--ink)}
.wm-nums-row{display:grid;grid-template-columns:repeat(4,1fr);margin-top:9px;background:var(--surface);border-radius:8px;overflow:hidden}
.wm-num{display:flex;flex-direction:column;gap:6px;padding:15px 18px;box-shadow:inset 1px 0 var(--line)}
.wm-num:first-child{box-shadow:none}
.wm-num b{font-weight:400}
.wm-num b{font-weight:400;font-size:var(--type-title-size,1.625rem);--lh:var(--lead-title);line-height:var(--lead-title);font-variant-numeric:tabular-nums}
.wm-num.is-goal b{color:var(--signal-ink,var(--signal))}
.wm-num span{font-size:var(--type-ui-size,.75rem);--lh:var(--lead-ui);line-height:var(--lead-ui);color:var(--ink-2)}
@media (max-width:600px){
  .wm-nums-row{grid-template-columns:repeat(2,1fr)}
  .wm-num:nth-child(3){box-shadow:inset 0 1px var(--line)}
  .wm-num:nth-child(4){box-shadow:inset 1px 0 var(--line),inset 0 1px var(--line)}
}
/* THE APPENDIX: shut until pressed. The press is a label-role control, 6 + 15 + 6 = 27. */
.wm-appx-btn{display:inline-flex;align-items:baseline;gap:9px;margin:15px 0 0;padding:6px 0;border:0;background:none;
  cursor:pointer;font:inherit;font-size:var(--type-label-size,.75rem);line-height:var(--lead-ui,15px);
  letter-spacing:var(--track-caps,.12em);text-transform:uppercase;font-variation-settings:"GEOM" 100;color:var(--ink);
  transition:color var(--dur-fast,140ms)}
.wm-appx-btn:hover{color:var(--ink-2)}
.wm-appx-btn i{font-style:normal;letter-spacing:0;font-variant-numeric:tabular-nums}
/* No full-bleed: breaking the page out of the column pushed its wider demos past the
   viewport, where overflow clipped them. It stays in the column and scrolls its own
   overflow instead. */
.wm-body{position:relative;overflow-x:auto}
.wm-foot{padding:72px 0 48px;color:var(--ink-3);font-size:.75rem;
  border-top:1px solid var(--line);margin-top:64px;max-width:70ch}
/* The colophon: the house wordmark, scanned and packed with prose by letterbox.js
   (ported from wordmark.nyc). It is the last thing on the page for the same reason
   the 6 is the first -- the system signing its own document in its own face. */
/* THE COLOPHON MUST NEVER BE CLIPPED. Stated three times, on purpose: the canvas is
   deliberately taller than its box, so any ancestor that starts clipping silently
   decapitates the effect and it looks like a rendering bug rather than a CSS one.
   If you are adding overflow:hidden to a wrapper, it does not belong on this chain. */
.wm{overflow:visible}
.wm-main{overflow:visible}
.wm-lb{margin:12vh 0 0;padding:0;overflow:visible;position:relative;cursor:crosshair;
  /* flow-root, and it is load-bearing: with no border or padding here the canvas's
     negative top margin COLLAPSES with this element's own, which drags the box up
     instead of hanging the canvas above it -- the bleed silently becomes 0 and the
     glyphs clip again. A block formatting context stops the collapse, and unlike
     overflow:hidden it clips nothing. Do not "simplify" this away. */
  display:flow-root}
/*  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .
 *
 *   YOU FOUND THE COLOPHON.
 *
 *   The wordmark below is not an image and not a font rendering. It is the word
 *   WORDMARK drawn at display size on an offscreen canvas, scanned row by row for
 *   runs of ink, and every run packed with prose -- Jerome K. Jerome, "Three Men
 *   in a Boat", 1889, public domain -- until the next glyph will not fit.
 *
 *   Push your cursor into it. The letters scatter and swell, and they are allowed
 *   to leave: NOTHING here clips to the box (see --lb-bleed above; there is no
 *   overflow:hidden on this rule, and that absence is deliberate). Hold the mouse
 *   down and the field gets stronger.
 *
 *   A seeded sixth of the glyphs fade to the signal hue on five phase groups.
 *   Seeded, not random -- resize the window and the same sixth comes back, because
 *   the pattern belongs to the wordmark rather than to when you loaded the page.
 *
 *   The knobs are the config this page passes to the primitive (src/letterbox.js,
 *   inlined below):  speckle.share (1/6) . speckle.groups (5) . speckle.speed (~4s)
 *   fillSize (10px) . minFillSize (6px) . axes (SHRP 0-100)
 *
 *   `hdr` is the glow. On an HDR display, in a browser with WebGPU (Chrome), the glyphs
 *   are painted by the GPU instead of Canvas 2D, which clamps every colour at white and
 *   has nowhere brighter to go; a seeded sixth of them flare past the page's white and
 *   settle back. Safari and SDR screens get the Canvas 2D letterbox they have always
 *   had, and `?hdr` on the URL forces the GPU path on any screen. The glyphs are the
 *   font's own rasters, drawn at each size they are shown at, not one picture shrunk.
 *
 *   It is the same engine as the footer on wordmark.nyc, which runs two canvases so
 *   that work images can sit between the layers -- the primitive's `layers` option.
 *   There are no images here, so this one stays on a single canvas and computes the
 *   colour per glyph instead (`speckle`).
 *
 *   -- built by hand, in the open, with the same six laws the page argues for.
 *
 *  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  */
/* Nothing below this rule. The canvas is sized to the letterforms exactly, then grown
   by --lb-bleed and pulled back by the same amount -- so the document ends on the
   wordmark's last row and the scroll has nowhere further to go, while the glyphs still
   have somewhere to fly. */
.wm-lb canvas{display:block;margin:calc(-1 * var(--lb-bleed, 0px)) 0 0;
  background:transparent;
  /* The canvas does no hit-testing. It overhangs the content above it by --lb-bleed,
     and a transparent element that swallows clicks over half a page of text is a bug
     waiting to be reported; letterbox.js tracks the cursor on `window` instead, which
     also means the glyphs start reacting as you approach from above the box. */
  pointer-events:none}
.wm-foot a{color:var(--ink-2)}

/* The page sits on the columns right of the rail; its edges are the grid's margin, not a
   padding of its own. Below 1024 -- where the columns go to 12 -- the rail becomes a
   horizontal scroller pinned to the top, because a fixed column would eat the width the
   demos need: it breaks out of the margin to both window edges, and the content takes all 12. */
.wm-main{min-width:0;padding:0}
.wm-tray,.wm-tray-scrim,.wm-tray-edge{display:none}   /* the phone tray (#111): the phone block below shows it; this rule comes first so that one wins */
@media (max-width:1023px){
  .wm-pan{grid-column:1 / -1;grid-row:auto}
  /* the rail is a top bar here, and a bar that stops at the end of the sections would
     stop being a bar -- display:contents takes the wrapper back out of the layout */
  .wm-railcol{display:contents}
  /* No backdrop-filter. A sticky blur re-filters everything behind it on EVERY scroll
     frame, and behind this one is a 59,000px document -- the most expensive thing on
     the page, buying a frosting nobody asked for. An opaque ground is what the blur
     was faking anyway. */
  .wm-rail{position:sticky;top:10px;height:auto;width:auto;grid-column:1 / -1;grid-row:1;
    margin-inline:calc(-1 * var(--grid-margin));margin-top:10px;   /* 10 down: the tray's shut band (#111) has the top edge, and the bar is whole under it; pulled open, the tray covers the bar (Mark, 2026-10-13) */
    background:var(--bg);
    border-bottom:1px solid var(--line)}
  .wm-axis{width:auto;margin-left:0;max-height:none;overflow-x:auto;overflow-y:hidden}
  .wm-axis-in{display:flex;gap:0;padding:0 24px}
  .wm-axis-in::before,.wm-axis-in::after,.wm-rail-foot{display:none}
  .wm-grp{margin:0;display:flex;align-items:center;flex:0 0 auto}
  .wm-lvl1{display:none}
  .wm-lvl0{padding:14px 15px}
  .wm-lvl0::before,.wm-lvl0.on::before{display:none}
  /* THE TRAY (#111; Mark, 2026-10-13: "ALWAYS ... like the font-proofer mobile style tray"). A phone has
     no keyboard, so G and L are tiles in a sheet at the TOP edge of the screen, always: font-proofer's
     faces sheet (its D, the side sheet) turned to the top. Shut, its bottom 10px is a continuous surface
     band across the screen, over the bar, and EACH TILE SLIDES 12 DOWN so its own bottom edge is the band,
     its letter further (--shift, measured by the script: the glyph's ink middle onto the band's), so the
     band cuts the G and the L through their middles; the words stay out of the band until it opens. A tap
     or a pull on the band opens it; the scrim (ink at 32%, in with the open fraction) takes the tap that
     shuts. One transform, --tray-p the open fraction. The shell's overlay wiring takes the two tiles like
     the sheet's caps, so the pressed state is one state. Desktop shows nothing. */
  .wm-tray{--tray-p:0;--tray-h:75px;--tray-peek:10px;--tray-ease:cubic-bezier(.2,0,0,1);
    position:fixed;z-index:97;top:0;left:0;right:0;height:var(--tray-h);box-sizing:border-box;padding:12px var(--grid-margin);
    display:grid;grid-template-columns:repeat(12,minmax(0,1fr));column-gap:var(--grid-gutter);   /* ON THE GRID (Mark, 2026-10-13): the page's twelve columns, a tile three of them */
    isolation:isolate;touch-action:pan-x;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;
    translate:0 calc((1 - var(--tray-p)) * (var(--tray-peek) - var(--tray-h)));
    transition:translate var(--dur-layout,300ms) var(--tray-ease)}
  .wm-tray.is-drag,.wm-tray.is-drag *,.wm-tray.is-drag::after,.wm-tray.is-drag ~ .wm-tray-scrim{transition:none}
  .wm-tray::after{content:"";position:absolute;inset:0;z-index:-1;background:var(--surface,var(--bg-elevated));
    box-shadow:0 2px 12px rgb(0 0 0 / calc(var(--tray-shadow,.18) * var(--tray-p)));transition:box-shadow var(--dur-layout,300ms) var(--tray-ease)}
  /* the tile: the key's look at a tile's size, 51 tall (17 lines): the letter on a title line (30) over the word on a label line (15), 3 above and 3 below */
  .wm-tray .wm-tray-tile{display:flex;flex-direction:column;align-items:flex-start;justify-content:center;grid-column:span 3;height:51px;min-width:0;margin:0;padding:0 12px;
    border:0;border-radius:var(--radius,6px) var(--radius,6px) calc(var(--tray-p) * var(--radius,6px)) calc(var(--tray-p) * var(--radius,6px));   /* shut, the bottom corners are square: the band cuts the tile, it does not round inside it (Mark, 2026-10-13) */
    background:var(--bg);color:var(--ink-2);text-align:left;font:inherit;line-height:15px;
    --shift:0px;translate:0 calc((1 - var(--tray-p)) * 12px);clip-path:inset(-6px -6px calc(var(--tray-p) * -4px) -6px);   /* clips on its bottom only, shut: what slides past the band never paints on the bar */
    transition:translate var(--dur-layout,300ms) var(--tray-ease),border-radius var(--dur-layout,300ms) var(--tray-ease),color var(--dur-fast,140ms) var(--ease),background-color var(--dur-fast,140ms) var(--ease)}
  .wm-tray .wm-tray-tile[aria-pressed="true"]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
  .wm-tray-tile b{display:block;font-size:var(--type-title-size,1.625rem);line-height:var(--lead-title,30px);font-weight:600;font-variation-settings:"GEOM" 100;
    translate:0 calc((1 - var(--tray-p)) * var(--shift));transition:translate var(--dur-layout,300ms) var(--tray-ease)}
  .wm-tray-tile span{display:block;font-size:.75rem;line-height:15px;opacity:var(--tray-p);transition:opacity var(--dur-layout,300ms) var(--tray-ease)}
  /* the pull zone, shut only: the band and 24px more, over the bar's top; a tap on it goes to what is under it (the script hands it on) */
  .wm-tray-edge{display:block;position:fixed;z-index:96;top:0;left:0;right:0;height:34px;touch-action:pan-x;-webkit-touch-callout:none}
  .wm-tray.open ~ .wm-tray-edge,.wm-tray-edge[hidden]{display:none}
  .wm-tray-scrim{--tray-p:0;display:block;position:fixed;inset:0;z-index:96;background:var(--ink);opacity:calc(.32 * var(--tray-p));pointer-events:none;transition:opacity var(--dur-layout,300ms) var(--tray-ease)}
  .wm-tray-scrim.on{pointer-events:auto}
  @media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .wm-tray::after{--tray-shadow:.5}}
  :root[data-theme="dark"] .wm-tray::after{--tray-shadow:.5}
  .wm-head{padding:32px 0 0;min-height:0}
  /* THE PHONE HERO (Mark's phone, 2026-10-11: "why is there paragraphs on the six"). The 6 is
     not a full-screen watermark here: it has the headline's region -- half a screen, top-aligned,
     run off the right -- and the dek and the counts come below it in flow. */
  .wm-stack{min-height:50svh}
  .wm-six{height:calc(50svh + 32px);top:0;transform:none;right:-18vw}
  .wm-bendlbl{right:1.3em}   /* inside the corner: at 38px the label at .35em sat on the leg itself */
  /* WebKit (every iOS browser) does not take the two-value overflow, so `visible clip` on the
     header clipped both ways and the 6's handles stopped at the column's left edge (Mark's phone,
     2026-10-11). No clip on the header there; the 6 clips itself to the header's 4svh overrun. */
  @supports (-webkit-touch-callout:none){.wm-head{overflow:visible} .wm-six{clip-path:inset(0 0 0 0)}
  /* Nor does WebKit take overflow-clip-margin, so the pan's page-margin allowance was 0 there and
     the 6 stopped at the column's right edge (Mark's phone, 2026-10-11: "the right trims now").
     The pan stops clipping and the crop moves out to .wm-doc, whose padding box IS the screen:
     clip, not hidden, so it is no scroll container -- the rail stays sticky and nothing can be
     panned sideways, because past the screen edge nothing is laid out at all. Not html or body:
     their overflow propagates to the viewport, where clip becomes hidden, and iOS has a history
     of letting a finger drag a hidden viewport sideways anyway. */
    .wm-pan{overflow:visible} .wm-doc{overflow-x:clip}}
  .wm-lb{margin-top:8vh}
}
/* below ~90px of statement the five labels start colliding (asc-cap is .18em);
   keep the two that teach — x and base — and let the rules speak for the rest */
@media (max-width:720px){
  .wm-mr-asc u,.wm-mr-cap u,.wm-mr-desc u{display:none}
}

/* ---- The page's own marks: colour scheme and zoom (CHROME_CSS below, scoped to .wm-chrome).
   GliffDiff's arrangement: the zoom (.wm-zoom--left) folded into one mark LEFT of the three
   theme marks, on one 27px row (.wm-theme-row), opening leftwards over its own row. Fixed, so it
   is never inside the region it zooms; its right edge is the page margin, the content's own right
   edge. One row, not the two-row stack: the poster's eyebrow runs down the same edge from 44px,
   and a second row would sit on it. Under the top bar (below 1024) themeStack.js's data-below
   writes --stack-top from the bar. On a phone the shell's script makes it the vertical stack
   (themeSwitch.css), which places itself. The chips read --text*; the page writes --ink*. */
.wm-chrome{--text:var(--ink);--text-muted:var(--ink-2);--text-dim:var(--ink-3);--border:var(--line);
  --zoom-ground:var(--bg)}
/* the marks' alpha ink is rgba(var(--text-rgb), a): the page's ink as channels, oklch 93.10% and
   20.02% with no chroma (232 and 22); mirrors --ink, since rgb() needs bare channels */
.wm-chrome{--text-rgb:232,232,232}
@media (prefers-color-scheme: light){:root:not([data-theme="dark"]) .wm-chrome{--text-rgb:22,22,22}}
:root[data-theme="light"] .wm-chrome{--text-rgb:22,22,22}
/* On the page's ground, with a halo of it (a shadow, so the row stays 27 and on its edge): the
   row floats over the content column as the page scrolls, and marks over running text read as
   part of it. */
.wm-chrome .wm-theme-row{position:fixed;z-index:95;top:var(--stack-top);right:var(--grid-margin);
  background:var(--bg);box-shadow:0 0 0 var(--spacing-02,6px) var(--bg)}

/* ---- The overlays' keys, drawn as caps. The keys are buttons as well, so a phone without a
   keyboard can press them; the Grid chapter's try-it card is where they are offered (Mark: "not
   teased at the top of the page"), and the wiring below takes every .wm-key[data-overlay]. */
/* On a phone the vertical stack rests at the top right, where the eyebrow begins, so the eyebrow
   starts under the stack (its 138px at rest, from 6px under the bar). */
.wm:has(.wm-theme-stack--vertical) .wm-eyebrow{top:156px}
.wm-key{display:inline-block;box-sizing:border-box;min-width:18px;height:18px;margin:0 1px;padding:0 5px;
  vertical-align:baseline;font:inherit;font-size:.75rem;line-height:15px;font-weight:600;
  font-variation-settings:"GEOM" 100;color:var(--ink-2);background:none;cursor:pointer;
  border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;transition:color var(--dur-fast,140ms) var(--ease, cubic-bezier(.2,.7,.2,1)),border-color var(--dur-fast,140ms) var(--ease, cubic-bezier(.2,.7,.2,1))}
.wm-key:hover{color:var(--ink);border-color:var(--ink-3)}
.wm-key[aria-pressed="true"]{color:var(--bg);background:var(--ink);border-color:var(--ink)}
@media (prefers-reduced-motion:reduce){.wm-wip,.wm-lvl0,.wm-lvl1,.wm-key,.wm-axis-in::after,.wm-tray,.wm-tray *,.wm-tray::after,.wm-tray-scrim{transition:none}}   /* after the rules it overrides */

/* ---- The overlays, G and L: ONE layer, the content column's (Mark, 2026-10-08: "i want the
   baseline grid and columns to work accurately with the new live area non-native zoom"). It is
   position:fixed in .wm-pan -- the zoom target's scroll parent, never inside the zoomed <main> --
   and the shell sizes it to what is VISIBLE of <main> (its box, cut to the pan's and the
   viewport's), so it is never bigger than the window at any zoom: at 400% a layer as tall as
   <main> was the memory Mark saw. Both drawings are repeating gradients on that one box, their
   pitch and phase read off <main> in screen px: the lines every --bl x zoom from <main>'s top,
   the columns the content's own (18 right of the rail from 1024, 12 below), each column + gutter
   x zoom from <main>'s left. So at 130% they are 3.9px and the zoomed columns, on the same text
   as at 100%, the rail gets nothing, and there is one set, not the page's 24 plus the content's.
   No DOM per line or per column, no canvas, contain: strict, no will-change. */
.wm-ov{position:fixed;left:0;top:0;width:0;height:0;z-index:2147483646;pointer-events:none;contain:strict;
  display:none;background-repeat:repeat}
.wm-show-cols .wm-ov,.wm-show-lines .wm-ov{display:block}
"""

# No cap. There was one (7), on the thought that past it a page's headings stop being
# an outline and become a list -- and then Color took the six ramps chapters and the rail
# showed two of them, which is worse than a long list: an index that hides entries is
# not an index. Lifted 2026-09-19; the rail scrolls as a whole now, so length costs nothing.
CHAPTER_CAP = None

# The README is 00: the prelude, so the six laws stay 01-06 and the hero's "6 laws" stays
# a count and not a lie. Chapter lines carry their numeral in its own column (<u>), so a
# title that wraps aligns under its first word, not under the number -- the README's
# headings are "1 · What you get", and the numeral is lifted out of the text for that.
# A section that lists the same chapter twice (corner-law and circles both have "The 5
# pills") shows it once.
def rail_chapter(cid, txt):
    m = re.match(r'^(\d+)\s*(?:&#183;|&#8226;|\u00b7|-)\s*(.*)$', txt)
    num, text = (m.group(1), m.group(2)) if m else ("", txt)
    return f'<a class="wm-lvl1" href="#{cid}"><u>{num}</u><span>{text}</span></a>'

def dedupe(chapters):
    seen, out = set(), []
    for cid, txt in chapters:
        key = re.sub(r'\W+', '', txt).lower()
        if key in seen: continue
        seen.add(key); out.append((cid, txt))
    return out

# A section's number: 00-06 in order, "A" for an appendix (which follows them all).
for i, s in enumerate(secs):
    s["num"] = "A" if s["sid"] in APPENDIX else f"{i:02d}"

rail = []
for s in secs:
    chapters = "".join(rail_chapter(cid, txt) for cid, txt in dedupe(s["chapters"])[:CHAPTER_CAP])
    # the appendix is named as one, its letter standing in the numeral's column
    name = f'Appendix &middot; {s["label"]}' if s["sid"] in APPENDIX else s["label"]
    href = "appendix" if s["sid"] in APPENDIX else f'o-{s["sid"]}'   # the opener (header), not the body: #s-<sid> starts past the chapter's number
    rail.append(
        f'<div class="wm-grp"><a class="wm-lvl0" href="#{href}">'
        f'<u data-d="{s["num"][-1]}">{s["num"]}</u>{name}</a>{chapters}</div>')
rail = "".join(rail)

def numbers_html(sid):
    """The opener's numbers figure: value over caption, one row, side by side (.wm-baselines)."""
    rows = NUMBERS.get(sid)
    if not rows:
        return ""
    cells = "".join(f'<div class="wm-num{" is-goal" if goal else ""}"><b>{v}</b><span>{c}</span></div>'
                    for v, c, goal in rows)
    return (f'<figure class="wm-nums"><figcaption>By the numbers</figcaption>'
            f'<div class="wm-nums-row wm-baselines">{cells}</div></figure>')

body_parts = []
for s in secs:
    # THE OPENER: the marker, one lede, the numbers. The page below it starts with its first
    # chapter -- a page's own h1 is gone or demoted (build_section), so nothing stutters.
    sid = s["sid"]
    stage = ' data-nosnap data-stage' if sid in OFF_LINE else ''
    body = f'<div class="wm-body" id="s-{sid}"{stage}>{s["html"]}</div>'
    # THE OPENER, two columns (proposal v2, variant 1): kicker over name in the left four columns, the lede
    # in the title role in the right six, first baselines shared; the section's numeral, one digit, p4,
    # hung right-aligned into the column before the text with its ink on the column edge (--dt) and its
    # baseline on the name's.
    digit = s["num"][-1]
    head = (f'<div class="wm-open{" wm-open--wide" if sid in APPENDIX else ""}"><div class="wm-open-l">'
            f'<p class="wm-kick"><span class="wm-kick-t">{KICKERS.get(sid, "")}</span>'
            + ('' if sid in APPENDIX else f'<span class="wm-dg" data-d="{digit}" data-baseline="free"><span>{digit}</span></span>') + '</p>'
            # the appendix's NAME is the word "Appendix", big and grey (Mark, 2026-10-11: "drop 'who
            # uses what', make it a normal column width at a big size"); the section's label stays in the rail
            + (f'<h1 class="wm-mark wm-dg--word">Appendix</h1>' if sid in APPENDIX else f'<h1 class="wm-mark">{s["label"]}</h1>')
            + f'{FLEURON}</div>'
            f'<p class="wm-open-r wm-lede">{LEDES.get(sid, s["lede"])}</p></div>{numbers_html(sid)}')
    if sid in APPENDIX:
        # shut until pressed: the Collapse primitive's box (collapse.css), measured by the
        # shell's script below rather than Collapse.tsx, since this page has no React
        body_parts.append(f"""
<section class="wm-sec wm-appx" id="appendix">
  <header class="wm-sec-head" id="o-{sid}">{head}
    <button type="button" class="wm-appx-btn" aria-expanded="false" aria-controls="appx-body"><span>Show the usage map</span><i aria-hidden="true">+</i></button></header>
  <div class="wm-collapse" id="appx-body" style="max-height:0px;visibility:hidden" inert><div>{body}</div></div>
</section>""")
    else:
        body_parts.append(f"""
<section class="wm-sec">
  <header class="wm-sec-head" id="o-{sid}">{head}</header>
  {body}
</section>""")

# Each source page styled its own <body> — max-width, auto margins, page padding, a
# background. Scoped, those land on the section wrapper and centre the content inside a
# column that no longer matches the shell's left-aligned headings. Neutralise the page
# furniture only; everything inside the section keeps its own layout untouched.
# Only the page BACKGROUND and min-height are neutralised. Each page keeps its own
# max-width, margins and padding, because it was composed for a full viewport and its
# internal proportions depend on that — the section runs full-bleed below its heading
# rather than being squeezed into the shell's column.
resets = "\n".join(
    # overflow visible too: a page's own overflow-x:auto (motion's) clipped the hang column's labels
    f"#s-{s['sid']}{{max-width:none;margin:0;padding:0;background:none;min-height:0;"
    f"display:block;place-items:normal;width:auto;overflow:visible}}" for s in secs)

# Only the type page wraps its content in a fixed 1000px column; the rest flow at body
# width. Release that one too, so all six share the shell's column rather than stacking
# six different measures down the page.
resets += "\n#s-type>.wrap{max-width:none;margin:0;padding:0;width:auto}"
resets += ("\n#s-corners .grid.g3,#s-circles .grid.g3,#s-space .grid.g3{grid-template-columns:repeat(auto-fit,minmax(430px,1fr))}")

css_parts = "\n".join(f"/* ===== {s['sid']} ===== */\n{s['css']}" for s in secs) + \
            "\n/* ===== page-furniture resets ===== */\n" + resets
js_parts  = "\n".join(s["js"] for s in secs if s["js"].strip())

HERO_TMPL = """
(function(){
  var svg=document.getElementById('wm6'); if(!svg||!svg.createSVGPoint) return;
  var CMDS=__SIX__, NS='http://www.w3.org/2000/svg';
  function mk(t,cls){var e=document.createElementNS(NS,t);if(cls)e.setAttribute('class',cls);return e}
  function se(x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
  var P=[],K=[];
  CMDS.forEach(function(c){var op=c[0];
    if(op==='M'||op==='L'){P.push({x:c[1],y:c[2],on:1});K.push({op:op,i:[P.length-1]});}
    else if(op==='C'){P.push({x:c[1],y:c[2],on:0});P.push({x:c[3],y:c[4],on:0});
      P.push({x:c[5],y:c[6],on:1});K.push({op:'C',i:[P.length-3,P.length-2,P.length-1]});}
    else K.push({op:'Z',i:[]});});
  function d(){return K.map(function(k){if(k.op==='Z')return 'Z';
    return k.op+k.i.map(function(i){return P[i].x+' '+P[i].y}).join(' ');}).join('')}
  var fillG=mk('g'),combG=mk('g','wm6-combg');
  svg.appendChild(fillG);svg.appendChild(combG);
  var path=mk('path','wm6-path');svg.appendChild(path);
  var chev=mk('path','wm6-chev');svg.appendChild(chev);
  function onBefore(j){for(var t=j-1;t>=0;t--){if(K[t].i.length)return K[t].i[K[t].i.length-1]}return 0}
  var stems=[];K.forEach(function(k,j){if(k.op!=='C')return;
    stems.push([onBefore(j),k.i[0]]);stems.push([k.i[2],k.i[1]]);});
  var stemEls=stems.map(function(){var l=mk('line','wm6-h');svg.appendChild(l);return l});
  var nodeEls=P.map(function(p){var e;
    if(p.on){e=mk('rect','wm6-on');e.setAttribute('width',14);e.setAttribute('height',14);}
    else{e=mk('circle','wm6-off');e.setAttribute('r',7);}
    svg.appendChild(e);return e});
  var SEGJ=[],SEGC=[],ci=0;
  K.forEach(function(k,j){if(k.op==='Z'){ci++;return}
    if(k.op==='C'){SEGJ.push(j);SEGC.push(ci);}});
  var TN=9,NT=SEGJ.length*TN;
  var teeth=[],B=[];
  for(var t3=0;t3<NT;t3++){var l=mk('line');combG.appendChild(l);teeth.push(l);
    B.push({x:0,y:0,ox:0,oy:0,c:SEGC[Math.floor(t3/TN)]});}
  // contour ranges + fill quads between neighbouring teeth of the same contour
  var ranges={};B.forEach(function(b,i){if(!(b.c in ranges))ranges[b.c]={s:i,e:i};ranges[b.c].e=i;});
  var quads=[];
  Object.keys(ranges).forEach(function(c){for(var i=ranges[c].s;i<ranges[c].e;i++){
    var pg=mk('polygon','wm6-fill');pg.setAttribute('opacity',0);fillG.appendChild(pg);
    quads.push({el:pg,a:i,b:i+1});}
    // close the seam: the contour's last tooth back to its first
    var pw=mk('polygon','wm6-fill');pw.setAttribute('opacity',0);fillG.appendChild(pw);
    quads.push({el:pw,a:ranges[c].e,b:ranges[c].s});});
  function contours(){var cs=[],cur=[];
    K.forEach(function(k){if(k.op==='Z'){if(cur.length)cs.push(cur);cur=[];return}
      if(k.op==='M'&&cur.length){cs.push(cur);cur=[];}
      k.i.forEach(function(i){if(P[i].on)cur.push(i)});});
    if(cur.length)cs.push(cur);return cs}
  function areas(){return contours().map(function(c){var A=0;
    for(var i=0;i<c.length;i++){var a=P[c[i]],b=P[c[(i+1)%c.length]];A+=a.x*b.y-b.x*a.y}
    return A/2})}
  var AR=[];
  function comb(){AR=areas();var ti=0;
    var big=0;AR.forEach(function(A,i){if(Math.abs(A)>Math.abs(AR[big]))big=i});
    var flip=AR.map(function(A,i){var f=A>0?-1:1;return i===big?f:-f});
    SEGJ.forEach(function(j,si){var f=flip[SEGC[si]]||1;
      var k=K[j],a=P[onBefore(j)],b=P[k.i[0]],c=P[k.i[1]],e=P[k.i[2]];
      var x1=3*(b.x-a.x),y1=3*(b.y-a.y),x2=3*(c.x-b.x),y2=3*(c.y-b.y),x3=3*(e.x-c.x),y3=3*(e.y-c.y);
      for(var s2=0;s2<TN;s2++){var t=s2/(TN-1),mt=1-t;
        var dx=mt*mt*x1+2*mt*t*x2+t*t*x3, dy=mt*mt*y1+2*mt*t*y2+t*t*y3;
        var ddx=2*(mt*(x2-x1)+t*(x3-x2)), ddy=2*(mt*(y2-y1)+t*(y3-y2));
        var px=mt*mt*mt*a.x+3*mt*mt*t*b.x+3*mt*t*t*c.x+t*t*t*e.x;
        var py=mt*mt*mt*a.y+3*mt*mt*t*b.y+3*mt*t*t*c.y+t*t*t*e.y;
        var sp=Math.sqrt(dx*dx+dy*dy)||1;
        var kap=Math.abs((dx*ddy-dy*ddx)/(sp*sp*sp));
        var len=Math.min(110,kap*9000)*f;
        var bb=B[ti++];bb.x=px;bb.y=py;bb.ox=-dy/sp*len;bb.oy=dx/sp*len;}});}
  // the comb breathes: populate clockwise from each contour's origin, pause on the
  // full configuration, retract home, rest. A drag holds it out -- never edit blind.
  var POP=900,HOLD=1800,RET=900,HIDE=1100,CYC=POP+HOLD+RET+HIDE;
  var t0=performance.now(),drag=-1;
  function factor(u,now,c){
    if(drag>=0)return 1;
    var ph=(now-t0-(c||0)*650)%CYC;if(ph<0)ph+=CYC;
    if(ph<POP){return se((se(ph/POP)*1.18-u)/0.18)}
    ph-=POP;if(ph<HOLD)return 1;
    ph-=HOLD;if(ph<RET){return 1-se((se(ph/RET)*1.18-u)/0.18)}
    return 0}
  function applyComb(now){
    var i,n,u,f,b,tx,ty;
    for(i=0;i<NT;i++){b=B[i];var r=ranges[b.c];n=r.e-r.s;
      u=n?(i-r.s)/n:0;
      if((AR[b.c]||0)<=0)u=1-u;   // sweep visually clockwise on every contour
      f=factor(u,now,b.c);         // contours take turns: the counter trails a beat
      tx=b.x+b.ox*f;ty=b.y+b.oy*f;
      var l=teeth[i];
      l.setAttribute('x1',b.x);l.setAttribute('y1',b.y);
      l.setAttribute('x2',tx);l.setAttribute('y2',ty);
      b.fx=tx;b.fy=ty;b.f=f;}
    quads.forEach(function(q){var a=B[q.a],c=B[q.b];
      var mag=Math.max(Math.hypot(a.ox,a.oy),Math.hypot(c.ox,c.oy))/110;
      var op=Math.min(a.f,c.f)*Math.pow(mag,1.6)*.45;
      q.el.setAttribute('points',a.x+','+a.y+' '+c.x+','+c.y+' '+c.fx+','+c.fy+' '+a.fx+','+a.fy);
      q.el.setAttribute('opacity',op.toFixed(3));});}
  function chevPos(){var cs=contours();if(cs.length<2)return null;
    var best=null,bA=1e18;
    cs.forEach(function(c,i){var A=Math.abs(AR[i]||0);if(A<bA){bA=A;best=c}});
    var mx=0,my=0;best.forEach(function(i){mx+=P[i].x;my+=P[i].y});
    return{x:mx/best.length,y:my/best.length}}
  function paint(){path.setAttribute('d',d());
    stems.forEach(function(st,k2){var l=stemEls[k2];
      l.setAttribute('x1',P[st[0]].x);l.setAttribute('y1',P[st[0]].y);
      l.setAttribute('x2',P[st[1]].x);l.setAttribute('y2',P[st[1]].y);});
    P.forEach(function(p,i){var e=nodeEls[i];
      if(p.on){e.setAttribute('x',p.x-7);e.setAttribute('y',p.y-7);}
      else{e.setAttribute('cx',p.x);e.setAttribute('cy',p.y);}});
    comb();
    var cp=chevPos();
    if(cp){var w=46,h=26;
      chev.setAttribute('d','M'+(cp.x-w/2)+' '+(cp.y-h/2)+'L'+cp.x+' '+(cp.y+h/2)+'L'+(cp.x+w/2)+' '+(cp.y-h/2));}}
  paint();
  // start mid-HOLD so a still frame (hidden tab, screenshot) shows the configuration
  t0=performance.now()-POP-200;
  applyComb(performance.now());
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(!reduce){(function tick(){applyComb(performance.now());requestAnimationFrame(tick)})();}
  window.__wm6={chev:chev,svg:svg};
  var hist=[];
  function snap(){return P.map(function(p){return{x:p.x,y:p.y,on:p.on}})}
  addEventListener('keydown',function(ev){
    if((ev.metaKey||ev.ctrlKey)&&!ev.shiftKey&&(ev.key==='z'||ev.key==='Z')){
      if(hist.length){P=hist.pop();paint();applyComb(performance.now());ev.preventDefault();}}});
  function loc(ev){var pt=svg.createSVGPoint();pt.x=ev.clientX;pt.y=ev.clientY;
    return pt.matrixTransform(svg.getScreenCTM().inverse())}
  /* A finger is not a cursor, so touch takes its own path and the pointer handlers leave it
     alone. On a phone the 6 sits UNDER the headline, which is z-index 4 above it: the words and
     the h1's own box take the touch, and a node was only reachable through the few gaps between
     letters. Nodes are also 14 units, a few screen px at phone scale -- smaller than any fingertip.
     So a touch anywhere is tested against the drawing itself: the nearest node within a finger's
     radius is grabbed, the touch is cancelled so the page cannot scroll under the drag, and a
     touch that lands on no node does nothing at all, which leaves it a scroll. */
  nodeEls.forEach(function(e,i){
    e.addEventListener('pointerdown',function(ev){if(ev.pointerType==='touch')return;
      hist.push(snap());if(hist.length>120)hist.shift();
      drag=i;e.classList.add('drag');e.setPointerCapture(ev.pointerId);ev.preventDefault();});
    e.addEventListener('pointermove',function(ev){if(drag!==i||ev.pointerType==='touch')return;
      var q=loc(ev);P[i].x=Math.round(q.x);P[i].y=Math.round(q.y);paint();applyComb(performance.now());});
    e.addEventListener('pointerup',function(ev){if(ev.pointerType==='touch')return;
      drag=-1;t0=performance.now()-POP;e.classList.remove('drag');});
    e.addEventListener('lostpointercapture',function(ev){if(ev.pointerType==='touch')return;
      drag=-1;t0=performance.now()-POP;e.classList.remove('drag');});
  });
  var head=svg.closest('.wm-head'),FINGER=20,tid=null,gx=0,gy=0;
  function nearest(x,y){
    var hb=head.getBoundingClientRect(),sb=svg.getBoundingClientRect(),best=-1,bd=FINGER*FINGER;
    // only what is on screen: the header crops the 6 below, the screen crops it right
    if(y<sb.top||y>Math.min(sb.bottom,hb.bottom)||x<0||x>innerWidth)return -1;
    var m=svg.getScreenCTM();if(!m)return -1;
    for(var i=0;i<P.length;i++){var nx=m.a*P[i].x+m.c*P[i].y+m.e,ny=m.b*P[i].x+m.d*P[i].y+m.f;
      var dd=(nx-x)*(nx-x)+(ny-y)*(ny-y);if(dd<bd){bd=dd;best=i}}
    return best}
  function release(){if(drag<0)return;nodeEls[drag].classList.remove('drag');
    drag=-1;tid=null;t0=performance.now()-POP;}
  // passive:false is the point: only a cancelable touchstart can keep the page from scrolling
  document.addEventListener('touchstart',function(ev){
    if(drag>=0||ev.touches.length!==1)return;
    var tg=ev.target;if(tg.closest&&tg.closest('.wm-rail,.wm-chrome,a,button,input'))return;
    var t=ev.changedTouches[0],i=nearest(t.clientX,t.clientY);if(i<0)return;
    ev.preventDefault();
    hist.push(snap());if(hist.length>120)hist.shift();
    // the grabbed node takes the hover state and the comb holds out, as under a cursor
    drag=i;tid=t.identifier;nodeEls[i].classList.add('drag');applyComb(performance.now());
    // keep the grab offset: the node stays where it was under the finger instead of jumping to it
    var m=svg.getScreenCTM();gx=t.clientX-(m.a*P[i].x+m.c*P[i].y+m.e);gy=t.clientY-(m.b*P[i].x+m.d*P[i].y+m.f);},{passive:false});
  document.addEventListener('touchmove',function(ev){if(drag<0)return;
    for(var k=0;k<ev.changedTouches.length;k++){var t=ev.changedTouches[k];if(t.identifier!==tid)continue;
      ev.preventDefault();var q=loc({clientX:t.clientX-gx,clientY:t.clientY-gy});P[drag].x=Math.round(q.x);P[drag].y=Math.round(q.y);
      paint();applyComb(performance.now());}},{passive:false});
  document.addEventListener('touchend',function(ev){
    for(var k=0;k<ev.changedTouches.length;k++)if(ev.changedTouches[k].identifier===tid)release();});
  document.addEventListener('touchcancel',release);
})();
(function(){
  var svg=document.getElementById('wmbend'); if(!svg) return;
  var NS='http://www.w3.org/2000/svg';
  function mk(t,c){var e=document.createElementNS(NS,t);if(c)e.setAttribute('class',c);return e}
  function se(x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
  // 100 units per em: a 1em svg that is nearly all corner, so the rule can shorten until the leg meets the chevron
  var W=100,SW=7.2,R=85,xv=W-SW/2,hy=SW/2,x1=xv-R,cy=hy+R,H=300;
  var STEM=.088;   // Cal Sans I at GEOM 100, wght 400: its stem as a fraction of the em (see position)
  var NC=40,NF=10,total=NF+NC+NF;
  function corner(mode){var pts=[],i,t;
    for(i=0;i<NC;i++){t=i/(NC-1);
      if(mode===1){pts.push(t<0.5?[x1+R*(t*2),hy]:[xv,hy+R*((t-0.5)*2)]);}
      else if(mode===2){var th=t*Math.PI/2;pts.push([x1+R*Math.sin(th),cy-R*Math.cos(th)]);}
      else{var n=2.2974,th2=t*Math.PI/2;
        pts.push([x1+R*Math.pow(Math.sin(th2),2/n),cy-R*Math.pow(Math.cos(th2),2/n)]);}}
    return pts}
  function flats(pts){var out=[],i;
    for(i=0;i<NF;i++)out.push([x1*(i/NF),hy]);
    out=out.concat(pts);
    for(i=1;i<=NF;i++)out.push([xv,cy+Math.max(20,H-cy)*(i/NF)]);
    return out}
  var MODES=[corner(0),corner(1),corner(2)];
  var LBL=['G2 · curvature','G0 · position','G1 · tangent'];
  var quads=[];for(var q2=0;q2<total-1;q2++){var pg=mk('polygon','wmb-fill');svg.appendChild(pg);quads.push(pg)}
  var TEETH=[];for(var i2=0;i2<total;i2++){var l2=mk('line','wmb-tooth');svg.appendChild(l2);TEETH.push(l2)}
  var path=mk('path','wmb-path');svg.appendChild(path);
  var lbl=document.getElementById('wmbendlbl');
  function render(pts,ff){
    path.setAttribute('d','M'+pts.map(function(p){return p[0].toFixed(1)+' '+p[1].toFixed(1)}).join('L'));
    var tips=[],lens=[],fs=[],n=pts.length;
    for(var i=0;i<n;i++){
      var a=pts[Math.max(0,i-1)],b=pts[i],c=pts[Math.min(n-1,i+1)];
      var ux=c[0]-a[0],uy=c[1]-a[1],ul=Math.sqrt(ux*ux+uy*uy)||1;
      var ax=b[0]-a[0],ay=b[1]-a[1],bx=c[0]-b[0],by=c[1]-b[1];
      var la=Math.sqrt(ax*ax+ay*ay),lb=Math.sqrt(bx*bx+by*by),
          lc=Math.sqrt((c[0]-a[0])*(c[0]-a[0])+(c[1]-a[1])*(c[1]-a[1]));
      var kap=(la&&lb&&lc)?2*(ax*by-ay*bx)/(la*lb*lc):0;
      var len=Math.max(-95,Math.min(95,kap*4600));
      var f=ff(i/(n-1));
      var tx=b[0]+uy/ul*len*f,ty=b[1]-ux/ul*len*f;
      var t=TEETH[i];
      t.setAttribute('x1',b[0]);t.setAttribute('y1',b[1]);
      t.setAttribute('x2',tx);t.setAttribute('y2',ty);
      tips.push([tx,ty]);lens.push(Math.abs(len));fs.push(f);}
    for(var q=0;q<total-1;q++){
      var op=Math.min(fs[q],fs[q+1])*(Math.max(lens[q],lens[q+1])/95)*.8;
      var el2=quads[q];
      el2.setAttribute('points',pts[q][0]+','+pts[q][1]+' '+pts[q+1][0]+','+pts[q+1][1]+' '+tips[q+1][0]+','+tips[q+1][1]+' '+tips[q][0]+','+tips[q][1]);
      el2.setAttribute('opacity',op.toFixed(3));}}
  function position(){
    var w6=window.__wm6; if(!w6||!w6.chev.getBBox) return;
    // measure the chevron's BASE, not its marching self: getBBox + the outer svg's
    // CTM sidesteps the CSS travel, then the descender clears the whole march
    var bb; try{bb=w6.chev.getBBox()}catch(e){return}
    if(!bb.width) return;
    var m=w6.svg.getScreenCTM(); if(!m) return;
    var pt=w6.svg.createSVGPoint();
    pt.x=bb.x+bb.width/2; pt.y=bb.y; var scr=pt.matrixTransform(m);
    var l3=svg.closest('.wm-l3'); if(!l3) return;
    var st=l3.parentElement.getBoundingClientRect();
    /* THE LEG LANDS ON THE COUNTER, AND THE HEADLINE MAKES ROOM (Mark, 2026-10-09). The
       chevron lives in the 6's counter and the 6 does not move for it. Walking the leg over
       to the counter ran the stroke through SURFACE, so first the headline is scaled down --
       only as far as SURFACE. needs to clear the leg by a quarter em -- and the rule weight
       follows it (one stroke, one ratio, set below). Then the margin walks the leg over. Nothing
       is squeezed: the tail is 1em, the corner alone, so the room is always there. */
    var stack=l3.parentElement; stack.style.fontSize=''; stack.style.removeProperty('--wm-stroke'); stack.style.marginLeft='';
    var fp0=parseFloat(getComputedStyle(l3).fontSize), st0=stack.getBoundingClientRect();
    var l4=stack.querySelector('.wm-l4'), r4=document.createRange(); r4.selectNodeContents(l4.firstChild);
    var tw4=r4.getBoundingClientRect().width, ml4=parseFloat(getComputedStyle(l4).marginLeft);
    var chevX=scr.x, need=st0.left+ml4+tw4+SW/2+.25*fp0;
    /* first the headline walks left into the empty column (6 and its gutter; column 5 is the
       rail's, SIX landed on the outline when it took both) and only what is still short is scaled */
    var rs=getComputedStyle(document.documentElement), gg=parseFloat(rs.getPropertyValue('--grid-gutter'))||0,
        gm=parseFloat(rs.getPropertyValue('--grid-margin'))||0, pc=(innerWidth-2*gm-23*gg)/24;
    var hang=(pc>0&&innerWidth>1023)?pc+gg:0;   // column 6 and its gutter: the empty one, never the rail's last column
    if(need>chevX&&hang>0){var shift=Math.min(hang,need-chevX);
      stack.style.marginLeft=(-shift)+'px'; st0=stack.getBoundingClientRect(); need-=shift;}
    if(need>chevX){var sc=(chevX-SW/2-st0.left-ml4)/(tw4+.25*fp0);
      if(sc>.5)stack.style.fontSize=(fp0*sc).toFixed(2)+'px';}
    /* THE RULE WEIGHS WHAT THE LETTERS WEIGH (Mark's phone, 2026-10-11: "should feel like same
       stroke width as the letters they accompany"). A fixed 8px was a desktop number: at the
       phone's 38px headline it was twice the caps' stem. STEM is Cal Sans's own -- the ink width
       of I at GEOM 100, wght 400, 176-178 of 2000 units across the opsz range -- taken at the
       size the headline actually ends up, after the scaling above, and rounded to whole pixels
       so the bar's edges land on the pixel grid. The bend and the chevron read the bar's height
       (strokeUnits, in the gloss script), so this one number still drives all three. */
    stack.style.setProperty('--wm-stroke',Math.max(1,Math.round(STEM*parseFloat(getComputedStyle(stack).fontSize)))+'px');
    var st=stack.getBoundingClientRect(), extra=st.right-chevX-4;
    var tn=l3.firstChild, rg=document.createRange(); rg.selectNodeContents(tn);
    var fp=parseFloat(getComputedStyle(l3).fontSize), tw=rg.getBoundingClientRect().width;
    var room=st.width-parseFloat(getComputedStyle(l3).marginLeft)-tw-.38*fp-1*fp;
    if(extra>room) extra=room;
    l3.style.marginRight=(extra>0&&extra<st.width*.6)?extra+'px':'';
    var fpx=parseFloat(getComputedStyle(l3).fontSize);
    var l3r=l3.getBoundingClientRect(), barY=l3r.top+l3r.height/2;
    /* 40 stands. Shortening it to 26 did not close a gap -- it let dy grow past the
       guard below, and the stroke ran down through the paragraph to the foot of the
       page. Meeting the chevron is a real want, but it is a change to where the SVG
       ends, not to this clearance. */
    var dy=scr.y-40-barY;
    /* and the leg never runs through the dek: it stops a line above it, still on the chevron's x */
    var dek=document.querySelector('.wm-dek'); if(dek){var dt=dek.getBoundingClientRect().top-24-barY; if(dy>dt) dy=dt;}
    if(dy>fpx*.9){svg.style.height=dy+'px';H=dy*100/fpx;
      svg.setAttribute('viewBox','0 0 100 '+Math.round(H));}}
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  position();
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){position();
    if(reduce)render(flats(MODES[0]),function(){return 1});});
  addEventListener('resize',function(){position()});
  render(flats(MODES[0]),function(){return 1});if(lbl)lbl.textContent=LBL[0];
  if(reduce)return;
  // the corner stays G2 -- the law is not up for debate; only the comb breathes,
  // on the same grammar as the 6, off its beat
  var POP=700,HOLD2=1400,RET=700,GAP=1000,SEG=POP+HOLD2+RET+GAP;
  var t0=performance.now()-POP-200-1150;
  var G2PTS=flats(MODES[0]);
  function frame(now){var ph=(now-t0)%SEG,ff;
    if(ph<POP){var e=se(ph/POP);ff=function(u2){return se((e*1.18-u2)/0.18)}}
    else if(ph<POP+HOLD2){ff=function(){return 1}}
    else if(ph<POP+HOLD2+RET){var e2=se((ph-POP-HOLD2)/RET);
      ff=function(u2){return 1-se((e2*1.18-u2)/0.18)}}
    else{ff=function(){return 0}}
    G2PTS=flats(MODES[0]);   // H may change on resize/position
    render(G2PTS,ff);requestAnimationFrame(frame);}
  requestAnimationFrame(frame);
})();
"""
HERO = HERO_TMPL.replace("__SIX__", SIX_CMDS)

# -- The gloss ---------------------------------------------------------------------
# THE LINKED BUILD ONLY. This is the one route that gets type above SDR white in a
# browser: real DOM text with an HDR AVIF as its background and background-clip:text,
# under dynamic-range-limit:no-limit. It needs the AVIF as a FILE beside the page, which
# the single-file build (CSP, everything a data URI) cannot have -- and 132KB of AVIF is
# 176KB of base64 on a page already near 4MB. So the poster glows on Pages and lands on
# the P3 acid everywhere else, which is a fallback nobody has to maintain.
#
# What wears it, and what deliberately does not:
#   the four headline lines  -- the whole point
#   the bending bar          -- masked by its PATH only (see below)
#   the eyebrow              -- no: it is 9px, and small type composites the headroom away
#   the rules                -- no: sized off the header, a short rule caught one static
#                               corner of the field and never moved with the rest
#   the 6                    -- no: it carries mix-blend-mode:difference, where added
#                               light inverts instead of adding
#   the comb                 -- no: it already emits its own colour
#
# ONE field for the whole header. A percentage background-size resolves against each
# element's OWN box, so every line scaled the map to itself and ran a private copy of it;
# sizing in px off the header and offsetting each element by its own left/top edge
# (--ox/--oy) makes one light source that travels ACROSS the words.
GLOSS = "" if not LINKED else r"""
<style id="gloss-css">
.wm-head{ --gx:0px; --gy:0px; --gw:0px; --gh:0px; --gloss:url(field-247.avif); }
/* LIGHT GROUND, NO GLOSS AT ALL. The field is light paint for dark ground: on a light page the
   glossed lines (LAWS., SURFACE.) went to fog -- Mark's phone, 2026-10-11 -- and a grey bar was
   not wanted either ("should not have gray or PQ AVIF at all"). In light the caps are ink, the
   rules are ink, and the bend's gloss layer is off. */
@media (prefers-color-scheme: light){ :root:not([data-theme="dark"]) .wm-head :is(.wm-stack span, .wm-stack i){ background:var(--ink); background-image:none; color:var(--ink); }
  :root:not([data-theme="dark"]) .wm-head .wm-stack span{ background:none; }
  :root:not([data-theme="dark"]) .wm-head .wm-bendsvg rect[data-gloss]{ display:none; } }
:root[data-theme="light"] .wm-head :is(.wm-stack span, .wm-stack i){ background:var(--ink); background-image:none; color:var(--ink); }
:root[data-theme="light"] .wm-head .wm-stack span{ background:none; }
:root[data-theme="light"] .wm-head .wm-bendsvg rect[data-gloss]{ display:none; }
/* A phone gets the 1000-square bake: 61KB against 238KB, and the crop it takes is a
   fraction of a field it was never going to resolve at that width anyway. The saving
   that matters is not the download -- it is that every repaint resamples a smaller
   texture, and on a phone the gloss is driven by SCROLL, so that repaint happens on
   the one interaction the whole page depends on being smooth. */
@media (max-width: 700px){ .wm-head{ --gloss:url(field-247-sm.avif); } }
/* The glyph is the mask, the field is the paint. The field never goes black (BASE is
   0.30 of reference white), so replacing the ink cannot make a letter disappear. */
.wm-head .wm-stack span{
  background-color:var(--ink);                /* if the AVIF 404s, the caps stay ink */
  background-image:var(--gloss);
  background-size:var(--gw) var(--gh);
  background-position:calc(var(--gx) - var(--ox,0px)) calc(var(--gy) - var(--oy,0px));
  background-repeat:no-repeat;                /* the pan never leaves the field */
  -webkit-background-clip:text;background-clip:text;
  color:transparent;
  dynamic-range-limit:no-limit;
}
/* The rule wears the field as well. It lives inside a span whose color is now
   transparent and used to paint itself with currentColor, so it needed a background
   of its own -- and that background may as well be the light. No background-clip
   here: the rule has no text to clip to, it IS the shape, so the field paints its
   whole box. It will go DARKER in places, which is correct: the field's base is 0.30
   of reference white and a light travelling across a bar is not a bar that only ever
   brightens. */
.wm-head .wm-stack i{
  background-color:var(--ink);                /* if the AVIF 404s, the rule stays ink */
  background-image:var(--gloss);
  background-size:var(--gw) var(--gh);
  background-position:calc(var(--gx) - var(--ox,0px)) calc(var(--gy) - var(--oy,0px));
  background-repeat:no-repeat;
  dynamic-range-limit:no-limit;
}
/* background-position is not compositable: moving it repaints, and each repaint
   resamples a 12-megapixel field through background-clip:text. The repaint is
   unavoidable without changing the technique -- but it can have its own layer, so it
   does not invalidate its neighbours. NOT contain:paint: the bend overflows these
   boxes on purpose and containment clipped it. */
.wm-head .wm-stack span, .wm-head .wm-stack i{ will-change:background-position; }
.wm-head .wm-bendsvg{ dynamic-range-limit:no-limit; }
.wm-head .wm-bendsvg rect[data-gloss]{ pointer-events:none; }
</style>
<script id="gloss-js">
(function(){
  var head=document.querySelector('.wm-head'); if(!head) return;
  var NS='http://www.w3.org/2000/svg';
  /* The crop the tuner landed on: 23.5% x 9.3% of the map. */
  var ZOOM_X=4.25, ZOOM_Y=10.75;

  /* The bending bar wears it too, masked by the PATH alone -- not the comb's quads or
     teeth, so nothing paints in the corner the comb already illuminates. No plus-lighter:
     the bar's stroke is near-white ink and adding to it saturated to flat white, so the
     gloss replaces the stroke inside the mask, the same way the headline wears the
     field. The path is drawn by the hero script, so this waits for it. */
  var bend=head.querySelector('.wm-bendsvg'), bpat=null, bimg=null, buse=null;
  var bscale=1, boff=[0,0];
  function wireBend(){
    if(bpat || !bend) return;
    var path=bend.querySelector('.wmb-path'); if(!path) return;
    var vb=(bend.getAttribute('viewBox')||'').split(/[\s,]+/).map(Number);
    if(vb.length!==4) return;
    var X=vb[0],Y=vb[1],W=vb[2],H=vb[3];
    path.id=path.id||'bend-gloss-src';
    var defs=bend.querySelector('defs')||bend.insertBefore(document.createElementNS(NS,'defs'),bend.firstChild);

    var mask=document.createElementNS(NS,'mask');
    mask.id='bend-gloss-mask';
    mask.setAttribute('maskUnits','userSpaceOnUse');
    mask.setAttribute('x',X); mask.setAttribute('y',Y);
    mask.setAttribute('width',W); mask.setAttribute('height',H);
    var u=document.createElementNS(NS,'use');
    u.setAttribute('href','#'+path.id);
    u.style.stroke='#fff'; u.style.fill='none';
    /* THE MASK IS THE STROKE, so it has to be the same stroke. A <use> does not inherit
       the CSS that styles its referent -- .wmb-path gets stroke-width from --wm-stroke,
       the <use> got nothing and fell back to SVG's default of 1. The gloss was therefore
       a 1px ribbon down the middle of an 8px flat-ink stroke, which is what made the bar
       look like it stepped into the curve: the bar was fully glossed and the curve was
       ink with a hairline in it. Copied from the path's own computed style rather than
       restated, so --wm-stroke stays the one number and cap/join/miter cannot drift. */
    buse=u; syncMaskStroke(path);
    mask.appendChild(u); defs.appendChild(mask);

    bpat=document.createElementNS(NS,'pattern');
    bpat.id='bend-gloss-pat';
    bpat.setAttribute('patternUnits','userSpaceOnUse');
    var im=document.createElementNS(NS,'image');
    /* THE SAME FILE THE BAR IS USING, read from --gloss rather than hardcoded. The CSS
       swaps in field-247-sm.avif under 700px -- a smaller texture, because on a phone the
       gloss is driven by SCROLL and every repaint resamples it. The pattern did not know
       that and always asked for the full-size one, so on a narrow viewport the bend was
       sampling a different image from the bar beside it. Same field, different file: they
       cannot be guaranteed to agree, and nothing about the failure announces itself. */
    var gl=getComputedStyle(head).getPropertyValue('--gloss');
    var mu=/url\(\s*['"]?([^'")]+)/.exec(gl);
    im.setAttribute('href', mu ? mu[1] : 'field-247.avif');
    im.setAttribute('preserveAspectRatio','none');
    bimg=im; bpat.appendChild(im); defs.appendChild(bpat);
    /* No size here on purpose -- see placeBend. Sizing the pattern off the SVG's own
       viewBox is what put the bend on a different map from the bar. */

    var rect=document.createElementNS(NS,'rect');
    rect.setAttribute('x',X); rect.setAttribute('y',Y);
    rect.setAttribute('width',W); rect.setAttribute('height',H);
    rect.setAttribute('fill','url(#bend-gloss-pat)');
    rect.setAttribute('mask','url(#bend-gloss-mask)');
    rect.setAttribute('data-gloss','1');
    bend.appendChild(rect);
  }

  /* Keep the mask's ribbon identical to the drawn stroke. Re-run on layout, because
     --wm-stroke is read through CSS and a resize can change what it resolves to. */
  function syncMaskStroke(path){
    if(!buse) return;
    var pcs=getComputedStyle(path);
    buse.style.strokeWidth   = pcs.strokeWidth;
    buse.style.vectorEffect  = pcs.vectorEffect;
    buse.style.strokeLinecap = pcs.strokeLinecap;
    buse.style.strokeLinejoin= pcs.strokeLinejoin;
    buse.style.strokeMiterlimit = pcs.strokeMiterlimit;
  }

  /* ONE FIELD, TWO COORDINATE SYSTEMS. The bar wears the field as a CSS background
     measured in HEADER pixels; the bend wears it as an SVG pattern measured in the
     bend's own USER UNITS. Those are not the same unit, and sizing the pattern off the
     viewBox (300 x ZOOM) rather than off the header meant the bend sampled the map about
     3x zoomed against the bar -- so even with the mask fixed, the gloss LEVEL jumped at
     the seam. Convert instead: px / scale, where scale is how many px one user unit is
     currently worth, and offset by where the svg sits inside the header. */
  function placeBend(hb){
    if(!bpat || !bend.getScreenCTM) return;
    /* getScreenCTM, not boundingRect/viewBox. That quotient is only the true scale when
       the box and the viewBox share an aspect ratio -- preserveAspectRatio's default is
       xMidYMid MEET, which fits the smaller axis and CENTRES the remainder, so the
       estimate was both slightly small and slightly offset. It left the bend sampling the
       field 0.18% narrow and 4px across from where the words sample it: aligned enough to
       look fixed, not aligned enough to BE fixed. The CTM is the mapping itself. */
    var m=bend.getScreenCTM(); if(!m) return;
    var sc=Math.hypot(m.a,m.b); if(!sc) return;
    bscale = sc;
    /* m.e/m.f are user (0,0) in client coords -- same frame as hb, and taken in the same
       instant, so storing it relative to the header makes it scroll-invariant. */
    boff   = [ (m.e-hb.left)/sc, (m.f-hb.top)/sc ];
    var w = hb.width  * ZOOM_X / bscale, h = hb.height * ZOOM_Y / bscale;
    bpat.setAttribute('width', w);  bpat.setAttribute('height', h);
    bimg.setAttribute('width', w);  bimg.setAttribute('height', h);
    var path=bend.querySelector('.wmb-path'); if(path) syncMaskStroke(path);
  }

  /* The field's size is the HEADER's, in px, and every element is offset by its own
     corner -- that is what makes it one light source instead of one per line. */
  function place(){
    var hb=head.getBoundingClientRect();
    /* NOTHING IS MEASURABLE YET -- bail rather than write zeros. Called too early (fonts
       still loading, or a Pages cold load where layout settles later than it does locally)
       the header measures 0 wide, and every value derived from it is 0 too. That shipped:
       the bend's gloss pattern went out at width="0", so the curve had a gloss exactly
       zero pixels across and rendered flat while the bar beside it was lit. Writing
       nothing leaves the last good values in place and lets a later call do the work. */
    if (!hb.width || !hb.height) return;
    head.style.setProperty('--gw',(hb.width  * ZOOM_X)+'px');
    head.style.setProperty('--gh',(hb.height * ZOOM_Y)+'px');
    /* the rule is in this list too: it is 940px wide against a 1050px header, so it
       has as much horizontal travel as the lines do -- it was left out, not left out
       on purpose. */
    [].forEach.call(head.querySelectorAll('.wm-stack span, .wm-stack i'),function(el){
      var r=el.getBoundingClientRect();
      el.style.setProperty('--ox',(r.left-hb.left)+'px');
      el.style.setProperty('--oy',(r.top -hb.top )+'px');
    });
    placeBend(hb);
    strokeUnits();
  }

  /* ONE STROKE, THREE COORDINATE SYSTEMS. The rule is a CSS box measured in CSS px; the
     bend and the 6's chevron are SVG strokes measured in their own user units, and the
     two svgs do not even share a scale. Rather than restate 8 in three places and hope,
     each svg is told what 8 CSS px is worth in ITS units: the bar's rendered height
     divided by that svg's screen CTM scale. Both terms carry page zoom, so the quotient
     does not -- which is the whole point, since zoom is what exposed the old bug. */
  function strokeUnits(){
    var bar=head.querySelector('.wm-stack i'); if(!bar) return;
    var px=bar.getBoundingClientRect().height; if(!px) return;
    [bend, document.querySelector('.wm-six')].forEach(function(svg){
      if(!svg || !svg.getScreenCTM) return;
      var m=svg.getScreenCTM(); if(!m) return;
      var sc=Math.hypot(m.a,m.b); if(!sc) return;
      svg.style.setProperty('--wm-stroke-u', (px/sc)+'');
    });
    var path=bend&&bend.querySelector('.wmb-path'); if(path) syncMaskStroke(path);
  }

  /* Panning a zoomed crop, not sliding a slab: the window is a fraction of the field, so
     different structure comes through as it travels instead of arriving intact. */
  function apply(u,v){
    var hb=head.getBoundingClientRect();
    /* (u-1), not -u. Same travel, opposite direction. With -u the crop moved further
       negative as the pointer went right, which slides the image LEFT -- the field
       ran away from the cursor and the whole thing read as parallax behind glass
       rather than a light you are dragging across the words. */
    head.style.setProperty('--gx',((u-1)*hb.width *(ZOOM_X-1))+'px');
    head.style.setProperty('--gy',((v-1)*hb.height*(ZOOM_Y-1))+'px');
    /* Same origin as the bar's: the field's top-left in HEADER px is (gx, gy), so in the
       bend's user units it is gx/scale minus wherever the svg starts inside the header. */
    if(bpat){
      var gx=(u-1)*hb.width *(ZOOM_X-1), gy=(v-1)*hb.height*(ZOOM_Y-1);
      bpat.setAttribute('x',(gx/bscale - boff[0])+'');
      bpat.setAttribute('y',(gy/bscale - boff[1])+'');
    }
  }

  function boot(){ wireBend(); place(); apply(cu,cv); }
  /* And keep watching. A single boot + resize listener is not enough on a cold load: the
     header can gain its size after both have fired -- a webfont swapping in is enough --
     and there is no event for "the thing you measured is finally real". */
  if (window.ResizeObserver) new ResizeObserver(function(){ place(); apply(cu,cv); }).observe(head);
  document.fonts && document.fonts.ready.then(function(){ place(); apply(cu,cv); });
  var cu=0.5, cv=0.5, raf=null;
  boot(); addEventListener('resize',boot);
  /* the hero draws the bend after its own layout pass; catch it whenever it lands */
  var tries=0, t=setInterval(function(){ wireBend(); if(bpat){ place(); apply(cu,cv); } if(bpat||++tries>40) clearInterval(t); },150);

  /* The WINDOW, not the header. Bound to the header, the light froze the moment the
     pointer crossed into the rail or the right margin -- which is most of the page,
     and exactly where you are when you are reading the outline. The fraction is still
     measured against the header's box and clamped, so the light keeps travelling as
     you approach and parks at the edge instead of stopping dead. */
  addEventListener('mousemove',function(e){
    var r=head.getBoundingClientRect();
    var cl=function(n){ return n<0?0:n>1?1:n; };
    cu=cl((e.clientX-r.left)/r.width); cv=cl((e.clientY-r.top)/r.height);
    if(raf) return;
    raf=requestAnimationFrame(function(){ raf=null; apply(cu,cv); });
  });

  /* ── no pointer: the page itself moves the light ────────────────────────────
     A phone has no mousemove, so the field sat at its default forever -- the one
     input everybody already makes is the scroll. The header is at the top of the
     document, so scroll progress maps onto the field's vertical travel with nothing
     to explain: the light comes down the words as you come down the page. Gated on a
     coarse pointer so it cannot fight the mouse on a desktop that also has touch. */
  /* No load-time device gate. `matchMedia('(pointer: coarse)')` at script-eval time is
     a snapshot of something that changes -- a mouse gets plugged in, emulation turns
     on, a laptop has both -- and when the snapshot was wrong the scroll listener was
     never attached at all and the field sat at its initial 0.5 forever.

     Nor is there a latch. A `pointerUsed` flag set by the first mousemove looked
     tidy and was worse: one synthetic mousemove -- and something dispatches one on
     load -- disabled scroll for the rest of the session. Both inputs simply write,
     and the one that moved most recently is the one you see. You are not scrolling
     and moving the mouse in the same instant. */
  var onScroll=function(){
    var max=Math.max(1, document.documentElement.scrollHeight - innerHeight);
    cv = Math.min(1, Math.max(0, scrollY/max));
    if(raf) return;
    raf=requestAnimationFrame(function(){ raf=null; apply(cu,cv); });
  };
  addEventListener('scroll', onScroll, {passive:true});
  onScroll();

  /* Tilt is opt-in and has to be: iOS sends no orientation events at all until
     requestPermission() resolves, and that call is only honoured inside a real user
     gesture. So the headline is the switch -- tap the words you want lit. Android
     needs no prompt, so there the same tap just starts listening. Once tilt drives,
     scroll stands down. */
  var tilting=false;
  var startTilt=function(){
    if(tilting) return; tilting=true;
    removeEventListener('scroll', onScroll);
    addEventListener('deviceorientation', function(e){
      if(e.gamma==null) return;
      cu = Math.min(1, Math.max(0, (e.gamma + 45) / 90));   /* -45..45 across */
      cv = Math.min(1, Math.max(0, (e.beta  - 15) / 60));   /*  15..75 tipped */
      if(raf) return;
      raf=requestAnimationFrame(function(){ raf=null; apply(cu,cv); });
    });
  };
  /* The WORDS, not the header. The header contains the 6, whose nodes you drag -- so
     reaching in to move a point asked for the accelerometer. */
  var tiltTarget = head.querySelector('.wm-stack') || head;
  tiltTarget.addEventListener('click', function(){
    var D = window.DeviceOrientationEvent;
    if(!D) return;
    if(typeof D.requestPermission === 'function'){
      D.requestPermission().then(function(r){ if(r === 'granted') startTilt(); })
                           .catch(function(){});   /* declined: scroll keeps it */
    } else { startTilt(); }
  });
})();
</script>
"""

# The colophon runs the shared primitive, src/letterbox.js -- the same engine
# wordmark.nyc's hero and footer use. It is inlined here like every other script on the
# page, and it stays ASCII so the single-file build cannot mojibake. It is an ES module,
# so it goes in its own <script type="module"> below; the config that makes it THIS
# page's colophon travels with it, in the same module scope.
LETTERBOX = (HERE.parent.parent / "src" / "letterbox.js").read_text()

# THE PAGE IS ON THE GRID. grid.css and gridSnap.js come from src/ at build time, like the
# letterbox, so the page runs the line that ships. They are the SHELL's, not a section's:
# .wm-main is the one .wm-lines root, so every chapter's copy shares one set of lines, and
# the Grid part of Type demonstrates the same snapper the whole page is under. Plain
# script, unscoped -- build_section would rewrite its document queries to one section.
GRID_CSS = (HERE.parent.parent / "src" / "grid.css").read_text()
GRID_JS  = (HERE.parent.parent / "src" / "gridSnap.js").read_text()
assert not [c for c in GRID_CSS + GRID_JS if ord(c) > 127], "grid.css and gridSnap.js must stay ASCII"
assert not [c for c in LETTERBOX if ord(c) > 127], "letterbox.js must stay ASCII"

# THE PAGE'S OWN MARKS: the colour scheme and the zoom control, as GliffDiff has them. The
# primitives' CSS is read from src/ and scoped to the cluster's wrapper (.wm-chrome), so it
# reaches nothing else; their scripts are the shell's, unscoped (build_section would rewrite
# their document queries to one section). The section-scoped copies the Interface chapter
# carries for its demos are unchanged.
CHROME_CSS = scope_css(re.sub(r'/\*.*?\*/', '', "".join(
    (HERE.parent.parent / "src" / f).read_text()
    for f in ("motion.css", "icon.css", "dialHandle.css", "zoomControl.css", "themeSwitch.css")), flags=re.S)
    .replace("url('../fonts/", "url('fonts/").replace('url("../fonts/', 'url("fonts/'), ".wm-chrome")
CHROME_CSS = "".join(c if ord(c) < 128 else f"\\{ord(c):04X} " for c in CHROME_CSS)
# confirm.js first, its `export` stripped (this is a classic script): window.wmConfirm, which
# zoomControl.js and the Interface chapter's demos call on a press that worked (GESTURES.md §14).
# corners.js too: the eased corner law's flag (?corners=eased, or the corner law's Law toggle) flips the
# whole page, so its pill finder runs on the document, not on a section.
CHROME_JS = "".join(re.sub(r'^export ', '', (HERE.parent.parent / "src" / f).read_text(), flags=re.M) + "\n"
                    for f in ("confirm.js", "zoomControl.js", "themeStack.js", "jxl.js", "corners.js"))
CHROME_JS = "".join(c if ord(c) < 128 else f"\\u{ord(c):04X}" for c in CHROME_JS)

# THE EASED CORNER LAW (corners.css, behind :root[data-corners="eased"]). Only its flagged rules come in,
# unscoped: they are qualified by the root attribute, so they reach every chapter's primitives and nothing
# changes until the flag is set. The page keeps its own copy of today's law (.wm *, below). --corner-scale
# is declared here because no section carries corners.css's :root.
_corners = re.sub(r'/\*.*?\*/', '', (HERE.parent.parent / "src" / "corners.css").read_text(), flags=re.S)
EASED_CSS = ":root{--corner-scale:1}" + "".join(
    r.strip() + "}" for r in _corners.split("}") if 'data-corners' in r.split("{")[0])
EASED_CSS = re.sub(r'\s+', ' ', EASED_CSS)
assert "var(--pill-clip)" in EASED_CSS and "--corner-scale: 1.125" in EASED_CSS, "corners.css lost its eased rules"
# ?corners=eased opens the page with the flag on (the corner law's Law toggle writes it back).
CORNERS_BOOT = "(function(){var c=new URLSearchParams(location.search).get('corners');if(c)document.documentElement.dataset.corners=c})();"

# THE TOAST lives on <body>, outside every section, so no section's scoped copy of its CSS can reach
# it: the shell carries it, as it carries the chrome. toast.css names only .wm-toast* and goes in
# unscoped; the 06 buttons, the marks and the durations inside it are scoped to its region,
# .wm-toasts, the way the chrome's are scoped to .wm-chrome. toast.js runs as the shell's, in its
# own function (its import of confirm.js stripped: CHROME_JS above declared wmConfirm already),
# and is window.wmToast to the Interface chapter's toast part.
TOAST_CSS = re.sub(r'/\*.*?\*/', '', (HERE.parent.parent / "src" / "toast.css").read_text(), flags=re.S) + scope_css(re.sub(r'/\*.*?\*/', '', "".join(
    (HERE.parent.parent / "src" / f).read_text() for f in ("motion.css", "icon.css", "button-sets.css")), flags=re.S), ".wm-toasts")
# The page writes --ink*, the toast reads --text*: the region maps them, as .wm-chrome does in SHELL.
TOAST_CSS += (".wm-toasts{--text:var(--ink);--text-muted:var(--ink-2);--text-dim:var(--ink-3);--border:var(--line);"
              "--text-rgb:232,232,232}"
              '@media (prefers-color-scheme: light){:root:not([data-theme="dark"]) .wm-toasts{--text-rgb:22,22,22}}'
              ':root[data-theme="light"] .wm-toasts{--text-rgb:22,22,22}')
TOAST_CSS = "".join(c if ord(c) < 128 else f"\\{ord(c):04X} " for c in TOAST_CSS)
# The page is the toast's host, so it does what HOST-CONTRACT asks of one: --toast-top clears its
# own chrome, the colour-scheme row in the top right corner (under the top bar below 1024). Measured
# when a toast is asked for, to the 3px line, since the row moves with the bar.
TOAST_CLEAR = """function clear() {
  var r = document.querySelector('.wm-chrome .wm-theme-row'); if (!r) return
  var b = r.getBoundingClientRect().bottom
  if (b > 0) document.documentElement.style.setProperty('--toast-top', Math.ceil(b / 3) * 3 + 'px')
}
"""
TOAST_JS = "(function(){\n" + re.sub(r'^(import .*|export )', '', (HERE.parent.parent / "src" / "toast.js").read_text(), flags=re.M) \
    + "\nwindow.wmToast = function (o) { clear(); return toast(o) }\n" \
    + TOAST_CLEAR + "})();\n"
TOAST_JS = "".join(c if ord(c) < 128 else f"\\u{ord(c):04X}" for c in TOAST_JS)

# The marks' placement. A row on a desktop; on a phone -- its own rule, as themeSwitch.css asks of
# a host -- the vertical stack, the zoom opening down, hidden by a scroll down or a swipe up.
# Under the top bar (below 1024) the cluster rests under it (data-below). The zoom's class is
# read when it mounts, so a change of layout remounts both; the value is in localStorage.
CHROME = """
(function(){
  var st=document.querySelector('.wm-chrome > [data-hide]'); if(!st||!window.wmZoom) return;
  var th=st.querySelector('.wm-theme'), z=st.querySelector('.wm-zoom');
  var phone=matchMedia('(max-width: 768px), (pointer: coarse)'), bar=matchMedia('(max-width: 1023px)');
  function orient(){
    if(z.__wmZoom) z.__wmZoom.destroy();
    if(st.__wmThemeStack) st.__wmThemeStack.destroy();
    if(phone.matches){ st.className='wm-theme-stack wm-theme-stack--vertical'; st.append(th,z); z.className='wm-zoom wm-zoom--down'; }
    else{ st.className='wm-theme-row'; st.append(z,th); z.className='wm-zoom wm-zoom--left'; }
    if(bar.matches) st.setAttribute('data-below','.wm-rail'); else{ st.removeAttribute('data-below'); st.style.removeProperty('--stack-top'); }
    wmZoom.mount(z); wmThemeStack.mount(st);
  }
  orient();
  phone.addEventListener('change',orient); bar.addEventListener('change',orient);
  /* the scheme: every [data-theme-pick] on the page agrees -- these and the Interface chapter's */
  st.querySelectorAll('[data-theme-pick]').forEach(function(b){ b.addEventListener('click',function(){
    var v=b.getAttribute('data-theme-pick');
    if(v==='auto') document.documentElement.removeAttribute('data-theme'); else document.documentElement.setAttribute('data-theme',v);
    document.querySelectorAll('[data-theme-pick]').forEach(function(x){ var on=x.getAttribute('data-theme-pick')===v;
      x.setAttribute('aria-pressed',String(on)); if(x.classList.contains('wm-icon-btn')) x.classList.toggle('active',on); });
    if(window.wmConfirm) window.wmConfirm(b);   /* the receipt, GESTURES.md §14 */
  }); });
})();
/* G and L: the columns and the 3px lines over the content column, at any scroll and any zoom,
   from anywhere that is not a field. The keys are the grid bench's (docs/grid.html). One layer
   (.wm-ov, above): sized to <main>'s visible box, painted with gradients whose pitch and phase
   are <main>'s, so it costs the same at 400% as at 100%. */
(function(){
  var root=document.documentElement, main=document.querySelector('.wm-main'), pan=main&&main.parentElement;
  if(!main) return;
  var ov=document.createElement('div'); ov.className='wm-ov'; ov.setAttribute('aria-hidden','true');
  pan.appendChild(ov);
  var on={cols:false,lines:false}, raf=0, last='', lastSize='';
  var px=function(el,v,d){ var n=parseFloat(getComputedStyle(el).getPropertyValue(v)); return isFinite(n)?n:d; };
  /* the content's columns, in <main>'s own (unzoomed) space: the page's --grid-cols less the
     rail's span and gap where the rail is a column (from 1024), the gutter the page's token;
     <main> is exactly that many columns and gutters wide (no padding of its own) */
  function grid(){
    var cs=getComputedStyle(main), n=px(main,'--grid-cols',24), g=px(main,'--grid-gutter',24);
    if(innerWidth>=1024) n-=px(main,'--rail-span',5)+px(main,'--rail-gap',1);
    var w=main.offsetWidth;
    return { n:n, g:g, col:(w-(n-1)*g)/n, w:w };
  }
  function draw(){ raf=0;
    if(!on.cols&&!on.lines) return;
    var z=main.currentCSSZoom||1, r=main.getBoundingClientRect(), p=pan.getBoundingClientRect();
    /* from the pan's edge, not <main>'s: the pan reaches back over the hang (GRAMMAR_CSS), so the columns the
       numeral and the bullets hang on -- 6 and 5 -- are drawn too (Mark, 2026-10-09); the phase is still <main>'s */
    var x0=Math.max(0,p.left), x1=Math.min(root.clientWidth,r.right,p.right);
    /* on a phone the layer starts at the screen's top, not <main>'s: the chapter bar and the tray up there are on
       the grid too, so the columns and the lines run over them (Mark, 2026-10-13); the phase is still <main>'s */
    var y0=innerWidth<1024?0:Math.max(0,r.top), y1=Math.min(innerHeight,r.bottom);
    if(x1<=x0||y1<=y0){ if(last!=='0'){ last='0'; ov.style.width='0px'; } return; }
    /* the box is written only when it changes -- near <main>'s ends, or on a zoom or resize --
       so a scroll is a repaint of one viewport-sized box (the phase), never a layout */
    var box=x0+','+y0+','+(x1-x0)+','+(y1-y0);
    if(box!==last){ last=box; ov.style.left=x0+'px'; ov.style.top=y0+'px'; ov.style.width=(x1-x0)+'px'; ov.style.height=(y1-y0)+'px'; }
    var img=[], size=[], pos=[];
    if(on.lines){
      var bl=px(main,'--bl',3)*z, dy=((r.top-y0)%bl+bl)%bl;   // line k on the row just above k x bl from <main>'s top
      img.push('linear-gradient(to bottom,transparent calc(100% - 1px),rgba(40,120,255,.45) calc(100% - 1px))');
      size.push('100% '+bl+'px'); pos.push('0 '+(dy-1)+'px');   // the 1px band ends on the line
    }
    if(on.cols){
      var G=grid(), pitch=(G.col+G.g)*z, c=G.col*z, dx=((r.left-x0)%pitch+pitch)%pitch;
      img.push('linear-gradient(to right,rgba(255,40,140,.4) 0 1px,rgba(255,40,140,.06) 1px calc('+c+'px - 1px),rgba(255,40,140,.4) calc('+c+'px - 1px) '+c+'px,transparent '+c+'px)');
      size.push(pitch+'px 100%'); pos.push(dx+'px 0');
      ov.dataset.pitch=pitch.toFixed(3); ov.dataset.col=c.toFixed(3); ov.dataset.n=G.n;
    }
    var sz=img.join(',')+'|'+size.join(',');
    if(sz!==lastSize){ lastSize=sz; ov.style.backgroundImage=img.join(','); ov.style.backgroundSize=size.join(','); }
    ov.style.backgroundPosition=pos.join(',');
  }
  function redraw(){ if(!raf) raf=requestAnimationFrame(draw); }
  function set(k,v){ on[k]=v; root.classList.toggle('wm-show-'+k,v);
    document.querySelectorAll('.wm-key[data-overlay="'+k+'"]').forEach(function(b){ b.setAttribute('aria-pressed',String(v)); });
    draw(); }
  document.querySelectorAll('.wm-key[data-overlay]').forEach(function(b){ b.addEventListener('click',function(){ var k=b.getAttribute('data-overlay'); set(k,!on[k]); }); });
  addEventListener('keydown',function(e){
    if(e.metaKey||e.ctrlKey||e.altKey) return;
    var t=e.target; if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    var k=(e.key||'').toLowerCase();
    if(k==='g') set('cols',!on.cols); else if(k==='l') set('lines',!on.lines);
  });
  /* the phone tray (#111): a tap or a pull on the band opens it, the scrim shuts it; a tap on the pull
     zone under the band goes to what is under it (the bar). While it is open or being pulled the theme
     stack is asked to hide (data-hidden, the host's hide). --shift puts each letter's ink middle on the band's. */
  (function(){ var tray=document.querySelector('.wm-tray'), scrim=document.querySelector('.wm-tray-scrim'), edge=document.querySelector('.wm-tray-edge'); if(!tray||!scrim||!edge) return;
    var H=75, PEEK=10, travel=H-PEEK, open=false, down=null, phone=matchMedia('(max-width:1023px)');
    function stack(){ return document.querySelector('.wm-chrome > [data-hide]'); }
    function setP(p){ tray.style.setProperty('--tray-p',p); scrim.style.setProperty('--tray-p',p); var st=stack(); if(st){ if(p>0) st.setAttribute('data-hidden',''); else st.removeAttribute('data-hidden'); } }
    function set(o){ open=o; tray.classList.toggle('open',o); scrim.classList.toggle('on',o); setP(o?1:0); }
    /* the letter's ink middle, read off the glyph (canvas: the ink box about the baseline; the baseline from a probe),
       onto the band's middle: shut, the tile is 12 down, the band's middle 5 up from the tray's bottom */
    function shift(){ if(!phone.matches) return; var cv=document.createElement('canvas').getContext('2d');
      tray.querySelectorAll('.wm-tray-tile').forEach(function(t){ var b=t.querySelector('b'); if(!b||!b.firstChild) return;
        var cs=getComputedStyle(b); cv.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily; var m=cv.measureText(b.textContent);
        var probe=document.createElement('span'); probe.style.cssText='display:inline-block;width:0;height:0;vertical-align:baseline'; b.appendChild(probe);
        var base=probe.getBoundingClientRect().top; probe.remove();
        var bShift=parseFloat(cs.translate.split(' ')[1]||'0')||0, tShift=parseFloat(getComputedStyle(t).translate.split(' ')[1]||'0')||0;
        var trayT=parseFloat(getComputedStyle(tray).translate.split(' ')[1]||'0')||0;
        var mid=base-trayT-(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2-bShift-tShift;   /* the ink middle, open, in the tray's own frame */
        var trayBottom=tray.getBoundingClientRect().bottom-trayT;
        var want=trayBottom-PEEK/2;   /* the band's middle, shut, is PEEK/2 above the tray's bottom */
        t.style.setProperty('--shift',(want-mid-12).toFixed(2)+'px'); }); }
    function pull(e){ if(e.target.closest('.wm-tray-tile')) return;   /* a tile's tap is its own click (capturing it would retarget the click) */
      down={y:e.clientY,id:e.pointerId,moved:false,el:e.currentTarget}; e.currentTarget.setPointerCapture(e.pointerId); }
    function move(e){ if(!down||e.pointerId!==down.id) return; var dy=e.clientY-down.y; if(Math.abs(dy)>4) down.moved=true; if(!down.moved) return;
      tray.classList.add('is-drag'); setP(Math.min(1,Math.max(0,(open?1:0)+dy/travel))); }
    function up(e){ if(!down||e.pointerId!==down.id) return; var dy=e.clientY-down.y, moved=down.moved, el=down.el; down=null; tray.classList.remove('is-drag');
      if(moved){ var p=Math.min(1,Math.max(0,(open?1:0)+dy/travel)); set(open? p>2/3 : p>1/3); return; }
      if(el===edge){ /* a tap on the pull zone: handed to what is under it */ edge.hidden=true; var u=document.elementFromPoint(e.clientX,e.clientY); edge.hidden=false; if(u&&u!==edge) u.click(); return; }
      if(el===tray&&!e.target.closest('.wm-tray-tile')) set(!open); }
    [tray,edge].forEach(function(el){ el.addEventListener('pointerdown',pull); el.addEventListener('pointermove',move); el.addEventListener('pointerup',up); el.addEventListener('pointercancel',up); });
    scrim.addEventListener('pointerdown',function(){ set(false); });
    shift(); addEventListener('resize',shift); if(document.fonts&&document.fonts.ready) document.fonts.ready.then(shift);
  })();
  addEventListener('scroll',redraw,{passive:true}); pan.addEventListener('scroll',redraw,{passive:true});
  addEventListener('resize',redraw); addEventListener('wm-zoom',redraw);
  addEventListener('wm-zoom',function(e){var pan=document.querySelector('.wm-pan'); if(!pan) return;
    var v=e.detail&&e.detail.percent!=null?e.detail.percent:e.detail; if(Math.abs((+v||100)-100)>.5) pan.setAttribute('data-zoomed',''); else pan.removeAttribute('data-zoomed');});
  if('ResizeObserver' in window) new ResizeObserver(redraw).observe(main);
})();
"""

LB_BOOT = """
var lb = createLetterbox(document.getElementById('lb-footer'), {
  words:           ['WORDMARK'],
  largeFontFamily: '"Face", "CalSansVF", -apple-system, sans-serif',
  fillFontFamily:  '"Face", "CalSansVF", -apple-system, sans-serif',
  fillSize:        10,
  widthFraction:   0.98,
  // No animated axis. It never rendered: canvas 2D has no fontVariationSettings in
  // Chrome, so the SHRP animation this config used to carry -- and the 'wdth' one
  // wordmark.nyc carries, for an axis CalSansVF does not even have -- moved nothing at
  // all. Measured, not assumed: identical ink at GEOM 0 and GEOM 100.
  // A seeded sixth of the glyphs fade ink -> --signal on five phase groups. Not the
  // two-canvas juggle wordmark.nyc runs: nothing sits between the layers here, so the
  // split would buy an extra canvas and no effect.
  speckle:         { share: 1 / 6, groups: 5 },
  // Opt-in glow: gain 1 is the ink as it is, and a sixth of the glyphs flash to 2.5 times
  // SDR white. Gated inside the primitive; where it does not apply this key is ignored.
  hdr:             { gain: 1, twinkle: { mode: 'stars', share: 1 / 6, peak: 2.5 } },
  // The acid is a P3-SCALED token now, so the canvas needs a P3 buffer to hold it --
  // an sRGB buffer would clamp the speckle back to the hex the page falls back to.
  colorSpace:      'display-p3',
  // Read from --lb-bleed: the canvas grows at the top so repelled glyphs are not cut
  // off by the raster edge, and the CSS takes the same amount back out of the layout.
  bleedTop:        260,
  minFillSize:     6,
});
if (lb) {
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(lb.init);
  else lb.init();
}
/* The phone openers' section breaks: real glyphs under the letterbox's cursor physics -- the
   same radius, strength and damping the colophon's glyphs run (letterbox.js), the scale peak
   tamed from 4 to 1.6 for glyphs forty times the size, and the speckle: a seeded sixth of them
   fades toward the signal on five phase groups. Touch counts as the cursor on a phone. */
(function () {
  /* the W and the M are two glyphs and move as two (Mark, 2026-10-11); at rest they share an axis */
  var all = [].slice.call(document.querySelectorAll('.wm-fleuron i span, .wm-fleuron .fl-wm span')); if (!all.length) return;
  var mp = null, raf = null, seed = 7, touching = false;
  function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
  var G = all.map(function (el, i) { return { el: el, dx: 0, dy: 0, sp: rnd() < 1 / 6 ? (i % 5) : -1 }; });
  function frame(now) {
    var live = false;
    for (var i = 0; i < G.length; i++) {
      var g = G[i], r = g.el.getBoundingClientRect(), hx = r.left + r.width / 2 - g.dx, hy = r.top + r.height / 2 - g.dy, scale = 1;
      if (mp) {
        var rx = (hx + g.dx) - mp.x, ry = (hy + g.dy) - mp.y, d = Math.sqrt(rx * rx + ry * ry);
        /* radius 120, strength 9: the letterbox's 100 / 35 moves 10px glyphs a glyph or two; these are 60px.
           A held finger is the engine's pressed state (its 250 / 105), scaled the same way: the glyphs clear
           the finger and stay clear while it is down. */
        var R = touching ? 280 : 120, S = touching ? 80 : 9;   /* touch: 36 at 220 was "TOO weak" (Mark) */
        if (d < R && d > 0) { var f = (1 - d / R) * S * 0.3; g.dx += rx / d * f; g.dy += ry / d * f; }
        var d2 = Math.sqrt((hx + g.dx - mp.x) * (hx + g.dx - mp.x) + (hy + g.dy - mp.y) * (hy + g.dy - mp.y));
        if (d2 < R) scale = 1 + 0.35 * (1 - d2 / R);
      }
      /* home again: fast under a live field, a slow drift once it lifts -- .988 halves in about a second,
         three seconds to settle (Mark: .975 was "too immediate", .94 had snapped back) */
      var k = mp ? 0.94 : 0.988; g.dx *= k; g.dy *= k;
      if (Math.abs(g.dx) < 0.05 && Math.abs(g.dy) < 0.05 && scale === 1) { g.dx = g.dy = 0; g.el.style.transform = ''; }
      else { g.el.style.transform = 'translate(' + g.dx.toFixed(2) + 'px,' + g.dy.toFixed(2) + 'px) scale(' + scale.toFixed(3) + ')'; live = true; }
      if (g.sp > -1) { var t = 0.5 + 0.5 * Math.sin(now * 0.0016 + g.sp * 1.2566); g.el.style.color = 'color-mix(in oklab, var(--ink), var(--signal) ' + (t * 100).toFixed(1) + '%)'; }
    }
    raf = (live || mp || G.some(function (g) { return g.sp > -1; })) ? requestAnimationFrame(frame) : null;
  }
  function kick() { if (!raf) raf = requestAnimationFrame(frame); }
  /* A tap is a touchstart, a touchend, and then -- in Chrome, 300ms later -- a synthesized mousemove
     at the same point, which parked the field there for good and the glyphs never came home
     (Mark, 2026-10-11: "it stays in there after a tap"). Mouse events are ignored for a second
     after any touch; the touch itself ends the field on touchend. */
  var lastTouch = 0;
  function at(e) { if (!e.touches && performance.now() - lastTouch < 1000) return; var p = e.touches ? e.touches[0] : e; mp = { x: p.clientX, y: p.clientY }; kick(); }
  function touchDone() { lastTouch = performance.now(); mp = null; touching = false; }
  addEventListener('mousemove', at, { passive: true }); addEventListener('touchmove', at, { passive: true });
  addEventListener('touchstart', function (e) { lastTouch = performance.now(); touching = true; at(e); }, { passive: true });
  addEventListener('touchend', touchDone, { passive: true }); addEventListener('touchcancel', touchDone, { passive: true });
  addEventListener('mouseleave', function () { mp = null; });
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) kick();
})();
"""

SPY = """
(function(){
  var rail=document.querySelector('.wm-axis'); if(!rail) return;
  var links=[].slice.call(rail.querySelectorAll('a[href^="#"]'));
  var targets=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));});
  function tick(){
    /* dead centre, not 28% (Mark, 2026-10-11): an opener in the middle of the screen lights its chapter */
    var y=scrollY+innerHeight*0.5, best=-1;
    for(var i=0;i<targets.length;i++){
      var t=targets[i]; if(!t) continue;
      if(t.getBoundingClientRect().top+scrollY<=y) best=i;
    }
    links.forEach(function(a,i){a.classList.toggle('on',i===best);});
    /* the GROUP lights with its lit child: on a phone the bar shows chapters only, and a lit
       sub-entry it cannot show lit nothing (Mark, 2026-10-11: the glow never triggered) */
    [].forEach.call(rail.querySelectorAll('.wm-grp'),function(g){g.classList.toggle('on',best>-1&&g.contains(links[best]));});

    /* The travelled rule ends AT the dot. It used to be the page's scroll fraction,
       which put its end wherever the document's height said, unrelated to the link
       that was lit -- two devices for one state (2026-09-19). One number now: the lit
       link's centre, measured in the index's own box. */
    if(best>-1){ var el=links[best];
      rail.style.setProperty('--prog-px', (el.offsetTop + el.offsetHeight/2 - 6) + 'px');
      var rb=rail.getBoundingClientRect(), eb=el.getBoundingClientRect();
      var vis=el.offsetParent?el:el.closest('.wm-grp').querySelector('.wm-lvl0'); eb=vis.getBoundingClientRect();
      if(eb.top<rb.top+8||eb.bottom>rb.bottom-8||eb.left<rb.left+8||eb.right>rb.right-8) vis.scrollIntoView({block:'nearest',inline:'nearest'});
    } else rail.style.setProperty('--prog-px', '0px');
  }
  addEventListener('scroll',tick,{passive:true}); addEventListener('resize',tick); tick();
})();
"""

HEAD = ("" if not LINKED else
  '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
  '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
  '<meta property="og:title" content="Six laws. Every surface.">\n'
  '<meta property="og:description" content="The WORDMARK house system &mdash; type, corners, circles, space, and color, each decided once. Grab the 6 by its handles.">\n'
  '<meta property="og:image" content="https://markfonts.github.io/wm-primitives/og.png">\n'
  '<meta property="og:image:width" content="2400"><meta property="og:image:height" content="1260">\n'
  '<meta property="og:type" content="website">\n'
  '<meta property="og:url" content="https://markfonts.github.io/wm-primitives/">\n'
  '<meta name="twitter:card" content="summary_large_image">\n'
  # WMPR: Mark's drawn WM over P and R in WM Mono, black, white under a dark scheme
  # (scripts/make-favicon.py; every app's icon is in docs/favicons/). Relative, so it
  # resolves under /wm-primitives/.
  '<link rel="icon" type="image/svg+xml" href="favicon.svg">\n'
  # No Material Symbols <link>: the page self-hosts the FULL face from docs/fonts/ (see
  # FONTS above), so nothing here depends on a CDN, and the apps' subset is not asked to
  # draw names it does not hold.
  )
TAIL = ("" if not LINKED else "\n</body></html>")

# THE TWO HEADING LEVELS (OPENERS above). Scoped through every section's id, so a page's own
# `#s-x h2` cannot outrank them, and emitted after the sections' CSS, so a tie is the shell's.
#   h2  the chapter: title role 26/30 at 400, full ink, no rule; 72 above, 12 below. A numbered h2
#       hangs its number in the hang column (column 6), --ink-3, at the heading's own size
#       (u.wm-hang), never a micro label. A note in a nested span rides the same baseline, sentence
#       case, faint.
#   h3  the sub-subject: lede 18/27 at 400, sentence case, no rule, 24 above and 9 below.
# The same margins wherever a head sits: the first chapter is 24 + 48 under its opener.
HEADS_CSS = """
.wm-main :is(__IDS__) h2.wm-h2{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;
  gap:0 24px;margin:72px 0 12px;padding:0;border:0;background:none;
  font-family:var(--ui-font);font-size:var(--type-title-size,1.625rem);--lh:var(--lead-title);line-height:var(--lead-title,30px);
  font-weight:400;font-style:normal;letter-spacing:0;text-transform:none;
  font-variation-settings:normal;color:var(--h-ink);opacity:1;text-align:left;max-width:none;width:auto;min-height:0}
.wm-main :is(__IDS__) h2.wm-h2 > *{font:inherit;line-height:inherit;font-weight:400;letter-spacing:0;text-transform:none;
  font-size:var(--type-ui-size,.75rem);font-variation-settings:normal;color:var(--h-ink-3);margin:0;padding:0;background:none;border:0}
.wm-main :is(__IDS__) h3.wm-h3{display:block;margin:48px 0 6px;padding:0;border:0;background:none;
  font-family:var(--ui-font);font-size:var(--type-lede-size,1.125rem);--lh:var(--lead-lede);line-height:var(--lead-lede,27px);
  font-weight:400;font-style:normal;letter-spacing:0;text-transform:none;font-variation-settings:normal;
  color:var(--h-ink);opacity:1;max-width:none}
.wm-main :is(__IDS__) h3.wm-h3 > span{margin-left:12px;font-size:var(--type-ui-size,.75rem);font-weight:400;color:var(--h-ink-3)}
""".replace("__IDS__", ",".join(f"#s-{s['sid']}" for s in secs)) \
  + (HERE.parent.parent / "src" / "collapse.css").read_text()

# THE TYPE GRAMMAR (proposal v2, 2026-10-09). <main> is the content's 18 columns (page 7-24). The HANG is the
# empty column 6 and its gutter, between the rail and the text (Mark, 2026-10-09: the hang does not spend a
# content column): the section numeral, list numerals and bullets, a run-in's words, right-aligned to column
# 6's edge. Prose runs on columns 7-16 and hugs column 7; figures start there too. Captions are the ui role,
# sentence case, ink-3, at most six columns. The opener is two columns with 42vh (20vh for section zero) above it.
# Two numeral kinds, both --ink-3: the OPENER's (poster-4, 135 line, hung left of the text, baseline on
# the name's) and a numbered h2's (the head's own size, hung on column 6). There is no third kind: no
# label-size number or letter beside a title.
GRAMMAR_CSS = """
.wm-main{container-type:inline-size;--col:calc((100cqw - 17 * var(--grid-gutter)) / 18);--hangw:calc(var(--col) + var(--grid-gutter))}
.wm-sec{max-width:none}
/* no 1080 cap (Mark, 2026-10-09: nothing reached column 24): a figure runs to the last column, prose keeps its ten */
.wm-main .wm-body:is(__IDS__){padding-left:0;max-width:none}
.wm-main :is(__IDS__) :is(p,ul,ol,h2.wm-h2,h3.wm-h3,figcaption,pre){max-width:calc(11 * var(--col) + 10 * var(--grid-gutter))}
/* a code block keeps the measure too and scrolls inside it, rather than running out to the window (the zoom's markup did) */
.wm-main :is(__IDS__) pre{overflow-x:auto;box-sizing:border-box}
/* the opener */
/* 42vh from the section above's last edge to the name's baseline: 30 + 23.5 of it is the kicker line */
.wm-sec-head{padding:0 0 24px;margin-top:var(--open-gap);box-shadow:none;position:relative;
  --open-gap:round(nearest, calc(42vh - 54px), 3px)}
/* no break before section zero (Mark, 2026-10-11): the hero is above it, and the gap stays the old 20vh */
.wm-sec:first-of-type .wm-sec-head{--open-gap:round(nearest, calc(20vh - 54px), 3px)}
.wm-sec:first-of-type .wm-fleuron{display:none}   /* 42vh, was 20 (Mark, 2026-10-11): the section break lives in this gap on desktop too, a third of the screen each side of it */
.wm-sec:first-of-type .wm-sec-head{margin-top:round(nearest, calc(20vh - 54px), 3px)}
.wm-open{display:grid;grid-template-columns:repeat(18,minmax(0,1fr));column-gap:var(--grid-gutter);align-items:baseline}
.wm-open-l{grid-column:1 / span 3;position:relative}   /* three columns (Mark, 2026-10-11), so the lede starts on column 4 */
/* THE APPENDIX'S NAME IS A WORD. No numeral, no kicker, no "Who uses what" (Mark, 2026-10-11: "drop
   'who uses what', make it a normal column width at a big size"): "Appendix" at the numeral's size
   and grey, on its own line in the dek's ten columns, the lede on its heels, left on column 1
   with the word. The builder sets the class; nothing is measured. */
@media (min-width:1024px){   /* desktop only: below, the phone opener keeps its own grid and places the word in its first row */
.wm-open--wide .wm-open-l,.wm-open--wide .wm-kick{display:contents}   /* the word becomes the opener grid's own item */
.wm-open--wide .wm-dg--word{position:static;grid-column:1 / span 10;grid-row:1;text-align:left;white-space:nowrap;letter-spacing:-.01em;
  font-size:var(--poster-4,8.5rem);line-height:135px;color:var(--ink-3);margin:0 0 24px}
.wm-open--wide .wm-kick-t{display:none}
.wm-open--wide{grid-template-rows:auto auto}
.wm-open--wide .wm-open-r{grid-column:1 / span 7;grid-row:2;align-self:start}   /* left on the word's edge, column 1 (Mark, 2026-10-11: "and left align it"), the dek's seven columns */
}
.wm-open-r{grid-column:4 / span 7}   /* columns 4 to 10, one column inside the eleven-column measure (Mark, 2026-10-11: "paragraph 11 and dek stay 10") */
/* 1024-1279: three columns are 89px, narrower than the longest kicker and name ("Principles", "Where it applies" run 97-111px). The name takes four and the
   lede starts one column later, so no word is wider than its box and the type stays the size it is. */
@media (min-width:1024px) and (max-width:1279px){ .wm-open:not(.wm-open--wide) .wm-open-l{grid-column:1 / span 4} .wm-open:not(.wm-open--wide) .wm-open-r{grid-column:5 / span 6} }
.wm-kick,.wm-mark{margin:0;font-size:var(--type-title-size,1.625rem);--lh:var(--lead-title);line-height:var(--lead-title,30px);
  font-weight:400;letter-spacing:0;text-transform:none;font-variant-numeric:tabular-nums}
.wm-kick{color:var(--ink-3)}
.wm-mark{color:var(--ink)}
.wm-lede.wm-open-r{margin:0;max-width:none;font-size:var(--type-title-size,1.625rem);--lh:var(--lead-title);line-height:var(--lead-title,30px);color:var(--ink)}
/* the numeral: p4 136 in 135, baseline on the name's (the left column's second line; Mark, 2026-10-11:
   "i like how the numbers are touching line 2") */
.wm-dg{position:absolute;right:calc(100% + var(--grid-gutter) - 1em * var(--dt,0));top:-59px;
  font-size:var(--poster-4,8.5rem);line-height:135px;color:var(--ink-3);font-weight:400;white-space:nowrap;letter-spacing:0}
.wm-dg[data-d="0"]{--dt:0.0176}.wm-dg[data-d="1"]{--dt:0.0801}.wm-dg[data-d="2"]{--dt:0.0489}.wm-dg[data-d="3"]{--dt:0.0562}
.wm-dg[data-d="4"]{--dt:0.0176}.wm-dg[data-d="5"]{--dt:0.0544}.wm-dg[data-d="6"]{--dt:0.0452}.wm-dg[data-d="7"]{--dt:0.0599}
.wm-dg[data-d="8"]{--dt:0.0581}.wm-dg[data-d="9"]{--dt:0.0526}
.wm-nums{margin:24px 0 0;max-width:calc(11 * var(--col) + 10 * var(--grid-gutter))}
/* THE SECTION BREAK, on desktop (Mark, 2026-10-11): centred in the gap above the opener, across
   the main column. The same glyphs and physics as the phone's; the phone block below moves it
   into the opener's screen of space instead. */
.wm-fleuron{display:flex;align-items:center;position:absolute;top:calc(-.5 * var(--open-gap));translate:-50% -50%;
  left:calc(5 * var(--col) + 4.5 * var(--grid-gutter));   /* the middle of the ten text columns (Mark, 2026-10-11), measured from the kicker block's left, which is the column's */
  font-family:"Face","CalSansVF",sans-serif;font-weight:700;font-variation-settings:"GEOM" 100,"wght" 700;font-size:40px;line-height:1;   /* Cal Sans Geo Bold (Mark, 2026-10-11) */
  color:var(--ink);cursor:crosshair;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;touch-action:none}
/* touch-action none and no callout: a held finger on Safari selected the glyphs instead of pushing them (Mark, 2026-10-11) */
.wm-fleuron i span,.wm-fleuron .fl-wm span{display:block;will-change:transform;transition:color var(--dur-slow,400ms) var(--ease, cubic-bezier(.2,.7,.2,1))}
@media (prefers-reduced-motion:reduce){.wm-fleuron i span,.wm-fleuron .fl-wm span{transition:none}}
/* the stars touch the W: the gap between the two ornament groups IS the WM (Mark, 2026-10-11: "the
   ornament gap is an M"). Each group sits on ONE baseline at one size, the glyphs where the face
   draws them (Mark: "use the actual glyphs' baseline"); centring their boxes had put the star low. */
.wm-fleuron i{display:flex;align-items:baseline;font-style:normal;font-size:1.8em}
.wm-fleuron i span{margin:0 .02em}
.wm-fleuron .fl-wm{display:flex;flex-direction:column;align-items:center;margin:0;font-size:1.5em;line-height:.76}
/* the hang: the pan clips at its padding edge, so it reaches back over column 6, column 5 and the three gutters
   and gives the width back as padding; <main> does not move. A big numeral may touch column 5 at 1280. */
@media (min-width:1024px){
  .wm-pan{--hang:calc(2 * (100vw - 2 * var(--grid-margin) - 23 * var(--grid-gutter)) / 24 + 3 * var(--grid-gutter));
    margin-left:calc(-1 * var(--hang));padding-left:var(--hang)}
}
@media (min-width:1024px) and (max-width:1279px){ .wm-dg{font-size:var(--poster-3,6rem);line-height:96px;top:-26px} }
/* the run-in: the words in the label role, right-aligned on the hang column's edge, on the paragraph's first line */
.wm-main :is(__IDS__) .wm-run.bs-cost > .wm-hang{top:0}
.wm-main :is(__IDS__) p.wm-run{position:relative}
/* top: the label's baseline in a 24 line sits 1.31 above the body's by the metrics, 1px as Chrome lays it (measured) */
.wm-main :is(__IDS__) .wm-hang{position:absolute;right:calc(100% + var(--grid-gutter));top:1px;width:calc(2 * var(--col) + var(--grid-gutter));
  /* top:1px is the 12-in-24 label's offset against a 16/24 paragraph; against a 12/15 one (the
     button sets' "What it costs") the baselines already agree, so no offset (measured 2026-10-11) */
  text-align:right;font-weight:400;font-size:var(--type-label-size,.75rem);line-height:inherit;letter-spacing:var(--track-caps,.12em);
  text-transform:uppercase;font-variation-settings:"GEOM" 100;color:var(--ink-3);text-wrap:balance}
/* a chapter's number, hung: the head's own size, ink-3, its ink on the edge (the poster trim map, nearer 26 than 12's) */
.wm-main :is(__IDS__) h2.wm-h2{position:relative}
.wm-main :is(__IDS__) h2.wm-h2 > u.wm-hang{position:absolute;right:calc(100% + var(--grid-gutter) - 1em * var(--dt,0));top:0;width:auto;
  font:inherit;line-height:inherit;letter-spacing:0;text-transform:none;font-variation-settings:normal;color:var(--ink-3);
  text-decoration:none;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.wm-hang-t[data-d="0"]{--dt:0.0176}.wm-hang-t[data-d="1"]{--dt:0.0801}.wm-hang-t[data-d="2"]{--dt:0.0489}.wm-hang-t[data-d="3"]{--dt:0.0562}
.wm-hang-t[data-d="4"]{--dt:0.0176}.wm-hang-t[data-d="5"]{--dt:0.0544}.wm-hang-t[data-d="6"]{--dt:0.0452}.wm-hang-t[data-d="7"]{--dt:0.0599}
.wm-hang-t[data-d="8"]{--dt:0.0581}.wm-hang-t[data-d="9"]{--dt:0.0526}
/* lists: the numeral or the dot hangs, the text hugs the column */
/* prose lists only: a stage's lists (the pad scale's do / don't) keep their own */
.wm-main :is(__IDS__) :is(ol,ul):not(.t-ui,[data-stage] *){list-style:none;margin-left:0;padding-left:0}
.wm-main :is(__IDS__) :is(ol,ul):not(.t-ui,[data-stage] *) > li{position:relative;padding-left:0}
.wm-main :is(__IDS__) ol:not(.t-ui,[data-stage] *){counter-reset:wm-li}
.wm-main :is(__IDS__) ol:not(.t-ui,[data-stage] *) > li::before{counter-increment:wm-li;content:counter(wm-li);position:absolute;right:calc(100% + var(--grid-gutter) - 1em * .0787);top:0;
  font-size:var(--type-label-size,.75rem);line-height:inherit;color:var(--ink-3);font-variant-numeric:tabular-nums}
.wm-main :is(__IDS__) ul:not(.t-ui,[data-stage] *) > li::before{content:"";position:absolute;right:calc(100% + var(--grid-gutter));top:calc(.5lh - 1.5px);width:3px;height:3px;border-radius:50%;background:var(--ink-3)}
/* captions: the ui role, sentence case, ink-3, six columns at most */
.wm-main .wm-body:is(__IDS__) :is(figcaption,.chip-cap,.gx-cap,.bs-cap,.bt-hdr-cap){font-family:var(--ui-font);font-size:var(--type-ui-size,.75rem);--lh:var(--lead-ui);line-height:var(--lead-ui,15px);
  letter-spacing:0;text-transform:none;font-variation-settings:normal;color:var(--ink-3);max-width:calc(6 * var(--col) + 5 * var(--grid-gutter))}
/* THE RAIL ON THE COLUMNS: numerals hang right-aligned in the rail's first column, ink on the edge (--dt); labels start
   on its second column, section and chapter sharing that edge (depth is case, not indent); the axis and the dot sit on
   the first column's left edge */
@media (min-width:1024px){
  .wm-railcol{container-type:inline-size;--rc:calc((100cqw - 4 * var(--grid-gutter)) / 5)}
  .wm-axis-in::before,.wm-axis-in::after{left:calc(var(--rail-hang) - 1px)}
  .wm-lvl0,.wm-lvl1{display:grid;grid-template-columns:var(--rc) minmax(0,1fr);column-gap:var(--grid-gutter);align-items:baseline;margin-left:0}
  .wm-lvl0 u,.wm-lvl1 u{justify-self:end;text-align:right;margin:0 calc(-1em * var(--dt,0)) 0 0;letter-spacing:0}
  .wm-lvl0::before{left:-7px;width:14px}
  .wm-lvl1::before{left:3px;width:6px}
  .wm-lvl0.on::before,.wm-lvl1.on::before{left:-7px;width:14px}
}
u[data-d="0"]{--dt:0.0579}u[data-d="1"]{--dt:0.0995}u[data-d="4"]{--dt:0.037}
u[data-d="2"],u[data-d="3"],u[data-d="5"],u[data-d="6"],u[data-d="7"],u[data-d="8"],u[data-d="9"]{--dt:0.0787}
/* below 1024: the numeral is not a label: 72vw (cap 312px) in the left half, kicker over name in the right half, a screen of space before it (THE PHONE OPENER below); run-ins stack a line above. */
@media (max-width:1023px){
  .wm-main{--col:calc((100cqw - 11 * var(--grid-gutter)) / 12)}
  .wm-main .wm-body:is(__IDS__){max-width:none}
  .wm-main :is(__IDS__) :is(p,ul,ol,h2.wm-h2,h3.wm-h3,figcaption,pre){max-width:none}
  /* THE PHONE OPENER (Mark, 2026-10-11: not a tiny numeral in the paragraph column -- the
     gigantic number takes half the phone's columns, preceding the section). Left half: the
     numeral at p4; right half: kicker over name, the name's baseline on the numeral's
     (last-baseline alignment, the same relation as the desktop opener); the lede below, full width. */
  .wm-open{display:block}
  .wm-open-l{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:1fr auto;column-gap:var(--grid-gutter);align-items:end;--snap-unit:1;
    min-height:round(down, calc(100svh - 48px), 3px)}
  /* a screen of space before the number (Mark, 2026-10-11: "essentially 100vh just space before and
     the gigantic number"): the left block is a viewport tall, less the bar, in whole 3px lines, and
     the numeral and name sit at its foot; the lede and the chapter scroll in under them */
  .wm-sec-head,.wm-sec:first-of-type .wm-sec-head{margin-top:0}
  .wm-sec:first-of-type .wm-open-l{min-height:0;margin-top:72px}   /* no screen of space before section zero on a phone: the hero is right above it */
  /* --snap-unit: the snapper moves the block as ONE, measured by its first text -- the KICKER, which
     comes first in the markup for this reason: its baseline is exactly 30 above the name's, so both
     land on the line; the numeral, sized in vw, sits a fraction of a pixel off its own, unseen at
     270px. Snapped one by one, the name took a nudge the numeral did not and sat 3px under it. */
  /* the numeral lives inside the kicker's <p>; the <p> dissolves (display:contents) so the numeral
     takes column 1 across both rows and the kicker's words (.wm-kick-t) column 2, row 1, where
     `end` sinks them onto the name. Integer offsets, not baseline alignment: aligning last
     baselines put the kicker .64px off the line (font metrics x 136). The desktop opener sets the
     numeral's box 59px above the kicker's, i.e. 89 above the name's: 135 - 89 - 30 = 16px below
     the name's box is the same relation -- measured 17, the metrics round differently in a grid
     cell (name baseline 1px under the numeral's at 16, equal at 17, all eight openers). */
  .wm-kick{display:contents}
  .wm-kick-t{grid-column:2;grid-row:1;line-height:var(--lead-title,30px);position:relative;
    /* grid.css's metric nudge, the one the name (an h1) gets and a span does not: same font, same
       1px, so the kicker's baseline is exactly 30 above the name's inside the unit */
    top:calc(mod(calc(var(--bl) - mod(calc(round(down, (var(--lh) - var(--asc) - var(--desc)) / 2, 1px) + var(--asc)), var(--bl))), var(--bl)))}
  /* Mark's mockup (2026-10-11): the number in ink, 312px (104 lines), its left side off the
     edge of the screen; kicker and name small at its foot in the right half */
  .wm-dg{position:static;grid-column:1;grid-row:1 / span 2;justify-self:start;align-self:end;right:auto;top:auto;
    margin:0 0 -.154em 0;   /* -.154em: 48px at 312, the numeral's baseline on the name's. Whole number on the screen, on the column (Mark, 2026-10-11) -- not run off the edge */
    font-size:round(down, clamp(200px, 72vw, 312px), 3px);line-height:1;color:var(--ink);font-variation-settings:"GEOM" 100}   /* whole lines: a 259.2px box put the name .3 off */
  /* 72vw, capped at 312 (Mark, 2026-10-11: a 0 at 312 ran into the kicker on a 375 screen): the
     widest digit stays in the left half with the right half's column free */
  .wm-mark{grid-column:2;grid-row:2}
  /* the appendix: the word is the name, at the foot of the screen of space, grey, 18vw in whole lines */
  .wm-open--wide .wm-mark{grid-column:1 / span 2;grid-row:2;font-size:round(down, 18vw, 3px);line-height:1;white-space:nowrap;color:var(--ink-3);letter-spacing:-.01em}
  .wm-open--wide .wm-kick-t{display:none}
  /* the ornament, centred in the screen of space above the number: outlines hairline, the mark filled */
  .wm-fleuron{position:static;translate:none;grid-column:1 / span 2;grid-row:1;align-self:center;justify-self:center;margin-bottom:120px}
  .wm-lede.wm-open-r{margin-top:48px}   /* two classes: the desktop rule's margin:0 outranked the one-class phone rule and the lede sat on the name. 48, not 24 (Mark, 2026-10-11: "push the dek down") */
  .wm-nums{max-width:none}
  /* 2026-10-13: relative, not static, so the base rule's top:1px (the 12-in-24 label against a 16/24 paragraph) applies
     on the phone too (right:auto cancels the desktop hang offset). Static ignored it: the stacked label sat 1px (0.98-1.02) off the line at 414 -- the run-ins at
     24, "Why these two", "Three steps", "No reflow" -- and the .bs-cost labels (top:0, 12-in-15) were already on it. */
  .wm-main :is(__IDS__) .wm-hang{position:relative;right:auto;display:block;width:auto;text-align:left;text-wrap:normal}
  .wm-wip{display:none}   /* the hero's WIP button sat over the 6 on a phone (Mark, 2026-10-11); the chapter is in the bar */
  .wm-main :is(__IDS__) h2.wm-h2 > u.wm-hang{position:static;display:inline;margin-right:.4em}
  /* a numbered h2 flows as one line on a phone: as a flex row, space-between put the number at
     the left edge and the title at the right (Mark's crop, 2026-10-11) */
  .wm-main :is(__IDS__) h2.wm-h2:has(> u.wm-hang){display:block}
  .wm-main :is(__IDS__) :is(ol,ul):not(.t-ui,[data-stage] *){padding-left:var(--hangw)}
  .wm-main :is(__IDS__) :is(ol,ul):not(.t-ui,[data-stage] *) > li::before{right:calc(100% + var(--grid-gutter))}
}
""".replace("__IDS__", ",".join(f"#s-{s['sid']}" for s in secs))

# STAGES KEEP THEIR TYPE; THEIR HEADS ARE THE SHELL'S. A stage ([data-nosnap], build.py OFF_LINE)
# sets its own leadings, so the snapper leaves it alone -- and that used to take its chapter heads
# with it. Here the stage is opened down to its heads: every child that holds no h2 or h3 is
# marked data-nosnap itself, a child that does is opened the same way, and the heads are left on
# the line. Before gridSnap.js's first pass, so it never measures the stage as a whole. A box that
# has text of its own cannot be opened (it would be measured, and moved, as one block): it stays
# a stage, and says so in the console. Two things stay ON the line inside a stage: a box marked
# data-online (the table of roles, which is about the line), and a paragraph of the stage's own prose
# whose leading is whole 3px units -- prose may not sit between the lines, a figure may.
STAGES = """
(function(){
  var HEADS='h2.wm-h2,h3.wm-h3';
  function own(el){ for(var n=el.firstChild;n;n=n.nextSibling) if(n.nodeType===3&&n.textContent.trim()) return true; return false; }
  function whole(el){ var v=parseFloat(getComputedStyle(el).lineHeight); return v>0 && Math.abs(v/3-Math.round(v/3))<0.001; }
  function open(el){
    if(own(el)){ console.warn('stage kept whole (it has text of its own):', el); return; }
    el.removeAttribute('data-nosnap');
    [].forEach.call(el.children,function(c){
      if(c.matches(HEADS)) return;
      if(c.hasAttribute('data-online')) return;               // a table of roles: on the line by design
      if(c.tagName==='P' && whole(c)) return;                   // prose in whole 3px units is prose, on the line
      if(c.querySelector(HEADS)) open(c); else c.setAttribute('data-nosnap','');
    });
  }
  [].forEach.call(document.querySelectorAll('[data-stage]'),function(s){ if(!s.parentElement.closest('[data-stage]')) open(s); });
  // A HEAD'S FIRST PARAGRAPH joins it on the line when its own leading is already whole units
  // (the type page's t-body, 16/24): it moves by the snap, under 3px, and nothing else changes.
  // A leading off the unit (13 x 1.5) keeps the paragraph a stage -- moving it onto the line
  // would mean changing that page's type, which is OFF_LINE's debt, not the heads'.
  [].forEach.call(document.querySelectorAll('[data-stage] :is(h2.wm-h2,h3.wm-h3) + p[data-nosnap]'),function(p){
    var lh=getComputedStyle(p).lineHeight, v=parseFloat(lh);
    if(!v||Math.abs(v/3-Math.round(v/3))>0.001) return;
    p.removeAttribute('data-nosnap');
    if(getComputedStyle(p).lineHeight!==lh) p.setAttribute('data-nosnap','');
  });
})();
"""

# THE APPENDIX's box: collapse.css's .wm-collapse, driven the way Collapse.tsx drives it -- the
# height measured from the content, never a guessed number, and no cap once it has opened, so
# nothing that grows later is clipped. Shut, it is hidden and inert. A link into it opens it.
APPX = """
(function(){
  var b=document.querySelector('.wm-appx-btn'), box=document.getElementById('appx-body'); if(!b||!box) return;
  var inner=box.firstElementChild, t;
  function snap(){ if(window.wmGridSnap) window.wmGridSnap(); }
  function set(open, now){
    clearTimeout(t); b.setAttribute('aria-expanded', String(open)); box.inert=!open;
    b.firstElementChild.textContent = open ? 'Hide the usage map' : 'Show the usage map';
    b.lastElementChild.textContent = open ? '\\u2212' : '+';
    if(open){
      box.style.visibility=''; box.style.maxHeight=inner.scrollHeight+'px';
      t=setTimeout(function(){ box.style.maxHeight='none'; box.classList.add('wm-collapse--open'); snap(); }, now?0:400);
    } else {
      box.classList.remove('wm-collapse--open'); box.style.maxHeight=box.scrollHeight+'px';
      requestAnimationFrame(function(){ requestAnimationFrame(function(){ box.style.maxHeight='0px'; }); });
      t=setTimeout(function(){ box.style.visibility='hidden'; snap(); }, 400);
    }
  }
  b.addEventListener('click', function(){ set(b.getAttribute('aria-expanded')!=='true'); });
  function hash(){ var id=location.hash.slice(1), el=id&&document.getElementById(id);
    if(el&&box.contains(el)&&b.getAttribute('aria-expanded')!=='true') set(true,true); }
  addEventListener('hashchange', hash); hash();
})();
"""

# A NUMBERED CHAPTER HANGS ITS NUMBER (Mark, 2026-10-09): the README's "N . Name" heads keep the name on
# column 7 and put the numeral on the hang, in the head's own role and ink-3, ink on column 6's edge.
def hang_h2_number(page):
    return re.sub(r'(<h2 id="readme-c\d+" class="wm-h2")>(\d+) &#183; ',
                  lambda m: f'{m.group(1)}><u class="wm-hang wm-hang-t" data-d="{m.group(2)[-1]}">{m.group(2)}</u>', page)

page = f"""{HEAD}<title>wm-primitives &mdash; the system</title>
<style>{FONTS}{GRID_CSS}{SHELL}
{CHROME_CSS}
{TOAST_CSS}
{EASED_CSS}
{css_parts}
{HEADS_CSS}
{GRAMMAR_CSS}
</style>
<div class="wm">
  <div class="wm-doc">
  <div class="wm-railcol"><nav class="wm-rail"><div class="wm-axis"><div class="wm-axis-in">{rail}</div></div>
    <span class="wm-rail-foot">wm&#8209;primitives</span></nav></div>
  <div class="wm-pan"><main class="wm-main wm-lines">
  <header class="wm-head" data-nosnap>
    <svg class="wm-six" id="wm6" viewBox="{SIX_VB}" aria-hidden="true"></svg>
    <p class="wm-eyebrow">wm-primitives &middot; the house system</p>
    <h1 class="wm-stack"><span class="wm-l1">Six<i></i></span><span
      class="wm-l2">laws.</span><span class="wm-l3">Every<i></i><svg class="wm-bendsvg" id="wmbend"
      viewBox="0 0 100 560" aria-hidden="true"></svg><u class="wm-bendlbl" id="wmbendlbl"></u></span><span
      class="wm-l4">surface.</span></h1>
    <div class="wm-close">
      <p class="wm-dek">Type, corners, circles, space, and color, each decided once and written
        down here &mdash; so a <b>Glyphs plugin</b>, a <b>React proofing page</b>, and
        <b>wordmark.nyc</b> round the same corners, spend the same space, and mean the same thing
        by a color. This is the long form: every law in one scroll, with the outline on the
        left. Each parameter earns its own page as the system grows.</p>
      <div class="wm-stats">
        <div class="wm-stat"><b>6</b><i>laws, one page</i></div>
        <div class="wm-stat"><b>24</b><i>columns, a 3px line</i></div>
        <div class="wm-stat"><b>7</b><i>apps, every push</i></div>
        <div class="wm-stat"><b>G²</b><i>corners, as drawn</i></div>
        <a class="wm-wip" href="#controls-wip"><span>WIP primitives</span><i>pages to decide from &#8594;</i></a>
      </div>
    </div>
  </header>
  {''.join(body_parts)}
  </main></div>
  </div>
  <div class="wm-lb"><canvas id="lb-footer" aria-label="WORDMARK"></canvas></div>
  <div class="wm-chrome"><div class="wm-tray-scrim"></div><div class="wm-tray-edge"></div><div class="wm-tray" aria-label="Grid overlays"><button type="button" class="wm-key wm-tray-tile" data-overlay="cols" aria-pressed="false" aria-label="G, show the columns"><b>G</b><span>columns</span></button><button type="button" class="wm-key wm-tray-tile" data-overlay="lines" aria-pressed="false" aria-label="L, show the baseline"><b>L</b><span>baseline</span></button></div><div data-hide="scroll swipe">
    <div class="wm-theme" role="group" aria-label="Color scheme">
      <button type="button" class="wm-icon-btn active" data-theme-pick="auto" aria-pressed="true" aria-label="Auto color scheme"><span class="wm-icon" aria-hidden="true" translate="no">brightness_auto</span></button>
      <button type="button" class="wm-icon-btn" data-theme-pick="light" aria-pressed="false" aria-label="Light color scheme"><span class="wm-icon" aria-hidden="true" translate="no">light_mode</span></button>
      <button type="button" class="wm-icon-btn" data-theme-pick="dark" aria-pressed="false" aria-label="Dark color scheme"><span class="wm-icon" aria-hidden="true" translate="no">dark_mode</span></button>
    </div>
    <div class="wm-zoom wm-zoom--left" data-collapse data-capture data-target=".wm-main" data-key="wm-system-page-zoom"></div>
  </div></div>
</div>
<script>{js_parts}
{HERO}
{SPY}</script>
<script>{STAGES}{APPX}</script>
<script>{GRID_JS}</script>
<script>{CORNERS_BOOT}
{CHROME_JS}
{CHROME}</script>
<script>{TOAST_JS}</script>
<script type="module">{LETTERBOX}
{LB_BOOT}</script>{GLOSS}{TAIL}
"""

bad = [(i, repr(c)) for i, c in enumerate(page) if ord(c) > 127]
if not LINKED:
    assert not bad, f"{len(bad)} raw non-ASCII chars left, first at {bad[0]} - would mojibake"

out = (DOCS/"index.html" if LINKED else HERE/"wm-system.html")
out.parent.mkdir(parents=True, exist_ok=True)
page = hang_h2_number(page)
out.write_text(page)
print(f"wrote {out.name}: {len(page):,} bytes ({len(page)/1e6:.2f}MB)")
if LINKED:
    print("  fonts linked from fonts/ (not embedded)")
else:
    print(f"  fonts {(len(FACE)+len(SPEC))/1e6:.2f}MB   content {(len(page)-len(FACE)-len(SPEC))/1e6:.2f}MB")
for s in secs:
    print(f"  {s['sid']:<9} css={len(s['css'])/1000:>6.1f}KB  html={len(s['html'])/1000:>6.1f}KB  js={len(s['js'])/1000:>5.1f}KB")


# ── docs/grid.html: the grid's stand-alone page ─────────────────────────────────────────────
# Written from docs/system/grid.html with every ../../src/ stylesheet and script inlined, so the
# published page runs exactly the grid.css, chip.css and gridSnap.js that ship -- Pages serves
# docs/ only, and a link into src/ would 404 there. Fonts resolve from docs/fonts/.
def build_grid_page():
    src = HERE / "grid.html"
    if not src.exists():
        return
    raw = src.read_text()
    def css(m):
        return "<style>\n" + (HERE.parent.parent / "src" / m.group(1)).read_text() + "\n</style>"
    def js(m):
        return "<script>\n" + (HERE.parent.parent / "src" / m.group(1)).read_text() + "\n</script>"
    raw = re.sub(r'<link rel="stylesheet" href="\.\./\.\./src/([\w.-]+\.css)">', css, raw)
    raw = re.sub(r'<script src="\.\./\.\./src/([\w.-]+\.js)"[^>]*></script>', js, raw)
    raw = raw.replace("url(../fonts/", "url(fonts/").replace('href="../favicon.svg"', 'href="favicon.svg"')
    raw = raw.replace('src="../assets/', 'src="assets/')   # the breakers section's macOS screenshot
    raw = re.sub(r"\n<!-- SOURCE\..*?-->", "", raw, flags=re.S)
    (HERE.parent / "grid.html").write_text(raw)
    print("docs/grid.html written from docs/system/grid.html")

build_grid_page()

