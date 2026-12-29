# What changed, and why

A log of decisions, not of diffs — `git log` already has the diffs. Each entry says what
moved and what it cost, because most of these were reached by getting them wrong first and
the wrong version is the useful part.

Companion to [DIAL.md](DIAL.md) (the dial's layout), [GESTURES.md](GESTURES.md) (what it does
under a pointer), [SLIDERS.md](SLIDERS.md) (the census), [GRADIENTS.md](GRADIENTS.md) (the shape of a ramp),
[EVAL.md](EVAL.md) (how it is tested) and
[HOWTO.md](HOWTO.md) (how to wire it in, and add a dial).
Newest first.

---

## 2026-12-12 · Wordset: the line fitter's name

**`flattersatz.js` is `wordset.js`.** The engine is justification in the browser, H&J at
the grade InDesign sets, and a rag is only one of its modes, so it no longer carries the
rag's name. Wordset is the house WORD- name (like Wordproof): "set" is the typesetter's
verb. The modes are `rag` and `justified`; "Swiss Rag" stays the rag's name in the panel,
and Flattersatz survives as the credit line for where the rag's idea comes from (Swiss
typography) in the engine's header. `src/flattersatz.d.ts` is `src/wordset.d.ts`;
`fittingMode()` now returns `'rag'`. The exports are `WORDSET_DEFAULTS` and `applyWordset`.

**Old names stay as aliases until font-proofer, ReCal and wordmark.nyc move:**
`FLATTERSATZ_DEFAULTS` and `applyFlattersatz` are still exported from `index.ts`,
`src/flattersatz.js` is a one-line shim that re-exports `./wordset.js`, and
`mode: 'flattersatz'` is still accepted and read as `'rag'` on the way in (typed, and
marked deprecated). `flattersatz.html` keeps its name: it is the archived copy of Seth
Thompson's demo, not this engine.

---

## 2026-12-06 · The ReCal source test follows the tab column

**A consumer moved a control and the test kept clicking where it used to be.** ReCal#94 put
the desktop's scene submenu inside a tab column: every tab renders its own copy in a
`.mode-sub` and only the open one is visible; `.mode-row` keeps the status label alone.
"Paragraph swaps its specimen source" still asked for `.mode-row .text-tab`, found the
hidden copy, and waited 30 seconds for it to become visible. It was read as a flake once
(#168 was merged over it) and then hung the `browser` job on main. The test now asks for the
visible tab by `data-label`, which holds on the desktop column, on the narrow column that
prints "Tale of…", and on the phone's row.

**What it cost:** a red check dismissed as flaky on the day the consumer changed. A click
test that times out right after a consumer merge is a moved control until shown otherwise.


## 2026-12-06 -- the time-series chart, round 3: twelve

**`docs/system/pages/timeline-12.html`, and "Round 3: twelve" in TIMELINE.md.** Mark asked for the top twelve Google Fonts families, the violet and blue ramps alternating, 1px lines, no glow, and no faded ends. Rounds 1 and 2 stay frozen. The twelve are the top twelve of the 2026-08-12 snapshot, in final-rank order: Roboto, Open Sans, Google Sans, Noto Sans JP, Inter, Montserrat, Poppins, Lato, Material Icons, Roboto Condensed, Arimo, and Roboto Mono. The colors alternate down that ranking (#1 violet, #2 blue, and so on), six steps from each ramp, picked per theme by round 2's ramp picker. The palette list and the line-weight, glow, fade, and ramp-order checks are gone. Vision moved under the chart, beside a new **Rollover** choice (Acid HDR, Acid, or Ink) and a rollover weight (2, 3, or 4px). The rolled-over line takes `--signal-ink`; its dot and the date pill take `--signal`. In dark, on an HDR screen, an HTML overlay lifts it: the wordmark repo's 500-nit acid PQ swatch, inlined, masked to that one line. This is the only route that ships. The overlay has no opacity, transform, or filter above it, and light mode gets the plain token. The lift has only been checked for alignment and fallback; no screen here can show PQ. The page measures the theme on screen: light keeps five of twelve steps under 3:1 (the weakest is 1.5:1), and in dark under deuteranopia Roboto and Open Sans fall to ΔE 1.9. A follow-up adds **Rollover label** (At its line or In the list) and **Others** (Make room or Stay). By default the rolled-over label eases from its slot in the list to level with its line's end. The labels it passes step aside one slot each, 25ms apart, nearest first, and everything eases back when the rollover ends. Every move retargets from where each label is, so crossing lines quickly never jump-cuts. A second fix makes the label always land exactly on its rule, at every width, in Rank and Views. If the list doesn't fit, it first runs into the chart's margin, then tightens to a 13px step, and only then hides far dimmed labels. To make room, the narrow plot grows from 300 to 372px, and the Views band under the 10B split shrinks from 25% to 12%. The label column now fits "Roboto Condensed" at 513px, and the date pill hides the year labels it covers. Nothing in `src/` changes.

---

## 2026-12-06 -- the time-series chart, round 2: color

**`docs/system/pages/timeline-color.html`, and "Round 2: color" in TIMELINE.md.** Mark's verdict on round 1 was that a chart with no color is unusable. Round 1's page stays frozen. This page fixes round 1's settled answers (leaders, dotted gap spans, true dates, the split rank axis, straight segments) and puts the chart first on a phone. It draws nine candidate palettes, light and dark, on the lines, the end labels, the readout, and the pin table: an even OKLCH wheel, a House set (ReCal's zone hues, the warn amber, and two inks), Okabe–Ito, Bklit's Primary plus its emerald, three ramps from Mark's reference image, a two-per-ramp mix, and a spot-color set. The page measures each one for the theme on screen: its lowest contrast against the ground, and its closest pair in OKLab ΔE under normal vision and under deuteranopia. Ramp steps that fail 3:1 are dropped and named; `#E7E34E` is always dropped as too near the signal. Checks for color vision (an `feColorMatrix` on the chart only), line weight, glow, and faded ends. The hover and motion follow Bklit UI's line chart from its docs; no code is copied: a snapping crosshair, a dot on every line, a date pill, dimming to 0.3, an 1100ms reveal, and a 400ms axis tween on `--dur-slow`. Reduced motion turns all of it off. The recommendation is the two-per-ramp mix, then Okabe–Ito; nothing becomes a token until Mark picks. Nothing in `src/` changes.

---

## 2026-12-06 -- a proposal page for the time-series chart

**`docs/system/pages/timeline.html` and `TIMELINE.md`: the "timeline" Mark asked for, as a WIP page to decide from.** It is an interactive time-series line chart (not the transport, and not a chronology), modeled on his Google Fonts popularity chart and drawn on six real families from the same 13 snapshots: Google Sans, Noto Sans JP, Inter, Montserrat, Poppins, and Lato. Six is enough for every hard part: a log scale from #3 to #974, a series that only exists in the last two snapshots, two two-year holes in the record, and six end labels packed into ranks 3 to 8. Seven open questions are live toggles beside the chart, each printing what the chosen answer costs: Series (ink, markers, dashes, or a proposed `--series-*` hue set), Labels (leaders or a ranked list), Gaps (straight, dashed, or broken), Time (by date or even), Range (whole, fit, or a split log axis), Readout (a fixed slot or floating), and Active (ink or signal). The defaults are the recommendation: markers, leaders, dashed gaps, by date, split, slot, ink.

It is keyboard-complete (one Tab stop; arrows between snapshots and series; Enter pins), touch never depends on hover, the hash carries the reading, the pins, and the options, and every number is also in a data table. Linked from *WIP primitives* and not in `SECTIONS`, like transport.html. The page inlines copies of six `src/` sheets because Pages serves `docs/` only, where a `../../src/` link 404s; TIMELINE.md lists that and the other laws it bends. Nothing in `src/` changes. `build.py` on main fails its non-ASCII assert without `--linked` (71 raw characters, the first a box-drawing dash); `docs/index.html` was rebuilt with `--linked`, which reproduces the committed file byte for byte apart from the new card.

---

## 2026-11-27 -- the tests stop counting as visitors

Every page the behaviour and render tests open is a real host build, and the hosts carry their
Google tag in the HTML, so each CI run and each laptop run was a visit in the live GA
properties. In the week to 2026-11-11 that was about a third of wordmark.nyc's users: one view
each, 0 seconds, on `/font-proofer/...`, `/wordmark/index.html`, and `/wordmark/calsans/`, paths
only `tests/serve.mjs` serves. Since Wordproof moved to its own stream (G-DM2JYW1G84), the
`/font-proofer/` runs would have landed there instead. `serve.mjs` now drops the
`googletagmanager.com` loader from every HTML file it serves; the inline `gtag()` stub only
queues into `dataLayer` and sends nothing without it, and nothing visual changes. Checked in
Chromium against the wordmark site: the old server let a page load send `gtag/js` and a
`g/collect` hit, the new one sends nothing to Google. Files on disk are untouched.

---

## 2026-11-26 -- the scrollover: wordmark.nyc's marquee hover becomes a primitive

The pill hover from wordmark.nyc (`css/marquee.css` + `js/marquee.js`, 2026-11-11) is now `src/scrollover.css` +
`src/scrollover.js`, named by Mark. Same design -- the label is the anchor copy of a track of copies, hover runs the
track from the label's own position, leave lands the nearest copy and resets silently -- with the three things that
tied it to that site taken out so the next session does not have to read the code to use it:

- **Any element, not `.pill`.** The selector is `[data-scrollover]`; the file draws no ground and sets no colour.
- **Clones, not `textContent`.** The copies are clones of the label's nodes, so a mark or an icon repeats; the
  separator is `[data-scrollover-sep]` (`.arrow` still counts, which is what the site's pills carry).
- **As many copies as the box needs.** It was five, which a two-letter label in a wide button did not fill.

The Cal Sans press-to-italic is opt-in, `data-scrollover="ital"`, and that rule alone sits OUTSIDE `@layer wm.controls`
with the attribute doubled: layered, or at one attribute's specificity, it lost to the host's own
`.pill { font-variation-settings }` and the attribute did nothing (the behaviour spec caught both). `wmScrollover.mount`
sets the attribute on an element that lacks it, for the same reason -- without it the track is built and lies unstyled
in the flow. The rest position is measured from rects, not `offsetLeft`: offsets are whole pixels, and a label
centred in a wide box rested up to 0.75px off its anchor copy (CI's linux run found it; the site version has it too).
`tests/fixtures/scrollover.html` is the fixture and the page to look at; `scrollover.spec.ts` holds the
box, the accessible name, the rest position, the run, the landing and reduced motion. wordmark.nyc moves onto it in its
own PR once its `shared/` pin includes this.

---

## 2026-11-23 -- the eased corner law, behind a flag

**A second corner law, `<html data-corners="eased">`, off by default. Rects keep `superellipse(1.2)` with every radius ×1.125; pills get an eased cap with a fixed 1.2:1 choke at every height, drawn with `clip-path: shape()`.** Mark chose it from the rendered G2 audit and the live corner bench: the squircle bulges into the box of the radius it was given, and on a pill any superellipse above 1 flattens the nose. The spec is CHROME.md "Corners". Without the attribute, nothing changes a pixel.

**Rects.** Every primitive's radius is now `calc(<r> * var(--corner-scale, 1))`, 66 declarations across 16 files, and corners.css sets `--corner-scale: 1.125` under the flag (8px → 9px). The one concentric radius, `.wm-menu-seg`, scales its inner part and keeps its 3px gap. The q5 accent chip's rendered light was cut for an 8px corner. At 9px the box is 1px rounder than the render, which is soft enough not to show, but it has not been re-rendered.

**Pills: the clip is the sliver, not the pill.** This was the hard part. A clip-path clips the element's border, box-shadow, outline and children, which would have taken out the 2px focus ring that just shipped (#161), the lozenge's ring of ground, and the accent pill's spill. The eased cap lies inside the round cap everywhere, at most 0.003 h away (0.07px on a 24px pill). So the clip is evenodd: a box 4000px past the element, minus the round stadium, plus the eased stadium. That removes only the sliver between the two caps, from a fill forced to `corner-shape: round`. Everything outside the box survives untouched, so focus rings, shadows, spills and overhangs need no per-component pattern. Borders and the inset press ring are still drawn by the engine, and only their outer edge moves to the eased curve. Pixel-diffed against the bench's own `shape()` at 200px, the fill is four times closer than round, and the leftover is antialiasing. Rejected: clipping to the pill itself (needs a wrapper or pseudo for every ring, shadow and spill), a pure-CSS `shape()` (its x coordinates need the height as a length, and no unit gives an element its own height), and a height-scaled `mask` (it clips exactly like a clip does, and it would put the accent's HDR light through a mask).

**One choke for every pill: 1.2.** Mark's rule: the choke is L : (h/2), where L is the distance from the pill's end to where the curve leaves the straight, and a round cap is 1:1. It is 1.2 at every height (L = 0.6 h). A 1.3:1-at-24px to 1.15:1-at-96px ramp was built first and replaced; the per-pill solver and the ratio-keyed cache stay, and `pillRatio(h)` is the one place a height could matter again. The first version used one shape fixed at 1.15:1 scaled by `--pill-s`; the cap is now solved for its ratio. The depth never changes: the nose touches the end, the cap is h/2 deep, the CSS radius stays h/2, and only the choke moves. Per quarter the cap is a straight, a linear curvature ramp of length T, a circular arc of radius R, then the nose, G2 throughout; T is bisected so the end's x/y equals the ratio, then the whole is scaled so y = h/2. It is fitted with three cubics per quarter (knots at 0.22 and 0.42 of the arc), error under 0.015px at 96px tall against the exact curve. The solver lives in `corners.js` (`pillRatio`, `pillCap`, `pillShape`), so the clip is no longer generated into corners.css: the CSS is three rules reading `--pill-clip`, `--pill-clip-b` and `--pill-clip-a`, and `scripts/gen-pill-shape.mjs` is now the audit (fit error, sliver depth; `--check` fails past 0.05px). Rects are untouched (×1.125, `superellipse(1.2)`).

**Without `shape()`, corners.js marks nothing.** The old clip was a literal `shape()`, which an engine without it drops at parse time. A `var()` clip is valid at parse time, so such an engine would compute it to `none` and blank any clip a component sets itself. corners.js checks `CSS.supports` first, so Safari before 18.4 and Chrome before 135 keep today's corner exactly.

**Pills are found by numbers, not names: `src/corners.js` (`wmCorners`).** It marks any element, or any `::before`/`::after`, with radius ≥ half the short side, long side ≥ 1.2 × short (shorter and the two caps would cross), and short side ≥ 8px, then writes `--pill-s` and `--pill-clip`. It is kept true by a ResizeObserver and a class/childList MutationObserver. It found 322 pills and 16 pill pseudo-elements on the system page (12k elements) in about 200ms. The 8px floor is not only economy. Below 8px the eased cap is within 0.05px of round, and the dial's 4–6px grip, clipped under its own shade layer, composited the shade's cast as two white discs in Chrome 153. `--pill-ease: off` opts out an element, subtree or pseudo-element, and the font-proofer mimics carry it. The accent pill's `corner-shape: round` ("a stadium") becomes the eased cap like every other pill.

**The cap rule (space.css) is recomputed:** under the flag it is `padding-x ≥ 0.7 r` for both shapes (95% of the height by 0.71 r and 99% by 0.91 r on the eased pill, 0.69 r and 0.91 r on a ×1.125 rect). At the 1.2 choke the height at the text edge is 98.8% on zone-chip (round: 99.4%) and 98.6% on ssd-chip as the system page draws it (7px on a 16px pill). The older 6px-on-18px ssd-chip figure would be 93.7%. That is noted, not changed.

**The system page** carries the flag's rules and `corners.js` in its shell. The corner law chapter has a Today / Eased toggle, and `?corners=eased` opens the page with the flag on.

**Tests:** `tests/behaviour/corners.spec.ts` (C1–C6) on `tests/fixtures/corners.html`. C6 checks the choke at 24, 32, 48, 96, and 160px tall (L = 1.2·h/2, ±0.3px) and that the nose stays at the end and h/2 deep (±0.25px).

---

## 2026-11-23 -- collections from the keyboard: StyleScopeList and GlyphPicker

**Both pickers can now be used from the keyboard, and a screen reader can tell what they are. The look is unchanged: rest and open states are pixel-identical to main on the fixture, and the new focus rings show on `:focus-visible` only.** The audit's findings were the same for both. Every row and every glyph cell was its own Tab stop (hundreds of them in a picker), there were no arrow keys, and the roles were half there: a listbox with no keyboard behind it, and a glyph grid named only by `title`. The rules are GESTURES.md §16, G126 to G136. The ids start 25 past main's highest (G101) because two other branches were adding rows on the same day.

**StyleScopeList is a React Aria listbox (`useListBox` / `useOption`).** It has one Tab stop with a roving tabindex. Arrows, Home, End, and typeahead move focus without picking, and Space or Enter picks. `mode="multi"` sets `aria-multiselectable`. Selection is still the host's: `rows[].selected` is the truth, and every pick, by press or key, arrives as the same `onSelect(id, e)` the hosts already handle, with the real event. That keeps font-proofer's shift-click range and its "click the active role to clear it" working. React Aria's own extras (Shift+Arrow range, Mod+A, and Escape clearing the selection) are filtered out before they reach the host. The type of `e` widens from a mouse event to `ScopeSelectEvent` (mouse | keyboard); code reading `e.shiftKey` is unaffected. The list has three new optional props. `autoFocus` puts focus on the selected row when the list mounts, for host popovers. `aria-label` defaults to "Styles", and `aria-labelledby` and `id` are also accepted.

**StyleScopeDropdown's trigger is honest now.** It has `aria-haspopup="listbox"`, `aria-expanded`, and `aria-controls`. ↓ or ↑ opens it, focus goes into the list, and Escape or a single pick closes it and returns focus to the trigger. Tabbing out closes it. This is deliberately minimal local code with a TODO: it should move onto the shared Popover from the `overlays` branch once that merges.

**GlyphPicker is a hand-rolled roving-tabindex grid, not React Aria.** That was measured, not assumed (numbers in GESTURES.md §16). On Cal Sans's full set (1,072 cells) and the set tripled (3,216), a `useGridList` prototype cost 62 / 185ms per pick and 31 / 93ms per arrow press, because every item re-renders when the selection manager changes. The hand-rolled grid costs 17 / 17ms per pick, the same as main, and 12 / 12ms per arrow. Its mount is no slower than main's. The whole picker is one Tab stop, and arrows move in two dimensions across group boundaries. Home and End go to the row's ends, Ctrl/⌘+Home and End to the first and last cell, and PageUp and PageDown move by the visible rows. Each group is a `role="grid"` labelled by its group label, with `role="row"` wrappers set to `display: contents`, so the CSS grid lays out exactly as before. The column count is read from the grid's computed tracks, once per resize. Cells mount once, after that read, so the rows do not cost a second mount. A cell's accessible name is its character, glyph name, and code ("Ä, Adieresis, U+00C4"), so name pages now load even with captions off. Search still matches names only when `names` asks for them. A successful copy is announced ("Copied ß, U+00DF") in a polite live region inside the picker. It is not a toast, because that would put something new on screen.

**Focus rings use the house ring from `button.css`** (2px `--signal-ink`) on the trigger, the rows, the copy button, and the cells. A cell's ring sits outside it, offset 1px, so it never reads as the selected cell's inset ring. A row's ring sits inside, like 06 Menu.

**This adds two peer dependencies: `react-aria` (>=3.53) and `react-stately` (>=3.51).** Consumers compile `shared/` against their own `node_modules`, so font-proofer, ReCal, and WORDMAKE must add both before this merges, or their builds fail to resolve `react-aria/useListBox`. GliffDiff imports only `GlyphPicker`, which has no new dependency, and builds unchanged. With the two packages installed, all three build, and font-proofer's and ReCal's behavior suites pass. The cost is about +26KB gzip in font-proofer.

**Tests:** `tests/behaviour/collections.spec.ts` runs on `tests/fixtures/collections.html`. That fixture is a React page bundled by `tests/build-fixture.mjs` into a gitignored `.build/`, and its picker holds every codepoint Cal Sans encodes. The spec covers the keyboard paths, the Tab count (the picker is exactly one stop), roles and names, the live region, ring visibility, and a tap on the two touch profiles.

## 2026-11-23 -- overlays: the behavior under every popover, menu, and modal

**`src/overlays.tsx`: `usePopoverTrigger`, `Popover` / `usePopoverPanel`, `Menu` + `MenuItem`, `Dialog`, and `useOverlayClose`.** An audit counted about twelve hand-rolled popovers across the apps. Some had no Escape, most had no `aria-expanded` or `aria-haspopup`, and none moved focus in or brought it back to the trigger. Each app wrote its own outside-click listener and got a different corner of it wrong. This is one copy of the behavior and none of the look: every element is the host's, with the host's class, rendered where the host renders it, with no portal, no positioning, and no inline style. A panel that renders its own root (StyleScopeList) takes the hook's props instead of a wrapper. GESTURES.md §16 is the promise (G112–G124; G102–G111 are left free for the Cmd+I / Cmd+B rows on another branch), and `tests/behaviour/overlays.spec.ts` covers it, on React 19 here and checked once on React 18, which the consumers run.

**React Aria underneath, the low-level hooks only, measured first.** esbuild, minified, React external, gzip -9: `usePopover` + `useOverlayTrigger` + `Overlay` is 21.4KB, `useMenu` + `useMenuTrigger` + the tree state 30.8KB, and everything the brief named 42.3KB, about what React and React DOM cost together (45.5KB). Two were dropped. `usePopover` positions the panel (inline top, left, and maxHeight from `useOverlayPosition`), which would move every panel off its house anchor. `useMenu` needs every menu rebuilt as a react-stately collection of `<Item>`s and adds 27KB, 6KB of it the menu strings in 34 languages. Arrow keys over `[role=menuitem*|option]` are thirty lines. What ships is `useOverlay`, `useOverlayTrigger`, `useModalOverlay`, `FocusScope`, `mergeProps`, and `useOverlayTriggerState`: **14.9KB gzipped for all of it, 6.8KB for a popover and a menu without the dialog** (the modal's scroll lock and focus trap tree-shake away).

**Two places it parts from React Aria's defaults.** A non-modal panel is not React Aria's "dismissable" overlay, because that cancels the outside pointerdown but not the click or the focus, so the press half lands: a dial under it never starts its drag, but the button under it still clicks. Here the outside press closes the panel and lands whole (G113), which is also what every hand-rolled copy did. And the trigger of a panel carries `aria-haspopup="dialog"`, which React Aria leaves off on purpose (screen readers read any value as "menu"); the audit asked for it on every trigger.

**Focus never lands on a field when a panel opens**, only on the panel itself or a menu's chosen item, because on a phone a field raises the keyboard. Escape in a field that answered it (the dial's value field blurs; the triplet prevents the key) keeps the panel open and the next Escape closes it, so a dial in a panel never loses the panel to the Escape that dropped its draft (G117). The iOS focus guard is untouched: a non-modal panel adds no touch listener, and a tap into a guarded editable closes it by the blur and leaves focus in the text (G123).

**Not in `index.ts`.** `react-aria` and `react-stately` are optional peer dependencies no consumer has installed yet, and font-proofer and ReCal import the barrel, so a re-export there would break both builds. Apps import the file by path after `npm i react-aria react-stately`. No consumer is migrated here; `dist/dial.js` is unchanged (231.6KB), because the dial does not import it.

## 2026-11-23 -- five accessibility one-offs

**`AxisSlider`'s range and field are now named.** The label is a `<span>`, so neither input had a name; both point at it with `aria-labelledby`, and `aria-valuetext` says the unit (`16 px`) and `auto, 14` while auto. `AxisTriplet` already named its fields and now speaks the unit too. Its `.triplet-num:focus { outline: none }` is now `:focus:not(:focus-visible)` plus the house ring, so a keyboard user sees where they are.

**A shut `Collapse` is `inert` and `aria-hidden`.** Max-height 0 hid the pixels and left every control inside a tab stop. `inert` is set from a layout effect rather than as a prop, because React 18 and 19 disagree on it and the peer range is `>=18`.

**The emphasis bubble is a toolbar of real buttons, and it toggles.** `role="toolbar"`, `type="button"`, `aria-pressed`. It acted on mousedown only; that stays (it keeps the selection alive), and a keyboard press, which arrives as a click with `detail` 0, now acts too, so nothing fires twice. For `aria-pressed` to mean something the press had to become a toggle: it takes the marker off if the selection already has it, and the selection stays on the same words (it used to collapse and the bubble vanished). Cost: the bubble stays after a press.

**Cmd/Ctrl+I and +B, in `EditableTextBlock`, behind a new `emphasis` prop.** The toggle lives in `src/emphasis.ts` and the bubble and the shortcut both call it, so there is one path and it writes `*` / `**` text, never `<i>` / `<b>`. It is opt-in because the block has no other idea of what markup its host supports; a host that mounts the bubble passes `emphasis`. The old markdown typing (`*word*`) is unchanged, and the toggle reads it back: `***x***` is both.

**Focus rings, keyboard only.** `toggleGroup.css`, `themeSwitch.css`, `zoomControl.css`, and `toast.css` get the house ring (2px `--signal-ink`, as `button.css` and `icon.css`), inset where the control is clipped. GESTURES.md G102-G106.

---

## 2026-11-19 -- `forum` and `key` join the face

**The icon subset is recut with `scripts/cut-icon-subset.py forum key`: 98 ligatures, 132 glyphs, 66,796 to 69,284 bytes (+2.4KB).** font-proofer's new Thread UI preview tab draws `forum`, and its password gate draws `key`. Until now it shipped the full 3.98MB face to get the two, and with the subset carrying them it can go back to the 69KB one. The cut is from the in-repo full face (Material Symbols 2.971, FILL, GRAD, opsz, and wght unchanged). The 96 marks already in the subset keep their glyphs, with outlines and gvar deltas hash-identical to the last cut. Both new ligatures resolve to drawn glyphs (`uniE0BF`, `uniE73C`). The face URL moves to `?v=98` in `src/icon.css` and `dist/dial.css`, so a cached copy doesn't draw the new names as letters. The census (COMPONENTS.md, `docs/system/icons.json`) picks the two up at the next `gen-index` run.

---

## 2026-11-08 -- the toast: Plate

**`toast({ title, line?, action?, persist?, id? })` returns `{ close, update }`, with its look in `src/toast.css`.** Four designs were drawn on the house tokens (Plate, Sentence, Tab, and Pill), and Mark chose Plate. It adds no look to the system: a `--surface-hi` ground (the surface the contract names for menus and popovers), the one hairline, the house corner, and a 06 Menu action with its mark. The dismiss is 06's icon-only form with `close` at the small size, so 03 Rule never shares the plate. The plate is 45px, fifteen units, and 48 on a coarse pointer, where 06 grows to its 45. The text edge is 1 + `--spacing-04`. Both lines use the ui role: the title at full ink, the line at `--text-muted`. Plain JS like `confirm.js`, because Kernpare has no React and a service worker's `controllerchange` fires outside any component tree.

**Where it rests is CSS, not an option.** The region is fixed on `<body>`, so there is no container to query, and it switches on the house phone rule, the one `themeSwitch.css` asks a host to use: `(max-width: 768px), (pointer: coarse)`. On a desktop it sits top right, 400px at most, and enters from above. On a phone it sits at the bottom, full width less 12 each side, near the thumb, and enters from below. Two new host tokens move it: `--toast-top` (default 0) clears a top bar, and `--toast-bottom` (default `env(safe-area-inset-bottom)`) clears a bottom bar or flap. The safe-area inset reads 0 unless the host's viewport meta carries `viewport-fit=cover`. Their defaults are declared on the root inside the layer, as `themeSwitch.css` declares `--stack-top`, so a host's unlayered `:root` beats them. The first push listed them only as host tokens, and Kernpare, opsz-proofer, and GliffDiff failed their own token lint: each lints `shared/src` against a copied contract list, which had never heard of the two names.

**Every toast leaves after `--dur-hint`, three seconds, unless `persist`, and that includes one with an action.** The proposal had an actionable toast persist by default; Mark chose 3s for all of them. The clock is read off the toast, as `wmConfirm` reads `--dur-confirm`, and it pauses while the pointer or focus is inside and while the tab is hidden. One toast at a time: a new one replaces the one showing, and a toast with the same `id` updates in place and restarts its clock. The action blinks its confirm, runs `onClick` after the blink so the receipt is seen before a reload takes the page away, and then the toast goes. Esc dismisses. The dismiss mark is drawn when there is something to wait for, persist or an action; a bare toast that leaves on its own has none. Each toast is `role="status"` in one `aria-live="polite"` region, and it never takes focus. Reduced motion keeps the fade and drops the travel, and the action runs without the blink.

**The shadow is a cast shadow, black in both themes**, lighter in light (BUTTONS.md §4), drawn with `filter: drop-shadow` because a box-shadow follows `border-radius` and not `corner-shape`.

**The system page shows it in Interface, after the confirm**, as a specimen at rest and three live triggers. The toast mounts on `<body>`, outside every section's scope, so the shell carries `toast.css` and `toast.js` the way it carries the chrome, and the page sets `--toast-top` to clear its own color-scheme row, as a host would. `tests/behaviour/toast.spec.ts` covers the contract on `tests/fixtures/toast.html`.

---

## 2026-11-07 -- letterbox.d.ts learns the hdr config

`createLetterbox` already took `hdr: { gain, twinkle }` and TS consumers could not pass it; the type has it now. Types only, no behavior change.

---

## 2026-11-07 -- the juggle on the GPU path, and dark ink stays put

**`layers` no longer sends the letterbox back to Canvas 2D.** Every canvas, the back one and the juggle's front ones, now gets its own `webgpu` context, configured identically on ONE device (`rgba16float`, premultiplied, extended tone mapping), sharing one pipeline, sampler and atlas. Each canvas has its own instance buffer and its own render pass per frame. The front copy carries the 2D painter's phased alpha (`ja * ja`) in a fourth instance attribute, and the speckle's `afront` picks the acid copy exactly as it does in 2D. When the breakpoint turns the split off, only the back canvas is drawn. This is what wordmark.nyc's footer needs: it is the one site that runs the juggle, so the letters between the canvases shimmer over the work images, now with the twinkle on top.

**HDR is a light-on-dark effect, so the painter skips it when the ink is dark.** Each frame the ink's relative luminance is computed, and below 0.5 every glyph holds the base gain: no twinkle. wordmark.nyc has a light theme, and driving dark ink past itself is not a glow. A light theme shows the plain letterbox; toggling to dark brings the glow back with no rebuild, because the ink is resolved every frame anyway.

---

## 2026-11-07 -- the letterbox fill goes HDR

**`createLetterbox` takes an opt-in `hdr: {gain, twinkle}`, and with it the fill glows on an HDR display.** Canvas 2D could never carry it: `fillStyle` clamps at white, the rec2100 canvas is still behind a flag, and the DOM-mask route that works for display type failed at 10px. What does ship, unflagged, in Chrome is an `rgba16float` WebGPU canvas under `toneMapping: 'extended'`, where a colour above 1.0 displays brighter than SDR white. The 10px fill DOES glow there, measured on Mark's display. That overturns the earlier "display sizes only" rule, which was about the DOM route and never about this one. Found in franguzmanx/geist-serif-anamorphosis, which uses the same configuration.

**The twinkle is a sixth of the glyphs, each on its own seeded phase and period, rising from gain 1 to a peak of 2.5 and back (`mode: 'stars'`).** A `'groups'` mode reuses the speckle's phased waves. Both are seeded, so a resize brings back the same pattern.

**The atlas rasterizes every mip level with the font at that level's size.** The first attempt downsampled one 128px drawing and softened the 10px fill; an exact-size atlas was sharp at rest and went soft under the cursor. Now level 0 is four times the device fill size (the cursor's scale peak), each level half the last down to 4px, so at rest the sampler lands on the level drawn at the fill size and a pushed glyph reads a real larger raster.

**The gate is decided once per letterbox**, because a canvas that has handed out a 2D context cannot later give a WebGPU one: `hdr` set, `navigator.gpu` present, an HDR display (or `?hdr` in the URL), and no `layers` (the juggle stays Canvas 2D). Otherwise the 2D path runs as before; if the adapter or device fails, it falls back to 2D. The cursor physics and the speckle mix are now single functions both painters call. Headless Chrome held 60 fps on the spike page, where a GPU engine and a 2D engine of 936 glyphs each ran side by side, at about 17% of the main thread.

---

## 2026-11-06 -- Chrome on iPhone shrinks everything with the keyboard

**`iosFocusGuard` now measures "is the keyboard open" against the viewport it saw before the keyboard, not the current `innerHeight`.** A debug HUD on Mark's iPhone, on wordmark.nyc/calsans (MarkFonts/wordmark#72): Chrome resizes the layout viewport with the keyboard, so `innerHeight` and `visualViewport.height` both went 817 to 435 and never differed. `keyboardOpen` stayed false, the room collapsed to 435 * 0.55 = 239, and the hold skipped 29 of 32 frames on a line at y 297 that the keyboard wasn't covering. It now compares against the tallest `innerHeight` seen at this width, updated at attach and at each touch: a baseline from the touch alone would read the keyboard as closed whenever it's already up. A new width is a rotation and starts over. Safari keeps its `innerHeight` (815 throughout), so nothing changes there.

**What this doesn't fix, and can't.** The same resize shrinks `vh`, `svh`, `dvh`, and `lvh`. On /calsans that took 566pt out of the blocks above the type tester with `scrollY` at 0, which is what the phone showed as the jump. With no scroll there is nothing for a scroll guard to put back, so the page has to hold those heights itself (GESTURES.md §15).

**The hold stays 700ms.** Measured moves, from the touch: Chrome on the phone +238, Safari on the phone +179, the simulator +143 and +474, each pulled back within a few ms. One simulator run moved 54pt at +848, just after its hold ended at +800; two more didn't repeat it. One unrepeated simulator reading isn't a reason to lengthen it.

---

## 2026-11-04 -- tapping into text on an iPhone leaves the page where it was

**`iosFocusGuard`, wired into `EditableTextBlock`.** iPhone Safari flung the page when a tap focused editable text (3,000px+ seen); desktop and Chrome's phone emulation don't show it. The likely cause is iOS's reveal scroll, on focus and again as the keyboard opens, inferred and not logged. The fix was confirmed on Mark's iPhone on the Framer components; this is that fix as one file (`src/iosFocusGuard.js`), plain JS so a page without React can import or copy it. Off iOS it adds no listeners.

Three things differ from the Framer hook, because the primitive has surfaces those cards don't. It holds **every scroller around the element**, not just the window: ReCal's phone layout scrolls `.stage-scroll` and font-proofer's `.preview-area`, inside `overflow: hidden` shells, so a window-only guard would have been a no-op on both. The **tap is shared across guards** and a hold outlives the guard that started it, because `EditableTextBlock` replaces its element during the focus (its key), which would otherwise cancel the hold on the first frame. A tap also **expires**, since with a shared tap a stale one would pull the page back on a later programmatic focus, such as Enter moving to the next block.

`EditableTextBlock` uses layer 1 only. Layer 2 (`caret: true`) takes the focus itself on touchend to stop the scroll from starting, but this component throws away the element it would focus, and its caret capture listens for the mousedown layer 2 suppresses. Tested with a faked UA and synthetic touches; the fix itself can only be judged on a phone. GESTURES.md §15.

---

## 2026-11-04 -- the loading skeleton is measured from the tile, not guessed

**UiKitBoard.** A tile used to show one grey block sized from the `EST` table of tile heights, then swap to the real content, which was a different height, so rows jumped. The real content now stays laid out under `visibility: hidden` and decides the height; the placeholder is drawn on top of it. One read pass (`src/skeletonize.js`) walks the hidden content: one bar per rendered text line (`Range.getClientRects`, so wrapped text gets the right number and length of lines), one shape per control at its measured rect and its own computed radius. Painted containers keep a 1px outline. Corners are the house law (`border-radius` plus `corner-shape: superellipse(var(--corner-k))`; circles `round`), so Safari falls back to plain radius like every other control. One shimmer per tile: a static silhouette mask on a wrapper, one transform-animated gradient inside it, colored from `--text` so it holds in light and dark; `prefers-reduced-motion` turns it off. Idea from Skullet by Lochie Axon, own implementation, no dependency.

The board now waits for the face the host passed in `fontStyle` (read from the board's computed style, so a `var()` stack works; 3s guard) before mounting tiles: text laid out in the fallback face changes height at the swap, and the skeleton is measured from that layout. `EST` stays, for filling columns only; `Reveal` loses its `h` prop; the old `.ui-sk` block and `coss-sk` keyframes are gone from `UiKitBoard.css`.

Cost, measured on a demo build at 4x CPU, median of 10: first paint 200ms to 436ms (one-block version: 292ms), total blocking time 51ms to 153ms, all tiles revealed 1,024ms to 1,118ms. The read pass over 108 tiles is about 81ms of that at 4x. Shimmer main-thread time is the same as the one-block version (203 vs 206 ms/s) and about the same as before (181). 0 tile or row height changes at 1440 and 375, dark and light.

Separately: `.ui-btn--block` gets `box-sizing: border-box`. It is `width: 100%` plus 26px of padding, so on a host with no global reset the Login tile's Continue button stuck out 28px past its column.

---

## 2026-10-19 -- a drag that starts on the arrows leaves them sideways

A value parked under the step arrows (opsz at 45) could only be stepped, not dragged: press there, drag left, and it
took one step and stopped. The arrows already handed a horizontal drag on to the rail, but only after 6px of movement,
and an arrow is 12px wide, so a mouse drag was off the button -- and the button stopped hearing it -- before the
hand-over could fire. Leaving an arrow sideways mid-press now goes live as a rail drag; leaving it vertically still just
stops the repeat. `dist/dial.js` rebuilt; `dial-bundle.spec.ts` drags out of the down arrow at max and fails on the old
bundle.

---

## 2026-10-18 -- unpinning `auto` clamps like every other write

**wm-primitives#9, part 1.** The `auto` pill's auto-to-number write was the one write in `AxisSlider` that did not clamp:
typed entry, the arrow keys, wheel and drag all pass through `Math.min(max, Math.max(min, ...))`, the pill handed
`autoValue` over as it came. A host that gave it a size rather than an optical size (font-proofer, 200 on an 8-45 `opsz`)
wrote 200 into `font-variation-settings` while the thumb sat at 45 and the field read 200. The pill now clamps to
[min, max]. Clamping alone only lands on 45, a different wrong answer, so the host half (font-proofer passes the opsz
its size resolves to) is the other half of the fix. `dist/dial.js` rebuilt; `tests/fixtures/dial.html` gains an `opsz` dial parked on auto with
`autoValue: 200`, and `dial-bundle.spec.ts` asserts the unpin writes 45.

---

## 2026-10-18 -- q5's HDR rim keeps the SDR rim's shape

q5's HDR rim had the "core-only lift" q6n4 lost in #129: its law lifted the rim's core in gamma terms and left the
light falling in from it at its SDR level, so 1px into the HDR rim was .032 of the rim, against the SDR art's .143 --
a hard line round an unlit face. The rim pieces are now the SDR rim in linear light, times one factor shared by the
pill and the chip, peaking where they did (589 nits dark, 405 light). Both paths, both themes: the opaque AVIFs and
the transparent JXLs (`tools/hdr/build.sh q5-rim-dark`, `q5-rim-light`, which write both from the same arrays). The
spills, the footprint masks, and SDR are unchanged. The largest gap from the SDR profile over the first 8px, decoded
from the JXLs, is .008 (it was .249).

---

## 2026-10-15 -- q6n4's light in JPEG XL

**wm-primitives#133, stage 2.** q6n4 takes the same path as q5: where the browser decodes JPEG XL (`html.wm-jxl`),
its light is transparent HDR JXL -- light only, straight alpha, no floor, no footprint mask -- in both themes. A
format change, not a new look: the layers are `gen_q6n4.py`'s own (the shipped single-exponential inner glow, the
bottom rim lit at every p, the #1a1a1a face, acid in dark, Broad 300 at 405 in light), each encoded at its true peak
with `hdr.coverage()` over the ground its AVIF plane bakes (`tools/hdr/build.sh q6n4-dark`, `q6n4-light`).

- **Fourteen files, 295 KB in all** (the travel sprites 91 and 87 KB). The spill's 9 fade frames, the chip's 5
  streak frames, the rim cap / bottom / top, and the 48-frame travel sprite with the pill's streak baked in at its
  SDR opacities, as #129 did.
- **The look's own masks stay.** The chip's clip-edge fade and the bottom edge opening from the centre are part of
  the animation; only the footprint masks go. The spill is one 9-slice with no column painted under it, which would
  add its light twice.
- **Proven on the page.** `accent-jxl.spec.ts` samples the q6n4 grounds too: pill and chip, at rest, half lit, and
  lit, in both themes, every spill corner and every face corner against the ground with that button hidden: 96
  samples a theme, all exact.
- **The AVIF path is unchanged**, and `data-hdr="avif"` still holds a button on it.

## 2026-10-15 -- q5's light in JPEG XL: transparent HDR, AVIF as the fallback

**wm-primitives#133, Mark: go.** JPEG XL carries transparent HDR, which AVIF cannot in Chrome (PQ + alpha decodes
fully transparent), and the floor-plus-glow baking, its masks and its boxes all exist to work around that. So where
the browser decodes JXL, q5's light-mode light is now TRANSPARENT: light only, straight alpha, no floor, no mask. It
sits on any ground with no box (the docs show one light on white, #f4f4f4, black, a gradient and a checkerboard).

- **Detection: `src/jxl.js`.** CSS cannot ask which formats decode, and the two paths are different structures, so a
  one-pixel JXL is decoded once and `html.wm-jxl` set (exported as `wmJxl()`; AccentButton imports it; the docs shell
  runs it). Safari decodes JXL; Chrome behind `chrome://flags/#enable-jxl-image-format`, by default from 155. Without
  the class nothing changes: Chrome without the flag is pixel-identical to main.
- **The same light.** Broad 300 at the +200 step (peak 405 nits), acid, the 17 state frames as one sheet stepped by
  `--ab-s`, the rim inside the ink face: the colour at the peak, with the coverage that, composited in the page's
  gamma-encoded space, puts it at the AVIF plane's floor + glow over the ground that plane was baked for
  (`tools/hdr/hdr.py` `coverage()`; a linear-light alpha left a dark spill's tail at a seventh of its light). The dark
  set is the same (`tools/hdr/build.sh q5-dark`: the shipped spill's footprint at 398 nits, the rim at 589). The docs'
  five grounds show the JXL light for the current theme, or a note where there is no JXL: never an AVIF plane on a
  ground it was not baked for. The alpha is dithered on 8-bit steps.
  Animated JXL does not play on iOS, so sprites stay stills stepped by CSS. `data-hdr="avif"` keeps one button on
  the AVIF path.
- **Sizes.** Near-lossless (`-d 0.2`, alpha lossless) is 1,228 KB for the pill sheet and lossless 1,328 KB: the
  dithered alpha over 8.5 megapixels is what costs. Shipped at distance 1 with alpha distance 1: pill 75 KB, chip
  47 KB, rims 2 and 1 KB (the AVIF fallback is 54 / 39 / 1 / 1); dark: 56 / 37 / 2 / 1.
- **`tools/hdr/`: one encoder, one command.** `tools/hdr/build.sh q5-light` reads the capture once, renders the
  light once, and encodes JXL and AVIF from the same float arrays: numpy throughout, raw 16-bit PAM into cjxl (no PNG),
  a hash per asset so unchanged files are skipped, the encoders in parallel, a timing and a size table. 12 s cold,
  5 s warm; the encodes dominate (cjxl and sips on 8.5-megapixel sheets).

---

## 2026-10-15 -- the grip stays at an empty track

- **#135 hid the grip with the under-3px fill; only the fill hides now.** Mark: "why did the handle go away". The
  handle is how you know there is a slider; a dial at its minimum still shows it.
- **The threshold is the corner, not 3px.** The stub Mark meant is the fill showing 2-3px LEFT of the grip, which
  the fill's 7px radius cannot draw ("that can't be seen or fit inside the radii of the bars"). The fill now waits
  until it reaches grip-in + grip-w + fill-r - 1 (17px on ReCal's Try bar), read from the bar's own variables.

---

## 2026-10-15 -- an empty track drops its grip; the gallery's segments nest

- **Under 3px of fill, the track slider shows neither fill nor grip** (`data-empty`, measured in AxisSlider.tsx
  from the bar's width). Mark, on ReCal's Try bar: at the bottom of a dial the grip clamps to the bar's left end and
  sits on the host's icon, a lit blob with no fill behind it. A dial resting at its minimum (ReCal's Weight at
  400) now shows no grip until it moves.
- **The compact, disabled and reduced-motion grip rules were dead since eefd852.** Collapsing the compact comment to
  one line lost its `*/`, so everything up to the next comment close was commented out. Closed again.
- **UiKitBoard's `.ui-seg > span` segments are pills.** toggleGroup.css made the holder a pill, and the gallery's
  spans (not buttons) kept radius 0: a square fill in a round hole. They take the same 999px superellipse; the
  dividers go, since a stub between two round segments reads as a fault.

---

## 2026-10-14 -- q6n4 in HDR and in light mode; containing the light

**Mark approved q6n4 as briefed: "light = Broad 300, acid, white floor; dark = acid HDR".** q6n4 gets what q5 got in
#128, built the same way (opaque PQ planes, floor + glow, true-peak MaxCLL; `tools/accent/gen_q6n4.py`).

- **Nothing HDR fades or moves by opacity or transform.** The spill's fade is 9 frames and the streak's 5, stepped
  from `--ab-p`; the travelling light and the chip's end pieces show one frame at a time (the A/B cross-fade was an
  opacity, so frame B is hidden in HDR); the top edge fades in over 5 frames; the press is `top: 1px`; the face, the
  sprite group and the frames drop their isolation, blend modes and `will-change`. Measured headless: in every state,
  no HDR layer or ancestor up to the button has an opacity under 1, a transform, or a blend mode.
- **Dark:** acid on #1a1a1a (the ground and both faces). The spill keeps the SHIPPED
  spill's footprint at a modest 398 nits (Mark, on the hero preview, of the boosted one: "the black is too far
  out"), so it reads as the SDR light, brighter. The in-face light's cores (round 2 had them at ~880-990 nits, past
  his screen's ceiling, where Chrome tone-maps the whole plane and its floor greys into a box) peak at 605. q5's dark
  set already follows the same standard (the shipped footprint, 398 / 589) and is unchanged.
- **Light, both looks, at the +200 step.** Mark: "300 / 408 is best for both". The broad-300 spill and the in-face
  light peak at 405 (MaxCLL true peak); q5's light set is re-baked from 605 to match. The band below the pill stays
  near 300: q5 298 / 300 / 300 / 262 / 224 nits at 8 / 16 / 32 / 64 / 96px, q6n4 323 / 311 / 300 / 259 / 222. The
  labels stay at 605 ("the white is finally visible"). On SDR, treatment b (an ink face, apple light, a label from the
  light ink to apple).
- **Even sides.** Chrome decodes a PQ AVIF with an odd width or height as fully transparent; the generators assert
  even sides.
- **The label** is two layers: the resting ink over a flat acid PQ field at 605. The ink thins as the light comes
  on, so the HDR acid comes through.
- **Containing the light: `overflow: clip`.** A light-mode HDR pill's spill is 485 x 257, wider than ReCal's rail.
  To contain the light, give its box `overflow: clip`: it stops hard at the box's edge (Mark rejected a feathered
  bound twice) and keeps the HDR, since a clip is not a scroll container. Never a mask, `overflow: hidden` on a
  scroller, opacity, or transform on an ancestor. ReCal #45 clips its rail footer; the docs show the same pill in a
  264px rail, and the stage and the light-mode cards clip rather than hide. The face clips its in-face light the
  same way in HDR. A feathered-bounds API (`--ab-fade-top` and friends) was tried in this PR and removed.
- Light-mode HDR chips lose their 9-slice footprint mask (Chrome ignores it beside a mask-image, and the chip keeps
  `--ab-fade-from`); their edges are the floor.
- **The inner glow and the bottom rim, in HDR.** Mark, on hover: "a thin bright outline with a dark interior", and
  "there should STILL be bottom rim". The SDR art is right: its LOG inner glow (the single 3px exponential) matches his
  reference sheet (proto3/mid-fall.png, the LOG column, to within 1 level from the rim inward). The HDR lost it twice.
  (1) Its planes lifted only the core (round 2's gamma law), so the inner glow stayed at its SDR level beside a
  605-nit rim: 1px in from the bottom rim it was 0.03 of the rim against SDR's 0.3. They now scale the SDR light in
  linear light, one factor for the rim pieces and the travel sprite, so the shape is the SDR shape, brighter.
  (2) The streak was an opaque plane ON TOP of the travelling light; on hover its last frame painted the floor over
  the bottom rim. The pill's streak is now baked into its travel frames at the SDR opacities (.9 at rest to .2 lit),
  added in linear light; the chip's sits under the light pieces.
- **The pill's face is the ground, #1a1a1a, as the chip's (SDR too).** Mark's reference sheet (proto3/mid-fall.png) was
  rendered on --surface: its lit face reads 26 at the centre, and 24-25 under the fading tone at p .5. A later
  #0a0a0a override in the proto, ported in #122, left the hovered pill near-black inside.

---

## 2026-10-14 -- the track bar is 30px, and two icons join the face

**ReCal asked for the `track` bar at 30px so its pills sit on the 3px line; it carried a local override until now.**
`.slider-label` `min-height` 32px to 30px, in the base rule and the coarse-pointer resting shelf (the row stays 48,
the engaged bar stays 48). The grip stays a 20px pill (Mark's call): the label has a 1px border, so the padding box is 28 and
`--grip-v` goes 5px to 4px, which is 5px from the bar's edge. Top and bottom insets are equal, measured at DPR 4. Alignment is untouched: the 29px line is a
horizontal left edge (16 rail + 1 border + 12 padding), and a height does not move it. `Fitting.css` `.fit-switch`
is still 32px and its comment says it matches the dial bar; a follow-up. DIAL.md and GESTURES.md said 32 and now say 30.

**`text_increase` and `format_letter_spacing` are in the Material Symbols subset** (96 ligatures, 66,796 bytes, cut with
`scripts/cut-icon-subset.py`; `?v=96` in `src/icon.css`). Nothing draws them yet.

---

## 2026-10-14 -- q5 in HDR, and q5's light mode

**Mark, on the round-2 accent proposal: "underlit looks magical, ship it", and "text needs HDR too".** On an HDR
screen, in the dark theme, q5's spill, its rim, and its label go past SDR white. SDR screens are unchanged
pixel for pixel (measured against main on the system page and in ReCal).

- **Each lit layer is an opaque PQ image whose value is the light** (BT.2020, ST 2084): floor + glow per pixel,
  in absolute nits, the glow being the SDR art's own light with its core lifted (`tools/accent/gen_hdr.py`, from
  the proposal's route 2b; q5 keeps the original falloff). Peaks: spill 398 nits, rim 589. A mask only bounds
  the footprint. The rim is a rendered image now in HDR, carried on the label's `::before`, because the face
  already uses `::before` and the spill `::after`.
- **The label is a mask over an acid PQ field** (`background-clip: text`, as icon.css paints an active mark):
  #eeff41 / display-p3 0.9333 1 0.2549 at 589 nits on its peak channel, the light's own peak, so the text and
  the light read as one source. PQ 0.6943, 10-bit code 710, under the house bright level (1216, PQ 0.7732).
- **What it cost, measured.** Chrome clamps `plus-lighter` at SDR white, so the layers are opaque and normal-blended;
  PQ with alpha decodes transparent, so they carry no alpha; Chrome reads MaxCLL as the content's maximum and clips
  there, so every file's `clli` box carries its true peak (sips stamps 1000). And any HDR layer under a transform
  or an opacity below 1 goes through a surface that clamps to SDR, so in HDR the spill does not scale: hover and
  pressed are 17 pre-rendered frames (scale .9 to 1.1, the low ones dimmed to .85) stepped by a registered
  `--ab-s` over the same .8s, and pressed drops by `top: 1px` instead of a translate.
- **The floor is baked: #1a1a1a**, which is every ground q5 sits on (ReCal's rail and Try bar are `--surface`,
  and so is the face; the docs stage pins it). An opaque plane also covers what is under it, where the SDR light
  let it show through: a host stacks content inside the spill's reach above the button. ReCal's OFL line under
  Download needs that; the Try bar's neighbors already sit above the chips.
- **Light mode: ink on paper.** In the light theme q5 is an ink face (#161616) with the spill re-rendered as an
  apple (#96d500) colored shadow, an apple rim inside the face, and an apple label (`gen_light.py`, treatment b).
  It was a white face with a pale acid label, nearly invisible on a light ground. Both themes are gated as color.css
  gates them, so a host that is dark whatever the OS says has to say so (`data-theme="dark"`).
- **Light mode in HDR: acid, "broad 300".** Mark, on round 5b of the proposal: "broad 300. ship it. perfect." On the
  white floor (#ffffff, PQ code 595, 205 nits) the spill is q5's core plus a long, smooth shoulder, solved so the
  band 32px below the button sits at 300 nits and the peak is exactly +400 (605 nits, MaxCLL 605, his screen's
  ceiling). The canvas is large (130px beside, 185px below the pill), so the docs give the light-theme q5 the full
  width and space its cells. The rim is acid inside the ink face; the label is acid at 605 (PQ 0.6972). Earlier
  white-floor rounds failed on MaxCLL 203 (it clips the whole plane to a cream slab), which is why true peak is the
  rule. A light-mode chip's spill takes a 9-slice footprint mask, so it ignores `--ab-fade-from`.

---

## 2026-10-14 -- the accent buttons

**Mark: ReCal ships "Q5" as its accent button, and "Q6 to N4" is the other option; "both buttons
become shared components".** `AccentButton` (src/AccentButton.tsx, accentButton.css), `look` q5 or
q6n4 by `shape` pill or chip, over a native `<button>`. Ported from ReCal's `accent-proto` branch at
69d1d00, where both were designed against the real controls (the Download button and the Try-bar
chip) rather than a mock.

- **The light is rendered, not CSS.** Dithered straight-alpha AVIF in `assets/accent/` (76K in all),
  made by `tools/accent/` (numpy, Pillow; the dither is seeded). A radial or linear gradient bands and cannot
  hold a falloff this long; the same went for blur. The faces are `--surface`, so the images composite on
  the ground and the button has no box of its own to show. Dark ground only, by construction.
- **The pill is a full render at its own size, never stretched:** 225 x 32 for q5, 227 x 33 for q6n4. The
  box is fixed in the CSS and the host places it. The chip is a 9-slice (two end pieces at the real 8px
  radius, a stretched middle), so its radius and height are fixed (8, 32) and its width is free. A chip never
  changes shape between states.
- **q6n4 ships the logarithmic falloff only.** The prototype carried default, `mid`, `log` and `log2` renders
  behind a URL switch; Mark chose `log` for this look, and a primitive with a falloff switch would be five times
  the assets for one answer. q5 keeps the default falloff.
- **q6n4's frame cross-fade is additive** (`plus-lighter`, A/B on a registered `@property --ab-p`). A normal-blend
  cross-fade dips at the midpoint, and the dip was the flicker. The rim travels along the bottom, round the lower
  corners and up the sides; the top lights all at once. Narrow chips needed three fixes the page's block did not:
  a 3px cross-fade at the 9-slice joins (a fractional-pixel seam), a glow capped to a dome over a middle shorter
  than the glow, and a mask that flattens the squeezed middle of the spill (a bright hairline under a 53px chip).
- **One style per control.** Disabled is unlit and neutral, never a dimmed acid; there is no acid hover
  brightening; hover on q5 deepens the light slowly (the face never brightens), on q6n4 it moves the light behind.
- **Unlayered CSS.** Unlike the other controls' `@layer wm.controls`, because the point is that a host's
  `button:hover` (a brightness filter, a ground) must not reach this look. A host with a clip edge near a chip sets
  `--ab-fade-from`; the pill's spill is the host's to mask.
- **`lit={false}`** renders a plain `<button>`: a toggle chip whose off state is the host's own control
  keeps one element across both states, so focus and transitions survive (ReCal's Try bar). Not a third look.
- **docs/system/build.py:** `@property` passes through scoping, and the part's `url('../assets/accent/...')` is
  repointed at `docs/assets/accent/` (linked build) or inlined as data URIs (bundled). The page is a part of Interface.
  `docs/index.html` also picks up the CSS changes of src/ that landed since it was last rebuilt.

---

## 2026-10-14 -- the grip

**The track bar has a handle now.** #114: Mark's reference tuner had a vertical tick on the
fill's edge, and ours had nothing to take hold of, because the fill was a gradient stop with
no thumb at all. The grip is the `::after` of `.slider-label`: 4px wide, 18px tall, at `--pct` in the same padding box the fill is painted in, so it cannot drift
from the edge it marks. Shorter than the bar on purpose: full height only restates the fill's
edge.

**Revised: grey at rest, color is the state, no halo.** Mark's verdict on the first cut: the
grip is a muted grey pill (4px, rounded ends, 7px off top and bottom, `--text-dim`) and the
`--accent` / `--signal` color appears only on hover, engaged and `:focus-within`. The first
version's text-shadow halo read as a muddy box around the bar and the grip painted over the
glyphs, so the halo is gone. The label is now an isolated stacking context with the grip behind
the text, and an inverted copy of the name was tried and dropped (it turned letters dark); a clipped copy of the name and value (`.slider-grip-shade`) now casts a drop shadow in the name's own color from only the glyph pixels inside the grip, onto the grip only. The locked-above overlay stays a background layer of the label.

**Revised again: inside the fill, a pill fill, and the bar is 32.** The grip now sits inside the fill (right edge 6px in, 20px tall, 6px off top and bottom), the fill is one `.slider-fill` element whose leading end is a pill with the bar's radius and goes one step lighter while live, and the 34px bar was the fixture's missing `box-sizing: border-box` reset (font-proofer and ReCal already render 32), now added to the fixtures. A bar too narrow for name, value and the grip shows the grip only while live.

**It cost no layout.** Absolutely positioned, pointer-events none, the range input still owns
the whole bar, so no hit area was added. Measured with and without: row 34 / bar 34 on a fine
pointer, row 48 / bar 34 on coarse, identical. Width eases 3 to 5px on hover or engaged on
`--dur-fast` and `--ease`, off under reduced motion. Fixture: `tests/fixtures/dial-grip.html`.
Only `variant="track"`; the plain slider is untouched. #114 stays open for the 2-D pad and the
Color chapter's wording on `--signal` as "take hold".

---

## 2026-10-13 -- the signal is the package's, in two tokens

**Light mode has its own signal.** The acid #eeff41 that marks a state or a control in the dark was,
in the light, an olive (#5c6b00) each app wrote for itself, and on the Cal Sans case study it was
invisible against the ground. Six candidates on a served sheet; Mark chose F, a granny-apple green:
`--signal` #96d500 for fills (handles, dots, chosen pills, toggles) and `--signal-ink` #557b00 for
thin uses (value text, underlines, rings, rules, carets). Dark keeps the acid for both. Hex first,
then the display-p3 form. What it cost: the olive, and the idea that one hue works at every weight.

**The package provides the signal; the controls read it (#116).** color.css declares both tokens in
every theme block, in `@layer wm.color`. Fills read `var(--accent, var(--signal))`, so an app's
`--accent` still overrides them; thin uses read `var(--signal-ink, var(--accent, currentColor))`, so
an app that wants a different ink form sets `--signal-ink` itself. Rejected: accent wins everywhere,
which would have put a fill color on hairlines in every app that set one. Geometry untouched.
HOST-CONTRACT, README, DIAL.md, TYPOGRAPHY.md say so; `.tokenlint.json` knows the package tokens.

**The gate catches up (#117).** dist/dial.css rebuilt from src; the 03 Rule check probes
`--signal-ink`, since its underline is a thin use. The system page's try-it stripes are overlays,
chapter openers take four columns from 1024 to 1279, and the hung numeral is marked as hanging
text. Two checks learned decisions already made: an eyebrow one line above its heading is inside
the safe area (GRID.md §2.6), and the G overlay starts at the pan's edge so the hang columns are
drawn too (2026-10-09).

## 2026-10-08 -- the system page: Type's content pass

**One home for each idea.** The waterfall and the grid's "seven roles" were two tables of the same
seven roles; they are one chapter now, on the line, with size, leading, units and what each role
spends side by side. The geom chapter is its own, the two-signals pair moved under the budget, and
"opsz is free" is said once, in its own chapter. The grid's nine recommendations are three sentences
(GRID.md has the list); class names, check numbers, file paths and decl counts left the reader copy.
Code is the Face at GEOM 0 across the section, the GEOM chart's lettering included, and the chart's
UI pad reads 16-34 like src/type.ts. No display, title or label head is 600 any more. The stage pages
of 02-05 set their running text in the body or ui role, so it sits on the line.

**History that left the page.**
- Audited 2026-08-07 across wordmark.nyc, ReCal, font-proofer and wm-primitives (the footer).
- The correction: the label role was 10px, uppercase, wght 500 and 0.62 ink -- four signals for one
  idea ("minor" four times). Now it sits at ui size in full ink and differs by case alone, with caps
  tracking as the compensation. TYPOGRAPHY.md says the same.
- Getting there (the phases) is in NEXT.md I.

---

## 2026-10-08 -- the system page: one opener, one h2, one h3

**Five heading treatments became three levels.** Type alone had a 45px bold h1, a 26px semibold
h1 for the grid, nine 12px quiet label heads, seven 600-weight caps heads with a rule and an
unstyled 24px bold favicon head -- and the section's own number was 9px, the smallest type in it.
Now every section opens the same way: the marker in the title role (26/30, 400, the number in
faint ink), one lede (18/27), and Type's numbers under a "By the numbers" label. Under it, h2 is
the chapter (label caps, 400, full ink, one rule: 15 + 5 + 1 = 21, so what follows starts on a
line) and h3 the sub-subject (lede, sentence case). Every h2 is in the rail. A page's h1 goes
where it repeats the section's name and becomes a chapter where it names a part.

**Stages keep their type; their heads are on the line.** A stage (OFF_LINE) used to take its
chapter heads off the line with it. The shell now opens a stage down to its heads before the
snapper's first pass, and a head's first paragraph joins it when its leading is already whole
units. Paragraphs at 13 x 1.5 stay stages -- that is OFF_LINE's debt, not the heads'.

**06 is Motion; Who uses what is the appendix.** Motion gathers what the files already said
(the durations, --icon-dur, the morph, the stow, the confirm, reduced motion). It adds one
token, `--ease` in motion.css, the curve the zoom control and the theme stack had each typed
out. zoomControl.js reads it when a morph is built, not at mount: a style read at mount
flushed the mark's FILL before it was set and transitioned it (G67 caught it). The appendix
is shut until pressed, in collapse.css's box, its height measured, as Collapse.tsx does.

---

## 2026-10-08 -- a press acknowledgement for chips, marks and the lozenge

**The confirm had nothing to undo on them.** A chip, a mark and the lozenge had no `:active`
paint, so for one being newly chosen the confirm's off phase was the look it already had: the
fill arrived 80ms late and blinked once. Mark could not see a blink in `confirm.svg` at all.
Now each acknowledges the press (GESTURES.md G92), on corners.css's model -- the stroke lands
before the fill: a chip's edge goes to the fill's ink over a 12% wash (a pill, so not the inset
ring, which ignores `corner-shape`); a mark snaps to its hover rung (no box, no disc; not on an
active mark, G51); the lozenge's ink goes to the end of its ramp. The `--switch` chip now keeps
its dashed edge through the blink. `confirm.svg` / `confirm-slow.svg` draw the press too:
press, undo, redo, settle.

## 2026-10-08 -- G and L follow the live-area zoom

Mark at 130%, then 400%: "i want the baseline grid and columns to work accurately with the new
'live area' non-native zoom" -- the lines scaled, the columns did not: they were the page's 24
over the whole viewport, rail included, at the 100% pitch, and beside the try-it card's own
zoomed stripes they read as two sets. And "it is taking a lot of memory".

- **One layer, the content column's.** `.wm-ov`, position:fixed in `.wm-pan` (the zoom target's
  scroll parent -- never inside the zoomed `<main>`), sized to what is visible of `<main>`: never
  bigger than the window, nothing over the rail or the margin. Both drawings are repeating
  gradients with their pitch and phase read off `<main>` in screen px: lines every `--bl` x zoom
  from its top, columns the content's own (18 right of the rail from 1024, 12 below) x zoom from
  its left. The 24-column fixed grid and the viewport canvas are gone.
- **A scroll is a repaint, not a layout**: the box is written only when it changes; a scroll
  moves the gradients' phase.
- Measured (headless Chromium, 1440x900 @2x, G+L on, 20 scroll steps): JS heap 3.3 MB at 100%,
  4.7 at 400% -- the old overlay 3.8 and 4.3; layouts during the scroll 148 / 83, old 140 / 80;
  the layer is 923x900 at any zoom. The overlay was never the memory: the zoomed page is.
- `tests/behaviour/overlay-zoom.spec.ts`: at 130%, G's layer lives in `.wm-pan`, fits the
  visible box, its pitch is 1.3 x (column + gutter) of the target, and every stripe of the try-it
  card lands on one of its columns.

## 2026-10-08 -- the button, chosen: the menu primary, the rule secondary

Mark's decision from "Six ways to say press": the menu family (formerly 06) is the house
PRIMARY and the rule family (formerly 03) the SECONDARY. `src/button-sets.css` (`.wm-menu`,
`.wm-menu--row`, `.wm-menu-list`, `.wm-rule` and the documented variants), 36px on the line,
press on corners.css's model, and the confirm through `--confirm-off` -- which is why it ships
in the same PR as the confirm (Mark: "or put them together"; was #107). The chapter "The button"
replaces the placeholder under The corner law; `src/button.css` is untouched. The Interface
chapter's Confirm card uses the two sets as its live controls, each in its own figure.

## 2026-10-08 -- the click confirm

**Mark: "every click has a CONFIRMATION signal, like macOS: on successful click, undo then
redo the click look."** Timing his: 80ms per phase. `:active` stays the acknowledgement; the
confirm is a receipt, given only when the press worked. GESTURES.md §14, G84–G91.

- **One keyframe, three recipes.** `src/motion.css` gains `--dur-confirm: 80ms`, a registered
  `--confirm-off` and `@keyframes wm-confirm`: 1 for one phase, 0 for the next, `steps(1)`.
  It paints nothing. Each family multiplies its OWN press look by that number, so a box
  (`.wm-btn`, `.wm-chip`, `.fit-switch`, a stop, the `.ui-*` / `.ssd-btn` ring) blinks its fill
  and edge, a mark its FILL and HDR paint (the HDR layer is sized to 0%, which is not drawn,
  and the ink above it drops to the rest rung), a stepper its G31 chevron light. Nothing moves:
  a chosen chip's weight does not blink.
- **`wmConfirm(el)`** in `src/confirm.js`, exported from index.ts and set on `window` for the
  plain scripts. Adds the class, takes it off on `animationend` (timeout fallback), does nothing
  under reduced motion, and rewinds rather than re-adds on a second success. Found while
  wiring it: React rewrites `className` whole when a theme mark becomes `.active`, which wiped
  the class one render after the click -- so it is re-asserted after the microtask and the next
  frame (G90, tested).
- **Outcomes only.** Steppers confirm on the LIFT of a press that took its one step -- not once
  the repeat started, not after a drag or a scroll, not when the step was clamped at a bound.
  The zoom confirms its reset on the lozenge; open/close does not, because the G67 morph fills
  that mark on its own Web Animations timeline and would override the blink.
- **The copy confirm became this one.** GlyphPicker's 260ms slow fill is now off 80 / on 80,
  then `check` at 160. Fill-before-swap is kept; only the length changed.
- **The buttons page** (docs/system/pages/buttons.html) blinks every demo, each family in its
  own held look, with a Confirm block near the top (live controls, the timeline, slow ×8). It
  restates the keyframe and the function because Pages serves docs/ only.
- **Open:** a chip, a mark and the lozenge have no `:active` paint, so for one being newly
  chosen the off phase is the look it already had -- the result arrives 80ms late and blinks
  once. An acknowledgement for them is a separate decision.
- `scripts/confirm-svg.mjs` -> `docs/assets/confirm.svg`, the chip pair looping, composed from
  the live chips. And `confirm-slow.svg` beside it (`CONFIRM_PHASE=640`, x8): Mark could not
  see 80ms inside a 3s loop, so the docs part shows the slow one with a real-speed toggle.
  The shell's own zoom and theme marks confirm too (confirm.js is in the shell's scripts). `tests/behaviour/confirm.spec.ts` on `tests/fixtures/confirm.html`.
  `dist/dial.*` rebuilt (AxisSlider now imports confirm.js).

## 2026-10-08 -- the Grid chapter: the try-it card

Mark: "was thinking about this in the 'grids and columns' section as a full screen or interestingly
gridded card with large text also aligned to the grid to its side", then "not teased at the top of the page".

- **The poster's "Try it now" line is gone**, and its CSS. G and L still work anywhere on the page; the
  Grid chapter is the one place they are offered.
- **The chapter's small line is a card that demonstrates the grid.** A box on the page's own columns --
  18 stripes from 1024, numbered 7-24 as the page numbers them, 12 below -- so pressing G lands the
  overlay exactly on them; a canvas draws the 3px lines faintly and the row's step stronger from the
  shared first baseline. The words are display weight 600 stepping with the column as the homepage's
  headline does: 45/48 from 1312, 39/42, 33/36 from 1024, 28/30 from 681, 22/24 on a phone; the ui
  column beside them is 12 on 24 / 21 / 18 / 15, half the big lead at every step (12/18 stacked under
  them on a phone). The caps G and L are the shell's .wm-key buttons drawn at 42/36/30/24/21px.
- **What it cost.** A button's baseline is its letter's, whatever its box, so a 42px cap set on the
  baseline opened its line (two lines of 48 measured 116): the caps sit on the line's top and are moved
  down with `top`. The ui column first had a margin-top to meet the words' baseline, which gave the two
  items different box tops: the snapper and the spec then saw two rows and check 10 judged nothing. It is
  padding now, one row, and check 10 judges it at 1312 and up (below, 12 on 21/18/15 is under body's lead
  and, as on the homepage, not part of a step).
- **`?card=full`** sets it one screen tall. It cannot run to the window's edges from inside a chapter: every
  `.wm-body` is `position: relative; overflow-x: auto`, so anything leaving the content column is clipped
  -- the full bleed over the rail would be a shell change.

## 2026-10-08 -- the system page: grid keys everywhere, the rail on the columns, the zoom

Mark: "can i use the baseline and grid shortcuts on that page permanently?", "add the column system
margin to the page, make the left side column fit to columns, then add a SINGLE column between the
column and all the text/diagrams", "ship that zoom primitive to wm primitives page".

- **G and L, on the whole page.** The grid bench's keys (docs/grid.html: G columns, L lines) now
  toggle the overlays anywhere on the system page, from any scroll: the columns are the shell's own
  grid from the same three tokens, the lines one viewport-sized canvas from `<main>`'s top (a
  zoomed `<main>` spaces them by its zoom). A "Try it now" line names them at the top of the poster
  and in the Grid chapter; its key caps are buttons too, for a phone. B stays the bench's leading flip.
- **The shell on the columns.** `.wm-doc` is the house grid with the house margin: the rail spans 5
  of the 24 (165px at 1024, 239 at 1440: the 202 it had, less the 40 of axis, is the words' old
  measure), one column stays empty, the content starts on column 7 and runs to the margin. The
  axis rule and its ticks hang in the margin so the rail's words sit on the column line. The rail
  now stays a column down to 1024 (it was a bar below 1080), where the columns go to 12 and it
  becomes the bar, breaking out of the margin to both edges; the copy takes all 12. `--rail-w`,
  `--edge-l` and `--edge-r` are gone; `--rail-span`, `--rail-gap`, `--rail-hang` replace them.
- **The zoom control**, as GliffDiff has it: `.wm-zoom--left` folded left of three theme marks on
  one row, fixed at the top right on the margin line, `data-capture` over `<main>`, which pans
  sideways in its own `overflow-x: auto` box (G80). One row, not the two-row stack: the poster's
  eyebrow runs down the same edge. The page had no theme marks of its own; it has them now (Auto,
  Light, Dark, in sync with the Interface chapter's). On a phone (`(max-width: 768px), (pointer:
  coarse)`) it is the vertical stack, the zoom opening down, `data-hide="scroll swipe"`, resting
  under the top bar (`data-below=".wm-rail"`). zoomControl.js and themeStack.js load once, in the
  shell; the Interface chapter no longer carries its own copies, so one page-level + - 0 handler.

## 2026-10-07 -- zoom: data-fit, the box the open rail ends inside

font-proofer's chevron bar between the stage and the rail becomes a centred flap two-thirds wide,
which frees the right sixth of that row under the zoom column. Mark: "we should buy some space
for the max length on that with the flap not bar take". `data-fit="selector"` on the
`.wm-zoom--down` (or its stack) names the box the open control ends 12px inside, lowest match
first, never past the viewport; without it, or matching nothing, it is the `data-scroller` box
as before. About 51px more rail on font-proofer's phone. G83.

## 2026-10-07 -- the theme stack, vertical (phones)

**Mark: "a different version of the auto/light/dark zoom toggles, but run them vertically …
exclusively for mobile versions of font-proofer and gliffdiff."** `.wm-theme-stack--vertical`
(themeSwitch.css): the three marks and the zoom's mark top to bottom, `position: fixed` top
right ("i need these to stay top right not move with the page as i pan"), floating over the text
with no bar or ground; the chosen mark is the existing active mark, so the PQ swatch paints it HDR
white on dark (icon.css, nothing new). A class, not a prop: it is a layout modifier like
`.wm-zoom--left` and `.wm-hd--vertical`, it works the same on the plain-script pages as in React,
and `data-*` stays for behaviour. Mobile-only is the host's rule, not the primitive's.

- **Dismissal, opt-in.** `src/themeStack.js`, `data-hide="scroll"` / `"swipe"` / both. Scroll is
  read from any scroller through one passive capture-phase listener, so an app's own text pane
  needs no wiring; a 24px run per direction keeps a jitter from flapping it. Swipe is on the stack
  only. Nothing outside the stack is captured. Found on the way: the first scroll after load was
  dropped (no previous top to diff), so the page's scroller is primed at mount.
- **The zoom opens down.** Both rails were built and rendered; Mark chose `.wm-zoom--down` as the
  vertical stack's only layout (`.wm-zoom--left` stays the horizontal row's). The rail runs down
  from the mark, max at the top. zoomControl.js reads the class and puts the
  pointer mapping, the reset slide, the rule's stretch and the lozenge's slide on the block axis;
  the glasses already travel between measured centres, so the morph is not rotated, and the
  lozenge's count never rotates (dialHandle's rule). The cost: the lozenge (~50px) is wider than
  the 27/33 column, so the stack sits `--spacing-04` from the edge to leave it room.
- **A touch pinch is captured too** (Mark: "it may open if people pinch/zoom no?"). `data-capture`
  read ctrl+wheel and Safari's gesture events only; a phone pinch zoomed the page natively, and
  that is what carries a fixed control away. Now: iOS's gesture events cancelled, two touch
  pointers elsewhere with `touch-action: pan-x pan-y` on the region. The first finger of a pinch
  on an open control used to count as a press outside and fold it; the close now waits for the
  lift. Measured on the way: a zoomed target that widens the DOCUMENT makes mobile Chromium widen
  the layout viewport, and the fixed stack moved 188px right at 150% -- the target must pan in its
  own `overflow-x: auto` box (G80).
- **The host's hide** (font-proofer's phone sheet covers the corner): `data-hidden` on the stack,
  or `wmThemeStack.hide(el, on)`, forces it hidden over any scroll state; the script's own state
  moved to `data-stowed` so it can never clear the host's. G81.
- **Under the chrome, not on it** (Mark, on his iPhone in font-proofer: "Primitive should position
  under the two rows, not on top of all chrome"). `data-below="selector"` rests the stack 6px
  under the lowest matching row, re-measured as rows come and go; `--stack-top` is the manual
  form. Stowing now clears the whole rest top (a fixed 48px left the foot on the chrome from a
  114px rest). From font-proofer's adoption, also: the near-top exemption measures the stack's
  footprint over the scroller, not the scroller's scrollTop against the stack's height (an inner
  stage at y 47 had to scroll 138px); the return tap is the stack's own rest footprint, and a
  host can cancel it (the top 27px also switched font-proofer's tab); the down rail and glasses
  stayed on the mark's axis after a brief inward step (Mark: the axis is the bigger target from
  the edge; only the lozenge moves in, and only if it would leave the screen); the rail shortens to the
  viewport, 96px at least, with `--zoom-rail` for a shorter stage. G77-G79, G82.
  Second round: a named scroller stows on the 24px run alone (the footprint exemption was ~145px
  of stage); the return press is taken on the capture phase so the paragraph under the footprint
  no longer takes focus; the rail also stops 12px above the `data-scroller` box's foot; and
  `data-below` no longer observes all of body (font-proofer restyles inline on every keystroke).
- GESTURES.md §13, G76-G82; `tests/behaviour/themeStack.spec.ts`; the system page's "The theme
  stack, vertical" chapter, two phone frames (`data-scroller` scopes each to its own box).

## 2026-10-07 -- the zoom control, and the theme switch's stacked alternate

**A new primitive from a scratch prototype.** Two study pages grew a zoom slider under their
Auto / Light / Dark chips; Mark asked for it as a primitive that can always sit under the theme
switch, "like an alt version of that primitive". `src/zoomControl.js` + `.css` (plain script,
like dialHandle.js; no React form): `<div class="wm-zoom" data-target="#page">` renders
zoom_out · the dialHandle rail with the percentage in the lozenge · zoom_in · fit_screen, and
applies CSS `zoom` to the target. GESTURES.md §12, G58-G65; `tests/behaviour/zoomControl.spec.ts`.

- **Anchored top-left.** Plain `zoom` on a centred wrapper grows it both ways and its auto
  margins shrink, so the page slid left under the reader. The control pins the target's 100%
  width and divides its left margin by the zoom: it grows right and down, nothing reflows, the
  document scrolls. A baseline at 200% is exactly twice as far down on macOS and 1px off on the
  Linux runner, where Chrome's whole-pixel ascent at each size does not double; the prototype's
  per-paragraph re-seat was a page's job for its absolutely placed text and is not here.
- **A target can be several boxes.** GliffDiff, the first host, keeps its theme switch in each
  view's sticky title row, so the control lives inside the view it zooms: its target is
  `.view > :not(.view-header)`, every block but the row, each zoomed and anchored on its own.
- **`sideEffects`.** package.json declared only `*.css` side-effectful, so a bundler that imports
  the plain script for its effect (`import 'shared/src/zoomControl.js'`, GliffDiff's Vite build)
  dropped it whole and `window.wmZoom` was undefined. `./src/zoomControl.js` is listed now.
- **No invisible range input.** The prototype laid a zero-opacity `<input type=range>` over the
  rail and sized its thumb to the lozenge with two measured variables. The rail is the slider
  itself now (role=slider, as dialHandle.js does): press the lozenge and it does not jump, press
  elsewhere and it jumps there; arrows, Home, End; no wheel (G33).
- **Keys.** + − 0 from the control or from anywhere on the page that is not a field, never with
  Cmd/Ctrl/Alt (the browser's own zoom). `data-keys="local"` limits a control to its own focus,
  for a page with more than one -- the system page's demo is local.
- **The stack is CSS.** `.wm-theme-stack` (themeSwitch.css) puts the theme row and the zoom row
  in one `max-content` grid column: both stretch to the wider, so they share a width and a right
  edge without the prototype's measured `width`. The rail is `flex: 1 1 0` with a 6rem floor, so
  under the chips the zoom row takes their width; under the three marks, which are narrower than
  that floor, the marks take the zoom row's. Rows 27 (33 on touch), `--spacing-02` apart. The
  switch alone is unchanged.
- **Touch.** icon.css floors every `.wm-icon-btn` at 44 in `@layer wm.icon`, which no
  wm.controls rule can reach; the zoom row's marks are held to 33 in that same layer, so the
  row is one control tall beside the chips, as the prototype was.

**Round 2, the same day: it folds into one mark.** Mark asked whether it should rest behind one
icon and transform out of it, and whether it should then sit under the theme switch or to its
left. Both are built so he can choose (GESTURES G66-G71):
- `data-collapse` rests as one 27px `.wm-icon-btn` showing `data-icon` -- frame_inspect
  (default), pageview or feature_search. A press grows the box from the mark to the control over
  `--dur-med`; Escape or a press outside folds it (round 3 below changes what the mark does). Reduced motion
  swaps the states. Open/closed is stored with the value: `"170 open"`.
- `.wm-zoom--left` in a `.wm-theme-row` (themeSwitch.css) opens leftwards over its own row from a
  27px footprint, so nothing in the row or below it moves; its rail is a fixed 8rem. The open box
  lies on `--zoom-ground` (transparent by default, a knob declared at :root like dialHandle's).
- The rail's floor goes from 6rem to 10rem: at 6rem a 350-point range had about 46px of travel
  under the chips. The stack is now wider than the chips when open, by 78px.

**Round 3, the same day: the mark stays, and it is the reset.** Mark: clicking it "would collapse
and return to default view". So the mark no longer fades into zoom_out: it sits at the control's
RIGHT end, the control opens leftwards out of it, and it stays put, filled -- Material's FILL axis,
0 -> 1 over `--dur-med`, which the subset already carried (all four axes survive the cut; nothing
to pay). Pressed while open it closes AND goes back to 100; Escape and a press outside close and
keep the value. With the mark as the reset, fit_screen left the control and the subset
(cut-icon-subset.py grew a `-name` to drop one; lint-icons is the check that nothing still draws
it). In the stack the mark keeps the right end of the zoom row; without `data-collapse` it is only
the reset.

**Round 4: the mark becomes the dial.** Mark's choreography, verbatim in spirit: "three magnifying
glasses animating out of a box, one goes back into the button with a fill, the last two lead to
the extremes and the 100% pill pulls out of a rule". The box no longer animates its width -- the
layout jumps to the open state, and a 600ms Web Animations timeline (2.5 x `--dur-med`) plays over
it on transform and opacity only: the mark fills in place; zoom_out and zoom_in rise out of it and
fly to the ends and crossfade into the real buttons; the rule draws leftwards between them; the
lozenge pulls out of the rule at 100 and slides to the saved value. Close ("close just brings the
two magnifiers into box?") is one beat: the two fly home, the rule retracts under them, the mark
unfills. A third magnifier that went back into the box was tried and dropped ("no need for the
3rd one"); the `search` mark it needed left the subset with it. motion.css has no easing tokens, so the
curve is the case study tester's unlock curve, cubic-bezier(0.2, 0.7, 0.2, 1), named in a comment.
The docs chapter carries the choreography as an animated SVG composed from the live keyframes
(docs/assets/zoom-morph.svg, scripts/zoom-morph-svg.mjs), not a recording.

**Round 6: the mark keeps the zoom; the lozenge is the reset; capture.** Settled with Mark: the mark
only opens and closes, and closing never changes the zoom. The reset moves to a press on the
lozenge (its numerals count down as it slides home); `0` still resets. Shut at a zoom other than
100 the value stays on show left of the mark (ui role, tabular, muted, no pill) and the mark stays
filled, so a zoomed page is never mistaken for one at its own size. `data-capture` ("TAKE OVER the
browser zoom/pinch when you're active/mousing the right column") cancels a pinch (ctrl+wheel;
Safari's gesture events) and Cmd/Ctrl + - 0 over the target, or a region it names, and drives the
control instead, opening it if shut. Listeners sit on the region, never the window: outside it
the browser zooms as ever. Off by default; GliffDiff turns it on over its stage. G72-G75.

**Round 5: one glass, split in two, pulling the rule.** Mark replaced the two-magnifier open with a
strict sequence, now GESTURES G67: one magnifier (`search`, back in the subset, `?v=94`) leaves the
mark as it fills and zips to the lozenge's place at 100; it becomes zoom_out and zoom_in, which
travel to the ends pulling the rule out from the centre (a clip on the full-length hairline); the
lozenge appears as a 6px dot and grows round the readout a numeral a beat, 1, 10, 100, 100%, then
slides to the value. Close folds it back in 300ms. The lozenge and readout grow by clip-path (round
ends), never layout. Two defects Mark saw in the SVG, both the SVG's: the filled mark showed the
outlined mark's lens through its own (the two drawings were stacked, not cross-faded), and the
rule showed through the "100%" (the readout was a knockout). The SVG now cross-fades the drawings
and fills the numerals in the ground colour. The live control had neither: one glyph in the mark,
the rule painted before the lozenge.

**The rule runs the whole rail.** dialHandle's hairline runs from the lozenge's centre at min to
its centre at max, which is right for a dial whose pill is mid-rail; in the zoom control the pill
rests near the left end at 100%, so the rule read as a stub to its right that stopped short of
zoom_in ("not wide enough"). The zoom's rule now spans the rail edge to edge, under the lozenge.
dialHandle keeps its own convention.

**The default mark is pageview.** Mark: frame_inspect "doesnt have a fill". Rendered at FILL 0 and
1 from the subset: frame_inspect is byte-identical (no fill drawing), pageview and feature_search
both fill. pageview is the default; feature_search stays as the alternative; frame_inspect left the
subset.

GliffDiff, testing at 350%: the actions panned away with the proof. That was the host's (its
title row lives inside the scroller), fixed there: the cluster is pinned to the window's top-right.

 (cut-icon-subset.py), then pageview, feature_search and
frame_inspect, then fit_screen and frame_inspect left again: 93 ligatures, `?v=93`. The prototype had loaded them from Google as a second family, because a
second face under the same name replaces the first. `dist/dial.css` rebuilt for the new URL and
the stack rule (dial-entry imports themeSwitch.css). System page: a chapter in Interface after
the chips -- the stack zooming a sample card, the markup, the keys.

## 2026-10-06 -- the bench hero follows its own rule

**The grid bench was the one page in the docs that broke the row rule it teaches.** Its hero is
a nine-line lede paragraph (18/27) beside 16/24 notes: 27 is not a multiple of 24, so four lines
in five missed the notes' lines, and it sat in the spec's `KNOWN`. First fix tried: size the lede
up to 45/48 like the homepage headline. Wrong for this block: a running paragraph at display size
is a wall of type and the chapter opener loses its voice. The nuance, now in Recommendation 3: a
headline beside text takes a multiple of two or more; two blocks of running text take one, the same
lead. So the notes are 16/27 (page-local `.hero-notes`, lead 27, every line meets a lede line);
the other candidate, the lede at body 16/24, meets too but flattens the opener, so the lede keeps
its role. The `KNOWN` entry is gone.

The homepage's `.work-item` entry narrows: wordmark #54 (34c0453) shipped the stepped headers
(45/48, 39/42, 33/36 beside captions 24/21/18). Against that checkout the homepage passes checks
10-12 at 1440, 1024 and 390; at 900 the work rows still report a 33 lead beside a 24 caption (the
681-1023 range is still fluid). So the entry returns, scoped by a `below: 1024` width field, and the
1440 and 1024 checks stay live; it goes when wordmark steps that range.

## 2026-10-06 -- the row step: sized leads, folio elements on the step

**Side-by-side text drifted after line 1, and the fix was going to be a runtime rounding.** A
lede at 39 beside a sub at 27 shares one line in three; the homepage's headline at 39 beside its
caption at 24 shares almost none. The draft before this (#96) rounded the larger lead up to a
multiple of the smaller at render, and the Cal Sans lede went to 54, which spaced out a face with
short ascenders and tight letters. Settled instead as a lead and size rule: the baseline grid is
3px and never changes; in a row of side-by-side text the smallest text lead is the row's step,
and the larger text is SIZED so its lead is a whole multiple of it (the homepage headline 36/39 ->
45/48 beside a 24 caption, not 36/48). Nothing rewrites a leading. The small lines are the row's
macrogrid: rules, dots and folio marks sit on multiples of the step from the shared first
baseline (the caption's rule and dot at -24).

`gridSnap.js` measures the step on every pass and writes it as `--row-step` on each item of a
`.wm-baselines` row with side-by-side text (grid.css declares it unset per item, so a nested row
never inherits). `grid.spec.ts` gains three checks: **a row shares its lines** (#96's check, kept
as the enforcement, with the step taken from the row and its lines from the row's shared first
baseline), **folio elements sit on the row step** (a non-text box's top or centre within 0.5px of
a step line, and `--row-step` published), and **text keeps one step of white** (around a
title, the text above and below keeps one step from its x-height). The x-height is read from
pixels: Cal Sans's x runs .515-.535 em across its axes and canvas ignores axes, so an `x` in the
element's own font is drawn at 8x by a transform, screenshot and scanned; it reads 23.9 at 45px
600, as fontTools does (1062/2000). With 45/48 that leaves 24.1 of white between a baseline and
the next x-height: one step, x-heights on the half lines. The recommendations that follow from it
are nine numbered rules, in GRID.md §2 and in the system page's Grid part as a chapter after
Baseline.

Known offenders, listed by page and row in the spec's `KNOWN` and printed, not failed: the Cal
Sans hero (39 beside 27; it stays for now), the grid bench's hero (drawn after it, 27 beside 24)
and the homepage's work rows (39 beside 24 until wordmark ships 45/48). On the docs the safe-area
check finds nothing to move: no title on the system page or the bench has text inside one step.
`tests/fixtures/grid-step.html` replaces #96's grid-lead fixture: a passing 45/48 row with its
rule and dot, a one-line byline and a micro note (no step), and negative cases the spec requires
it to report -- 39 beside 27, a rule at -30 in a 24 row, an eyebrow 30px over a 45/48 title --
plus a drawn stage of the step lines, half lines and x-height. Docs rebuilt (`docs/grid.html` and
`docs/index.html` inline gridSnap and grid.css); the system page also gains the chapter, which
shifts the Type part's later chapter anchors by one.

## 2026-10-06 -- the row rule grouped columns by where the nudge left them

**The Cal Sans hero's lede and sub sat three px apart at 1024 and the row rule never ran.**
`gridSnap.js` finds a `.wm-baselines` row by grouping children on `getBoundingClientRect().top`
within 1px. A column that is itself the text block (a `p.t-lede` beside a body `p`) carries
grid.css's baseline nudge as a relative `top`, up to 2px and different for different leads, so two
columns whose boxes start on one row landed in two groups and each was alone. It was fine at
1440, 900 and 390 only because the nudges happened to agree or the columns had stacked. The key is
now the box's top BEFORE the nudge: `rect.top` less the child's own computed `top` when it is
`position: relative`. That is exact, where widening the tolerance to the 3px unit would also have
merged rows that really are one line apart. The spec's "a row meets" check grouped the same way
and so could not see the miss; it takes the same pre-nudge key. `tests/fixtures/grid-row.html`
(a lede beside a `t-micro` note, nudges 4px and 0px) failed it on main, first baselines 15px
apart at 1440 and 1024, and passes now. 1024 joins `WIDTHS` in `grid.spec.ts`, so every page on
the grid is held where the 24 columns begin. gridSnap is not in `dist/`; the docs were rebuilt
because `docs/grid.html` and `docs/index.html` inline it, and only that hunk changed.

## 2026-10-05 -- the system page's baseline rule was scoped twice

**The `browser` job went red on main when the docs were rebuilt.** The "A component moves whole"
demo in `docs/system/pages/grid.html` carried `#s-type .part-1 .gx-srow.whole > span,...` as a
hand-written, already-scoped selector. `build.py`'s `scope_selector` prefixes every selector of a
comma list with the section and part, so a rebuild turned it into `#s-type .part-1 #s-type .part-1 ...`,
which matches nothing. The value lost `align-self: baseline`, fell back to centre and sat 4px above its
label (`grid.spec.ts` check 9, system page at 1440/900/390). The committed `docs/index.html` had
been patched to the single prefix by hand, so it was green until the bot's "rebuild docs for a font
bump" regenerated it from the source. The source now writes the bare `.gx-srow.whole > span,
.gx-srow.whole > output` like every other rule in the file, and the prefixer is left alone: a source
page is unscoped CSS, and a rule that scopes itself is the bug. A rebuild is stable (two runs, same
bytes) and changes only that one rule in `docs/index.html`.

---

## 2026-10-05 -- `--grid-col` no longer takes the margin off twice

**Every `.wm-card` in a `.wm-grid` started about 8px short of its column line.** `--grid-col` was
`(100cqw - 2 * --_m - gutters) / cols`. But `.wm-grid` is a size container with
`padding-inline: var(--grid-margin)`, and `cqw` measures a container's *content* box -- the margin
is already out of it. So the margin came off twice: at 1440 a column computed 20.2px against a real
28.6px, and a card's padding (one column + one gutter) landed 8.4px before the next column line.
`.wm-cols` has no padding and was right all along, which is why nothing looked wrong in the
breakers. The fix drops `2 * var(--_m)` and the two `--_m` declarations; the comment that said
"margins included" was the wrong belief written down. `tests/behaviour/grid.spec.ts` now reads
`--grid-col` through a `width: var(--grid-col)` probe inside a `.wm-grid` and a `.wm-cols` and holds
it to a real grid track, at 1440 and 390; it fails on the old formula (20.19 vs 28.59, 14.83 vs
18.16). Consumers: `wordmark/css/main.css` already measures a column from `100cqw` itself because
of this; once shared/ is bumped that local copy can go back to `--grid-col`.

---

## 2026-10-04 -- the grid spec checks that a unit's words share a baseline

**A rail row's value field sat 2px under its label and nothing noticed.** The row rule
(`.wm-baselines`) aligns siblings, and gridSnap moves a `--snap-unit: 1` component whole by its
first line -- so nothing ever looked at the words *inside* one. `tests/behaviour/grid.spec.ts` now
does (check 9 in GRID.md section 5): inside every unit, runs on one line of the unit have the same
baseline within 0.5px, unless the unit or run is `data-baseline="free"`. Baselines are measured, not
inferred from boxes: the Range's first client-rect bottom less the face's descent (one probe per
font); input values are read from their content box. A wrapped unit is judged per line.
It found the first offender on its first run: the system page's "component moves whole" slider
row, whose value was centred beside a 26px label (4px up); fixed with `align-self: baseline` on
the label and output. The real source of the rail drift is `.slider-label`, now a two-column
grid on `align-items: baseline` (`AxisSlider.css`, and `alignment.spec.ts` gains "a dial row is
one baseline"). The skip clause strips the first path segment for any host, and
The bleed-gutter lines in `alignment-lines.json` land with the two app pages, after the app PRs merge.

## 2026-10-04 — the arrows join the icon face

89 names. The case study's Highlights slideshow gets back/next buttons drawn from the face:
chevron_left and chevron_right, with arrow_back and arrow_forward in the same cut. Re-cut with
`scripts/cut-icon-subset.py chevron_left chevron_right arrow_back arrow_forward`, which also
moved the face URL to ?v=89.

## 2026-10-04 -- pages keep the margin, tools bleed, breakers, and the macOS shadow

Mark's call: the homepage, the case study, Kernpare and the opsz proofer are pages and keep the
margin (and may break out of it); font-proofer and ReCal are tools and have none, ever. Three
additions to `src/grid.css`, written up in GRID.md under "Pages and tools":

- **`.wm-grid--bleed`**, on a grid or once on `main`: `--grid-margin: 0`, columns edge to edge,
  gutter kept. Text is still never flush: a child touching a window edge pads one gutter on that
  side, computed from its `--start` / `--span` (`max(0, 2 - start)`, `max(0, start + span -
  cols)`), not left to each app. An auto-placed child counts as column 1 -- the one guess, and
  the rule names it.
- **`.wm-break`, `--left`, `--right`**: a margined grid's child whose box runs to the window, its
  text padded back to the margin. `.wm-cols` inside one lands on the page's own columns for
  free, because the breaker's content box is the page's column area.
- **`[data-shot="mac"]`**: the window screenshot's shadow cut out of the layout. Measured on the
  case study's shots: a native 2x capture carries 112 / 112 / 76 / 148 px of shadow (l r t b),
  and its 2000px exports carry 72 / 72 / 49 / 95 -- the same pixels scaled by .643, while the
  fractions of width differ (.067 against .036). So the tokens are capture px, not a ratio, and a
  resized file states `--shot-scale`. Percent margins resolve against the containing block's
  width on all four sides, so `100% x n / (w - l - r)` sizes and shifts the image with no
  wrapper; gridSnap.js writes the file width the CSS cannot read, and the rules wait for it.

The grid spec judges a bleed root's text against one gutter and says so in its report, judges
breakers' text (not their boxes) against the margin, and judges a flagged shot by its window. A
new fixture, `tests/fixtures/grid-bleed.html`, is in `PAGES` and has a geometry test of its own.
The system page's Grid part gains "Breakers and tools", two more 1440 sheets with the
font-proofer shot on columns 11-24; the bench gains a breakers section. The first cut of the
sheets put everything past column 24: the overlay's column `<i>`s fill every cell, so an
auto-placed item is pushed into implicit columns, and a 390 viewport re-placed the 1440 sheet
on `--span-md`. Each sheet item now names both.

## 2026-10-03 -- the grid spec checks the margin, and the homepage joins it

**The copy at x=0 passed.** The wordmark homepage's unlayered `* { padding: 0 }` reset beat the
layered `.wm-grid` padding-inline, so the text sat flush against the window edge and every
baseline, row, refusal and layout check stayed green -- they judge heights and overlaps, never
where the column starts. `tests/behaviour/grid.spec.ts` now resolves `--grid-margin` (a probe
`div` of that width, since it is a `clamp()`) and asserts every block gridSnap measured has its
text inside it, left and right, reporting `tag.class at Xpx, margin is Mpx`. With the reset
injected into the homepage the spec fails at all three widths (text at 0px, margin 20px at 390).
The homepage is a fourth page in `PAGES`. The system page opts out of the margin only: its edges
belong to the doc shell (a rail at 1440, 20px below 1080), and its copy is on the line, so
`data-nosnap` was not an option. The first cut also flagged every card of a full-bleed
carousel for ending 4,000px right of the viewport; text in a scroller that really scrolls is
now judged by where it starts.

## 2026-10-03 — the dial's hairline stops at the lozenge; the lozenges are one width

Two looks from a screenshot of three vertical dials at their minimums. The rail's hairline ran the
whole rail, so at min it ran on below the pill and poked out under the ground ring; it now runs from
the lozenge's centre at min to its centre at max (`inset-block` / `inset-inline` from the same
--hd-inset knobs that stop the lozenge), so the pill always covers the line's end. That exposed the
inset itself: 12px was a guess, and the pill is not the 20px it was assumed to be -- a text input
takes its face's own line box (15px for system-ui at 12px), so the input is now pinned to 1.25em
and the inset is arithmetic: 15px, 17px on touch (the comment at :root has the sums).

The other: the lozenge was `field-sizing: content` with a 2.25ch floor, so "0" was a stub, "0.00"
was wide, and a value gaining a digit made the pill breathe as it moved. dialHandle.js now sets
--hd-chars on each lozenge, the longest of fmt(min), fmt(max) and "auto", and the input floors at
that many ch. Widths differ BETWEEN dials by design (each is as wide as its own range) and are
constant within one; content sizing stays so a longer typed value still fits. Case-study axes: wght
3, GEOM 3, opsz 4 (it has an auto, and "auto" is four characters), YTAS 4, SHRP 3, ital 4.
`--hd-chars: initial` is declared like --chip-color so token lints do not fail on a runtime var.
tests/behaviour/dial-handle.spec.ts holds both, on tests/fixtures/dial-handle.html.

## 2026-10-03 — the icon face's URL follows its glyph count

`visibility` rendered as a "V" on wordmark.nyc the day it joined the face: the subset is re-cut
under the same file name, so browsers and the Pages cache kept the old one, which has no such
ligature. The URL is now `MaterialSymbolsOutlined.woff2?v=85`, the ligature count. A cut that adds
a name changes the count, so `cut-icon-subset.py` rewrites the query in src/*.css as it writes the
faces, and `lint-icons.py` fails when the two disagree. The cost is a rule that only moves when
the count does: a cut that swaps one name for another would need a manual bump.

---

## 2026-10-02 — four grid follow-ups: a relative unit row moves, ?grid on a tall page, stages out of grid.css, the reset trap

**A unit row a host made `relative` now moves.** gridSnap.js wrote `top` only on a `--snap-unit: 1`
row it found `position: static`, so a row positioned for its own guide or badge never moved; the
docs demo carried `.gx-srow.whole{top:var(--snap,0px)}` to cover for it. The write now always
puts the shift on a static or relative row (static ones are made relative and tagged `data-snap`
as before; a host's relative one gets the `top` and no tag), and leaves absolute, fixed and sticky
boxes alone. The workaround is gone; the demo's right-hand row still moves whole, and its caption
prints the shift (2.66px at 51px above, 1.66px at 52).

**`?grid` draws its lines on a page of any height.** The baseline canvas was the height of the root
and went blank past 65,535 device pixels -- the system page is ~47,000px, so 2x was dark. It is now
one fixed canvas the size of the viewport, redrawn on scroll with each root's lines offset from
the root's current top. At 1440 x 2, scrolled to the bottom (scrollY 46,448), mid-page and the top,
the canvas has a line every 6 device pixels (3 CSS px) in every case.

**grid.css no longer reaches into a stage.** The `.wm-lines :where(...)` rule (line-height,
position, top) and the `.t-*` `--lh` rules end in `:not(:where([data-nosnap], [data-nosnap] *))`.
build.py's shell had to undo them with a `revert-layer` rule; that rule is deleted, and GRID.md §6
no longer tells adopters to add it. The `:where` inside the `:not` is deliberate: a `:not()` counts
its argument, so a bare `:not([data-nosnap] *)` would have lifted the rule from (0,1,0) to (0,2,0)
and a page's `.card p` would have stopped outranking it. The system page's stage chapters
(472 elements at 1440 and at 390: rect, leading, position and top) are identical before and after.

**The universal-reset trap, recorded and held.** A host's unlayered `* { padding: 0 }` beats the
controls' layered padding, so chips drew 17px tall and still sat on a line, which the grid spec
cannot see (the case study, which now leaves `.wm-chip` out of its reset). Written into chip.css's
header and GRID.md's checklist (step 9): leave `.wm-chip, .wm-btn, .wm-select` out of the reset, or
put the reset in a layer below `wm.controls`. Three ways to survive it were weighed: (a) a note
alone changes nothing for the page that never reads it; (b) `padding-block`/`padding-inline` lose
to a universal `padding: 0` all the same; (c) `min-height`, in the layer beside the padding, which
no padding reset touches. Chosen: (c) plus the note. chip, button and select declare `box-sizing:
border-box; min-height: 27px` (the small chip 18px), the same number the padding computes to, so
nothing moves where the padding survives. It keeps the HEIGHT on the line, not the padding: a
reset page gets the box and a label flush against its hairline, which is why the note stays the
fix. tests/behaviour/line.spec.ts has a second test, the same fixture plus an injected
`* { padding: 0; margin: 0 }`, asserting 27 / 18 / 27 / 27 (33 and 45 on touch); it failed at 17
before the change.

## 2026-10-02 — visibility and visibility_off join the icon face

85 names. The case study's census card draws the eye over "1.4M views" at 72px, wght 100,
opsz 48, FILL 0, the way the bookmark sits over "12.6K bookmarks". visibility_off came along
because it is the same cut. Re-cut with `scripts/cut-icon-subset.py visibility visibility_off`.

## 2026-10-02 — the grid is a standard; the system page is on its line

Grid roll-out, step 2. GRID.md says what the grid is the way InDesign would: the columns and
why 24 and 12, the line and the seven leadings on it, what `.wm-lines` computes and why the
ascent is rounded, the row rule, what gridSnap.js measures, the lint's three keys, what the CI
spec asserts, and the order a page adopts it in -- every step written after a trap, from the
Closer Look columns that shipped at 18px to the stat figures that did not fit five across.

The system page shows it. The Grid part rides inside 01 Type, as the ramps ride inside Color,
because the poster says six laws and the grid is the type's own measure; its two chapters, Columns
and Baseline, are in the rail under Type: the columns at 1440, 900 and
390 as real `.wm-grid`s with each width's numbers set on them and scaled to fit, the baseline with
a paragraph to flip back to 1.55 and watch walk off, the seven roles over a `?grid`-style
overlay cut to each demo, three cards whose first baselines meet (the third by its last line),
and a pair of slider rows under an off-unit block -- the label snapped alone slides off its thumb, the row
that moves whole stays level -- with a chip that steps the block 48 to 52px (the first version moved
2px and nobody could see it). type.css and chip.css are
inlined for the part alone (PRIMITIVE_CSS_PART); grid.css and gridSnap.js are the shell's,
once, because a section-scoped gridSnap.js has its document queries rewritten to the section.

And the page is on the line: `<main>` is the `.wm-lines` root, so the README, the section
numbers and the Grid part share one set of lines, and the page joins the grid spec at all three
widths. The other chapters are not, and say so (Type's own page and its favicons are stages around the Grid part): each is a stage, data-nosnap, and build.py's
OFF_LINE records what putting it on would cost (the controls h1 is 40px at `normal` and would be
set solid at 24; 3,704 cells of usage table made one snapper pass 1.7s; the type chart is SVG
text the snapper can measure and cannot move). data-nosnap stops the snapper but not grid.css,
which is CSS, so the shell hands a stage's leadings back with `revert-layer`; measured, those
six chapters lay out to the pixel as they did. The page is NOT on the columns -- it is still
the rail and a 1080 measure -- and `?grid`'s lines do not draw on it past 65,535 device pixels,
which it is on a phone or at 2x.

## 2026-10-02 — the roles lead on the line; the chip, the button and the select are 27

Grid roll-out, step 1. type.css's seven leadings are `round(nearest, <ratio>em, var(--bl))`
now: still em, so they follow the reader's text size, and each lands on the 3px line at
whatever size that is. The ratios moved to make that true at the 16px root -- micro 1.2 → 1.3
(12), ui 1.4 → 1.25 (15), body 1.55 → 1.5 (24), title 1.2 → 1.15 (30), display 1.1 → 1.12
(51, written past the tie: 49.5 rounds UP in round(nearest), and a leading on a tie is one
browser rounding from the line). grid.css's --lead-* are aliases of these, with the px as
fallbacks for a page without type.css; .t-display takes --lead-display. type.ts gains `line`
(the px) and emits the same round() from type(); the parity lint checks ratio, line and that
no product sits on a tie. Every fallback in src/ that said `1.4` says `15px`.

The controls: height = leading + 2 × padding with the hairline INSIDE the step, so the chip
(27 already, by accident), the button (30.8) and the select (29, and never the button's
height beside it) are all 27px, nine units; the small chip 18; the touch floors 33 and 45.
tests/behaviour/line.spec.ts holds the computed leadings and the control heights on a fixture
that loads only src/. The case study is unaffected: its stylesheet sets every --lh itself.

## 2026-10-02 — play_arrow and pause join the icon face

83 names. The Cal Sans case study's Highlights section is getting a slideshow mode with a
pause/play bar (the case-study session asked for them rather than drawing inline SVGs). Re-cut
with `scripts/cut-icon-subset.py play_arrow pause`; lint-icons clean, both copies equal.

## 2026-10-02 — the value in the handle is a primitive; a row moves only what it aligns

`src/dialHandle.js` + `dialHandle.css`: variant 03 ("Value in the handle"), until now a demo drawn
on the system page, is a plain-script primitive -- the case study needed six vertical dials
beside a word on a page that loads no React, and Mark pointed out the vertical dial already
existed, so it is one code now: the docs card mounts the primitive. Horizontal or vertical,
typeable number in the lozenge, drag the rail, keyboard on the rail, an optional auto state, an
optional icon and a `caption` for when the full label is too long for its column. Writing the
docs test found a real bug: a host echoing a clamped value back into the field mid-word turned a
typed "90" into 75. A deliberate change (drag, keys) rewrites the field; a value from outside
does not while it has focus. The first focus ring was a capsule the size of the column; it is on
the lozenge now. Its knobs (`--hd-rail`, `--hd-id`) default at the root, not on the dial, so a
host can set them on any ancestor.

The icon face grows to 81 names: `bookmark`, `call_merge`, `star` and `public`, drawn thin (weight
100, the 48 cut, at 72px) as the marks of the case study's highlight bento -- a sleek line where a
bento would have a photograph.

`gridSnap.js`: a `.wm-baselines` row now moves ONLY the block it aligns. It moved every block in
the item, so a card whose big word sat 3px above its neighbour's had its bottom-anchored text
pushed 3px (and a half-size figure's text 45px, past the card) -- the very bottom lines Mark
asked to meet. The other blocks keep the snap they measured for themselves.

## 2026-10-02 — the triplet, visible again

Card 05 on the system page had drifted two ways. In light mode it was invisible: AxisTriplet
paints its ink as `rgba(var(--text-rgb), a)`, whose fallback is the dark ground's 232, and the
page's bridge handed the controls chapter `--text`, `--text-muted` and `--text-dim` but never
`--text-rgb` -- so the triplet drew near-white at .38 on a light page. The bridge carries it now,
per theme. And under the Vertical toggle its heads collided and its columns clipped: the toggle
turned every rig into a flex row, and a triplet has no vertical form -- three numbers on one
line IS the control -- so Vertical leaves it alone, and its note says so.

## 2026-10-02 — the line is a rule, not a convention

Two checks, so a page on the grid cannot drift off it quietly.

The INPUTS, in `scripts/lint-tokens.mjs`: a `lines` rule for files listed in a consumer's
`.tokenlint.json`. In them every `line-height` is `var(--lh)`, a `--lead-*` token or N x 3px;
every `--lh` is one of those or `round(..., var(--bl))`; every vertical space (margin/padding
top, bottom and block, row-gap, a shorthand's first and third) is N x 3px, a token or a
rounded unit. `linesSkip` names a demo's own insides by selector, since a line-based lint can't
see the DOM. `only` lets a site join one law at a time: wordmark.nyc runs `lines` alone, and is
now a consumer leg. It flags all 73 off-line values in the case study as it was before the grid,
and each of a planted 1.4 / 10px / 25px.

The OUTPUT, in `tests/behaviour/grid.spec.ts`: the demo and the case study (the site checked
out with `shared/` at the commit under test), at 1440, 900 and 390. Every block gridSnap.js
measured has its first baseline on a line; a block of more than one line has a leading in
whole units (the snapper only moves first lines -- a planted 1.4 on the studio prose fails
here); every .wm-baselines row meets; nothing was refused. It reads `wmGridSnap.blocks` and
`wmGridSnap.firstLine`, so it judges exactly what the snapper judged.

Writing it found a real defect: a block inside another block (a link's 56px ring) was measured
twice and shifted twice. A block inside a measured block now travels with it.

Then the first thing the grid shipped broke on a phone and both checks were green: `.look` had
gone onto 12 columns and its six items had no span, so below 961px they sat in one column each,
18px wide, their contents drawn over one another (wordmark #38 fixed it, 2026-10-02). Baselines
were on the line throughout -- the lint and the spec test the LINE, not the layout. So the spec
grew a layout check: no box narrower than its in-flow contents (text, or visible in-flow
children -- not scrollWidth, which counts a handle parked outside its row on purpose), and no
grid or flex siblings drawn over each other. Removing the one-line fix fails it on exactly the
six items; it also found the demo's own heading 6px wider than its column at 390.

## 2026-10-01 — the grid

`src/grid.css` + `src/gridSnap.js`, on trial in `docs/grid.html` and adopted first by the Cal
Sans case study. 24 columns, 12 below 1024 (12 divides 24, so halves and thirds survive a
phone; 30 lost because calsans splits 5:7, which is 10 | 14 here and 12.5 | 17.5 there). A 24px
gutter, 12 on a phone, and the case study's margin as everyone's. Cards step their contents in
one column + one gutter (rule A: the hanging version overlapped neighbours).

The line is 3px -- the leading subdivided, like 12/15 on a 3pt grid -- and body is 16/24, which
1.55 never divided. Getting baselines, not boxes, onto it took three discoveries, each now in
the file: type.css's .t-* classes are unlayered, so the line rules can't live in a layer; the
browser rounds ascent and descent to whole pixels and floors an odd half-leading, so the nudge
does the same; and nothing in CSS can know where a block starts after an image, so gridSnap.js
measures that after layout and sets --snap (glyphs only, under one unit). The demo puts 53/53
baselines on a line at 1440, 49/49 at 900, 70/70 at 390; the case study goes from 1/125 to
117/125, the rest being ornaments placed on purpose (pill arrows, counters, rings).

## 2026-10-01 — the chip

`src/chip.css`: one of a set, every option visible, the chosen one filled. Three apps had
drawn it three ways -- ReCal's GEOM zone chips, font-proofer's preset bar (bare words, the
chosen one boxed), Kernpare's context radios-then-chips. Mark's brief: ReCal's grammar at the
preset bar's size, and forward-view -- the state reads at rest, never only on hover. So the
unchosen options are outlined, not bare, which is the one thing that visibly changes in
font-proofer. `--chip-color` gives a chip its hue; `--small` is the lens size; `--switch` is a
modifier beside a set (dashed at rest, the secondary fill when on), never one more option.
`data-label` reserves the chosen weight's width, ReCal's no-reflow trick, as a zero-height
line rather than a grid, so it works on a bare word. ReCal's own zone chips stay: their HDR
light is theirs. The coarse-pointer floor is 32px, not the button's 44 -- a row of chips at
44 is a toolbar.

## 2026-09-27 — sync_alt joins the icon face

77 names. Kernpare's context `rev` switch and ReCal's landing-page compare button (`(Geist ⇄)`,
a text arrow until now) both draw it. Listed in the marks census under Drawn today; the face
was re-cut with `scripts/cut-icon-subset.py sync_alt`.

## 2026-09-27 — four icons take the redrawn P, and WMPR the set-6 R

WM Mono's new cut redrew P.ss01, so WMFP, WMOP, WMPR and WMKP are rebuilt from it (same
recipes, three colourways each), shipped to font-proofer, opsz-proofer, Kernpare and this
page. WMPR's R moves to set 6, matching the Type chapter's capitals.
WMKP's K moves to set 6 as well.

---

## 2026-09-27 — the capitals take set 6 for K N R V X, from a new cut of WM Mono

**Mark's picks.** The Type chapter's capitals are set 6 for K, M, N, R, V, W and X (M and W
are the drawn WM), set 1 for eleven, default for the rest, re-exported from the new cut
with its redrawn set-1 A and B (`make-favicon.py --specimen`).
The six lockups sit three and three (two by three on a tablet, one column on a phone)
instead of four and two.

---

## 2026-09-27 — Type ends with the favicons

**A chapter at the end of 01 Type: the WM Mono capitals, then the lockups.** All 26
capitals as the icons use them -- set 1 where the font has it (12), M and W from set 6
(the drawn WM), the default for the rest -- each labelled with its source and drawn in
the page ink, so it follows the theme. Then the six shipped icons (WMFP, WMGD, WMOP,
WMPR, WMWM, WMCS), each in its light and dark colourway on the ground it is for. The
font is Mark's and not in this repo, so `scripts/make-favicon.py --specimen` exports the
outlines to `docs/favicons/ss01-uppercase.json` and the builder draws those; the icons
are inlined as data: images so the self-contained build carries them and their own
`<style>` cannot reach the page.

---

## 2026-09-27 — ReCal's icon joins the family

**WMCS, set 1, widened.** C.ss01 and S.ss01 under the drawn WM, in the three colourways,
now in `docs/favicons/` beside the other seven and live on ReCal (MarkFonts/ReCal, same day).

---

## 2026-09-26 — favicons for the apps, and the script that makes them

**Seven icons, one construction.** Mark's drawn WM over each app's two letters in WM Mono,
the 2x2 grid font-proofer's and ReCal's icons use, each letter widened to its cell:
WMPR (this page, ss01), WMFP (font-proofer, P.ss01), WMGD (GliffDiff, ss01), WMOP (opsz-proofer, ss01), WMKP (Kernpare,
P.ss01), WMMF (Morf), WMWM (WORDMAKE, W + M.ss05). `docs/favicons/` holds all of them in
three colourways -- ink (black, white under a dark scheme; the one a page links), light
and dark (fixed) -- with `recipe.json` saying how each was built.

`scripts/make-favicon.py CODE [--ssNN] [--alt X=glyph] [--fill] [--colorway=...]` builds
any of them. W and M are always the drawn glyphs, copied verbatim from font-proofer's icon
(`scripts/wm-top.txt`); every other letter comes from WM Mono, which is Mark's and not in
this repo (`WM_MONO`). A bottom row whose letters dip below the baseline lifts by the
deepest overshoot, so nothing is cut at the square's edge.

---

## 2026-09-26 — `layers` joins the face; GliffDiff draws four marks

GliffDiff's Preview mode list gives each view a mark, font-proofer's way. Three of its four
were already cut in and waiting for a use: `format_shapes` (characters), `match_word`
(spacing) and `mystery` (metrics, sharing the v3 dial's mark). They move up to "Drawn
today". The fourth, `layers` (overlay), was only in the full face, so it is cut in with
`scripts/cut-icon-subset.py layers`. That makes 76 names and 110 glyphs, and the face grows
by 464 bytes. `format_paragraph` and `text_fields` gain GliffDiff as a second drawer.

---

## 2026-09-26 — one icon face, and the marks grid is the census

**The shipped subset is 75 names now, and there is a script for that.** It was 24. Kernpare
wanted `warning` where it drew a ⚠ character; the index of every mark every app calls upon
found 16 more the full face alone held (WORDMAKE's twelve, the v3 dial's four); and the
type tools' vocabulary was chosen — glyphs, specimen, family, serif, script, slab, the edit
and match marks, the six books, HDR's five states, undo and redo — 34 names cut in before
any app draws them, so a proofer can reach for one without a font rebuild. Growing the
subset turned out not to be `pyftsubset --text`: the face keeps its icons under `rlig`, and
a cut that keeps rlig keeps every icon spellable from the letters asked for — 3,954 of
them, 3MB, on the first try. `scripts/cut-icon-subset.py` prunes the ligature table to the
wanted names first, then cuts. Both copies written (fonts/ and docs/fonts/).

**The system page's marks grid is the census.** Two grids: the 39 drawn today, each with
what it means and who draws it; the 34 waiting for a use. The stepper's arrows left the
grid: a stepper is the house chevron, not a Material mark, and the two arrow names stay in
the face only because a dropdown and a fold-away draw them.

**COMPONENTS.md regenerated** once Kernpare drew `warning` (wordmarktools#9): the marks table
is read from the consumers' mains, and the browser job holds the committed copy to it.

**Baselines re-cut** from the first main run with Kernpare on the house face (run 36264533330):
Kernpare's button, page, graph, table and rail in both themes; the theme marks on the phone
(the re-cut face); and three dial rows whose numerals moved under them when calbuild
published new Cal Sans -- opsz-proofer's weight rows and one font-proofer tracking row.

---

## 2026-09-25 — alignment is tested, and ReCal and Kernpare are tested as apps

**Alignment is a rendered fact.** The lint holds every padding, gap and margin to the
scale and none of that says two labels sit on one line -- that is a sum typed by hand in
two places. `tests/behaviour/alignment.spec.ts` reads the page instead: for font-proofer
and ReCal, the left edge of every named label's text must land on one of the region's
named lines in `alignment-lines.json`, each with its arithmetic. Two disagreements are
recorded as `open` lines rather than approved: font-proofer's mode buttons inset 8 where
its fields inset 12, and ReCal's matrix title 6px right of every other rail label.
Baselines are the next half.

**ReCal and Kernpare as apps.** `recal.spec.ts`: modes, the rail's three panels and back,
the type panel's picker moving the readout, Paragraph swapping its specimen.
`kernpare-smoke.spec.ts`: the fixture opens with twelve pairs, an edit lands and counts,
Revert all puts it back. Eight tests, all green against the builds the browser job makes.

---

## 2026-09-25 — the pair test knows a pair from two strangers

**One more font-proofer test.** Two unrelated fonts dropped together load the last one
alone with no italic companion and no toggle; the DM Sans pair handed over as `a.ttf`
and `b.ttf`, in the wrong order, still pairs, because the app reads the family name
and the italic flag out of the fonts (font-proofer#38), not the filenames. Red against
font-proofer's main until #38 lands.

---

## 2026-09-25 — font-proofer gets tested as an app

**Four tests, two fixtures.** Everything that ran against font-proofer tested the primitive
inside it; nothing tested the app. Now `tests/behaviour/font-proofer.spec.ts`: every mode
opens without an error; a dropped roman + italic pair (the two files Google Fonts ships)
registers as one family, the rail starts on `auto`, and reset returns to it; the UI board
is set in the uploaded face and the chrome outside it is not; a six-axis face makes six
rows named from its own name table. The fixtures are OFL from google/fonts, subset in
`tests/fixtures/`: the DM Sans pair (Latin, ~160KB each) and Google Sans Flex (29 glyphs,
389KB, because six axes of gvar is the weight). Not Cal Sans, because the two board bugs
this guards (font-proofer#33) only show with a face that is not the app's own, and the
pair test is red against font-proofer's main until #34 lands.

---

## 2026-09-25 — margin is a gate

**The 27 sites moved in a day, so the note becomes a failure.** wm-primitives (5), font-proofer
(9), ReCal (11) and Kernpare (2), each in its own PR, each either a step or a derivation
from the size beside it -- half a thumb, a chip's own padding, a grabber's own width.
`MARGIN_GATES` is `true`; margin fails like padding and gap do. ReCal's `App.css` stays
exempt, with its 34 margins, 30 durations and 7 sizes for one later pass.

---

## 2026-09-24 — the package's own margins are on the scale

**Five sites, two kinds.** The margin note from the morning named five in `src/`. Two were
never spacing: the diamond thumb's `-5px` is half the difference between a 12px thumb and
the 2px track, and the stock mark's `-5px` is half its own width. Both are written as
what they are now, `calc()` from the sizes beside them, the way the round thumb already
was -- same pixels, no number that looks like a step and is not one. The other three
were spacing off the scale: the triplet's 10px between rows is 12 (the comment already
said "looser between"), and GlyphPicker's 26 under a group and 10 under its label are
24 and 8. No render baseline covers either, so nothing is re-cut. `dist/dial.css` rebuilt.

---

## 2026-09-24 — margin is the other half of the box

**The lint held padding and gap to the scale and never read margin.** Asked whether
font-proofer and ReCal had been policed for spacing: half. Counted with the new check:
5 sites in this package (two are dial geometry, the thumb and the stock mark centring
themselves with `-5px`; three are spacing in `GlyphPicker.css` and `AxisTriplet.css`),
9 in font-proofer, 11 in ReCal outside its exempt `App.css` and 34 inside it, 2 in
Kernpare's chrome, none in WORDMAKE.

**It reports, for now.** Same `STEPS`, negatives of a step allowed (a `-1px` hairline
pull is the scale mirrored), 0 and auto not judged; `MARGIN_GATES` is `false` and the
sites print as a note under every run. A rule that turned five consumer legs red on the
day it landed would be reverted, not obeyed. The flip is one line, after the sites move.

---

## 2026-09-23 — WORDMAKE joins CI (NEXT.md E1)

**`flattersatz-headless` lands: `StopSlider`, and a measurer without a document.** The
branch was two commits and 75 behind; nothing on main had moved under it except the
changelog. `StopSlider` is the named-stops control WORDMAKE's GEOM rail imports, and
`measurerFrom` is what lets its render workers break copy with no DOM. Both exported
from the barrel (its `Stop` type as `NamedStop`, since gradient.ts already owns `Stop`);
`SLIDERS.md` row 13 is ✅. Its CSS moved onto the duration tokens the linter now asks for,
and the knob's x is an inline transform rather than a new runtime token, because the
consumers that lint `shared/src` each carry their own copy of that list.

**WORDMAKE is a `check` leg in `consumers.yml`,** built the same way the other three are:
`wordmarktools` checked out, `wordmake/shared` pointed at the commit under test, token
lint, `npm ci`, `vite build`. In wordmarktools the `shared` under it is a submodule now,
not a symlink to one laptop's checkout, so a runner can build it at all. It is also a
consumer in `COMPONENTS.md` and the icon lint -- against its own face: it ships the
full Material Symbols file and draws `crop`, `blur_on`, `queue_play_next` and four more
the 24-name subset never held, so `WM_CONSUMER_FACES` names the woff2 it actually loads
and the lint holds it to that.

---

## 2026-09-21 — the system page draws from the full icon face

**The page about the marks was drawing marks the subset does not hold.** `fit_width`,
`format_line_spacing` and `line_weight` came out as the letters F, L and M in the
"Value in the handle" panel: the ligature never forms and the letters that spell it stay.
`lint-icons.py` had not looked at `docs/`, and the apps never use those names, so nothing
red. The system page now self-hosts the complete variable face
(`docs/fonts/MaterialSymbolsOutlined-full.woff2`, 3.98MB, 4,284 ligatures, Google's own
woff2) beside the synced 24-ligature subset the apps keep, and the lint holds
`docs/system/pages/` to that file. The self-contained build is unchanged.

**And the corner law's button placeholder is hatched and linked.** It was a dashed box
with no way through; it is the WIP hatch now and opens "Six ways to say press", tagged
undecided.

---

## 2026-09-20 — progressive blur is retired; one blur, with a radius

**It could not be made to work, and three attempts is enough.** A stepless progressive
blur over live DOM text is not achievable with `backdrop-filter`. Both constructions
were built and both were rejected on sight:

- **Hard-edged bands.** Every pixel sits under exactly one layer at alpha 1, so nothing
  ghosts — but the radius jumps at each boundary and the staircase is plainly visible.
- **Feathered bands.** No steps, but `backdrop-filter` at partial mask alpha composites
  the blurred copy *over the still-sharp original*. Measured: uniform mask alpha 0.5
  leaves a peak edge of **108**, against **217** unblurred and **19** fully blurred.
  Exactly half the sharp text survives, in every feather zone, and it reads as a seam
  through the type.

There is no third option in CSS. A true per-pixel variable blur — what variablur does in
Metal — needs the content rasterised to a canvas, which costs the live text that the
effect exists to preserve.

**§05 is now "The blur": one uniform `backdrop-filter` and a radius slider,** shown
against an untouched twin. Nothing is masked, so there is no partial alpha to ghost and
no second radius to step to. Measured across the panel, the biggest row-to-row change in
local sharpness is 0.002 at 12px and 0.001 at 30px — flat, which is the whole point.

The twin is not decoration. A uniform blur has no sharp region of its own, so a lone
panel at any useful radius is illegible end to end and reads as a broken figure rather
than as an effect; the pair gives the eye its reference back without reintroducing a
stack. For the same reason the default radius is **3px**, not the 12 it shipped at for
an hour: this chapter's own prose says type stops being legible around 4px, and at 12
the panel was a formless grey field you could not tell was text. At 3 it is plainly the
same lines as the panel beside it. The slider tops out at 24 rather than 48 because the
useful range is the first few pixels and the rest all looks identical.

`blurLayers()` and `ProgressiveBlur` are deprecated rather than deleted, so the finding
stays beside the code. No call site in this package used them; `SpecimenNav` uses
`scrim()` and `UiKitBoard` uses `maskRamp()`, and a fade has never had any of these
problems.

**It also closes [NEXT.md](NEXT.md) D.** The mask was never the thing that was broken.
`corner-shape: superellipse(1.2)`, applied page-wide, drops the mask on any layer whose
HOST carries a non-round corner shape — only the host, which is why resetting the layers
changed nothing and why the computed styles gave nothing away. Found by lifting the
panel up its ancestor chain until masking started working. The claim that `mask-image`
does not bound a `backdrop-filter` was wrong and is corrected wherever it was made.

## 2026-09-20 — the icon face is a subset, and a lint knows what it holds

**`icon.css` said the full 3.9MB face shipped so a subset could never drift. The file
was a 16KB subset of 24 ligatures.** Found by the "Button designs" session reading a
screenshot closely: a name outside the subset does not print as words, the ligature
never forms and the browser draws the component glyphs the font happens to hold, so
`undo` was two strokes and `arrow_outward` a circle, and both passed as icons. The
comment now says what ships and what the failure looks like. The guard is
`scripts/lint-icons.py`: it reads the GSUB and fails any name in the code the face
cannot draw — the package's names in `lint.yml`, every consumer's in `consumers.yml`.
Its first run caught the JSDoc example on `Icon.tsx` (`reset_settings`, not in the
face). WORDMAKE uses seven names outside the subset and is unaffected only because it
loads the full face from Google itself; the day it joins CI it either grows the subset
or loses the link.

---

## 2026-09-20 — the house button splits a word

**A flex box makes a bare text run an item.** `.wm-btn` was inline-flex with a 6px gap so
a mark could sit beside its word; Kernpare writes its labels `<u>D</u>elete Pairs` for
the access keys, and the gap fell between the D and the rest. The first fix wrapped the
labels on the Kernpare side, which Mark called duct tape, correctly: the button was
asking every host to know a flex-box rule. So the gap is gone from the box and lives on
the mark instead -- a margin on `.wm-icon` or anything flagged `data-mark`, on the side
that faces the label. Text sits flush however it is marked up; a mark keeps its space.
Kernpare's wrapping is reverted (wordmarktools `46afddd` → back).

---

## 2026-09-20 — the blur bands stop relying on a mask

**`blurLayers()` was building a uniform smear.** Measured down the system page's blur
panel, sharpness was flat at 0.1 from the first line to the last, against 8.7–16.8 with
the layer stack removed. Not a tuning problem and not a small one: there was no
progression at any radius, and at 4px every line was equally destroyed.

Every version of the function had each layer fill the element and cut it back to a band
with `mask-image`, which is how the technique is published everywhere. In the assembled
system page that mask does not constrain the filter: one layer masked to the top 25%
blurs the *whole* panel, and each further layer compounds, one measured 1.8, three 0.2,
six 0.1. `mask-image`, `-webkit-mask-image`, the `mask` shorthand, `mask-mode: alpha` and
`will-change: mask` all render identically.

**How far that generalises is not established, and this entry should not be read as
saying it does.** The same markup in a standalone page masks correctly, which rules out a
syntax error and points at the compositing path — but the trigger was never isolated, the
layers' computed styles are identical in both documents but for width, and the whole
finding rests on one page in one browser. What is solid is the measurement and the
remedy. Reducing it to a minimal repro is [NEXT.md](NEXT.md) D, and until that exists the
general rule is not this package's to state.

**So the bands are geometry.** Each layer states its own `inset` and blurs its own rows,
which holds in every document tested. `BlurLayer` loses `maskImage`/`WebkitMaskImage` and
gains `inset`; `.wm-blur-layer` loses `inset: 0`, which would otherwise hand every band
the whole element and restore the bug in silence.

**What it cost:** the feather. A band edge is a step in radius now, not a fade, so the
seam is hidden by making the step small rather than by blending it. The default moves
6 → 8.

A first pass put it at 16, on the strength of a 1:1 screenshot of a 994×88 strip in
which 12 appeared to show horizontal strips and 16 did not. Rendered headed at 2×, the
condition most readers are actually in, 8 and 16 and 32 are hard to tell apart and 8
arguably reads best — so 16 was nearly tripling the backdrop rasterisations for a
difference visible only in the harness that chose it.

What the count actually buys is fidelity to the easing, not smoothness. Each band takes
the radius at its FAR edge, so a coarse stack is systematically blurrier than the curve
it samples and a fine one tracks it more closely while sampling it into more steps.
That is a real trade and a much weaker reason than the one first written here. Each band
is a separate backdrop rasterisation, so this is still the first number to lower under a
scrolling list — there is just less to lower now.

The two unit tests that read mask stops were asserting the right properties through the
wrong surface. Tiling is an identity now rather than a coverage integral — band *i*'s far
edge **is** band *i+1*'s near edge, asserted exactly, which is why `inset` states both
edges instead of a height. Added one that the layers carry no mask at all, because a mask
coming back would come back silently.

## 2026-09-20 — the ramps demos move

**The section shipped inert.** Six chapters of baked CSS that state a default and cannot
be pushed off it: a reader who wants to know what four stops looks like, or where a blur
stops being legible, had to take the page's word. Five native ranges now — `stops` on the
scrim pair, `radius` / `layers` / `hold` on the blur stacks, dither strength on the banded
pair — driving the engine inlined into the page.

**No framework for it.** `src/gradient.ts` is 3.5KB and has no dependencies, which is the
whole reason it can be inlined; `dist/dial.js` already ships one React and a second bundle
here would ship another for the sake of a slider. `js=9.0KB` for the section, against 0.
The page stays correct with JS off — every demo is baked at its default and the controls
only re-emit.

Wired by class and `data-` attribute, never by id: `build.py` rebinds
`document.querySelector` to the section root but leaves `getElementById` alone, and renames
ids on the way in. Checked after Ramps moved inside Color (#28) — the root is `#s-color`
now and all five still drive.

**And the copy left the generator.** The `COPY` object sat at the top of
`build-ramps.mjs`, so a writing pass and the machinery were one edit surface and two people
could not work at once. The 36 strings are `docs/system/pages/ramps.copy.js` now, an
exported function taking the measured values so the live figures still interpolate and
still cannot be retyped. The generator holds no prose at all.

## 2026-09-19 — process (NEXT.md F) · v0.1.0

**A PR that changes what ships carries a CHANGELOG entry, or it is red.** `lint.yml`
`changelog`, on `pull_request`: `src/`, `index.ts` or `dist/` changed without this file
changing fails. Docs and tests are exempt — this is a log of decisions.

**`test:render:update` refuses outside CI.** The baselines are linux's; a Mac that re-cut
them would make the next CI run red on every row. `WM_FORCE_BASELINES=1` for the day the
runner is wrong, and the commit says so.

**Tags.** `v0.1.0` is the contract as it stands: the props in `AxisSliderProps`, the
tokens in HOST-CONTRACT.md, `wmDial.mount / get / set / update / destroy / mountTheme`,
`.wm-btn` and `.wm-select`. A change to any of those bumps the minor and gets a tag; the
policy is in README §5. `package.json` says 0.1.0 to match.

---

## 2026-09-19 — into more hands (NEXT.md E)

**Kernpare is held to the system.** The linter could not read it: one `index.html`, its
CSS in two `<style>` blocks, and a linter that walked `.css` files. It reads style blocks
out of an `.html` root now, line numbers intact, and a region can be fenced
`token-lint: off -- reason` … `token-lint: on` for a design that is deliberately its own
— the kern-group analysis UI is Severance on purpose and stays so. Everything outside the
fences was fifty-four literals off the scales; they are steps and roles now. A `kernpare`
leg in `consumers.yml` runs the lint on every push.

**The system page is the README.** The Pages site opened with a poster and six galleries
and said nothing about what the package promises or what a host owes it; the README said
all of that and was rendered only by GitHub. `build.py` renders it as section 01 with a
converter the size of the README's own markdown, and a README edit rebuilds the page.

**Windows renders.** A `windows` job, Chromium on `windows-latest`, the render suite
against its own baselines under `tests/__screenshots__/win32/`. A report, like the linux
rendering step; the first run cut the baselines.

**WORDMAKE was closer than the docs said, and further.** EVAL had it as "no submodule, no
import". It imports six sheets and five components — through a symlink to the laptop's
checkout, and two of the components (`StopSlider`, `StyleScopeDropdown`) exist only on
the `flattersatz-headless` branch. So "StopSlider never had a file" (yesterday's entry)
was true of main and not of the repo. NEXT.md E has the three steps.

---

## 2026-09-19 — the open decisions, closed (NEXT.md D)

**Typing commits on Enter or blur, in every field.** The dial had moved there on the 17th;
the triplet still committed per keystroke, so typing `24` on a min-8 band became 8, then
84, with the neighbours carried along on each step. One rule now, GESTURES §0 *Typing*.
G45 and its test changed to match.

**The dial's type size was never inherited — its box was.** The text is 12px in every
host and always was. What the parity report read as 16px was the label *container*,
which set no size or leading of its own, so a row was 18px in the two React hosts and
18.8px in opsz-proofer's 12px/1.4 panel. `.slider-label` sets both now, and the type
tokens carry fallbacks (`0.75rem`, `1.4`, `0.5625rem` for the tag) so a host that never
loads `type.css` gets the same box. Five allowlist lines existed for this.

**The parity gate had been crashing since it was written.** `__dirname` in an ES module;
rendering is continue-on-error, so the crash read as a report with nothing in it. Two
runs on main went by like that. `import.meta.url` now, and the run after this one is the
first the gate has actually judged.

**Three render baselines outlived the thing they pictured.** Kernpare's `.ui-seg` (the pill
it retired for the house button), its `theme-words` (it took the marks look), and
opsz-proofer's two rows (the `input[type="text"]` scoping). All from the 17th; all
reported, none blocking, none read. Re-cut from CI, and the Kernpare test now pictures
the house button.

**Mouse drag-from-anywhere is native, and proven.** The native range jumps on press and
keeps dragging from there. G18 says so and a test holds it; the promise is per pointer.

**`--dial-track-h` is the host's.** 24px default, 14 floor, DIAL §7. ReCal's 14 is not
drift.

**`Collapse` was shipping all along.** Nothing imports it by name except `Fitting`, which
wraps its two H&J sections in it — so the census read "unshipped". GESTURES §11 now has
its rows. `StopSlider` was a name in four documents and no file.

**ReCal's measure is in body ems now.** `.para-doc` sets the `p` style's size, so `34em`
is thirty-four of them rather than of the page's 16px. (ReCal, not here.)

## 2026-09-19 — the system page gets section 06

**Ramps sits beside Colour rather than inside it.** 05 has a stated premise — every colour
literal in the three style bases, 692 of them, audited — and a curve is not a literal.
Appending to it would break the one thing that section promises, so 06 is its own, and
"Who uses what" moves to 07. Numbering is positional in `SECTIONS`, so the rail renumbered
itself and the chapter ids came off the page's own headings.

**It is generated.** `scripts/build-ramps.mjs` imports a live compile of `src/gradient.ts`
and writes the page from it: every gradient is a string the engine emitted, and the
residual table, the blur radii in the chapter heading and the channel-plot endpoints are
all read off the package. The engine's output changed three times on the day the section
was written; a page with those figures typed into it would have been wrong within the hour
and looked authoritative the whole time.

**No JavaScript.** `css=6.2KB html=31.7KB js=0.0KB`. A scrim, a blend and a channel ramp
are declarations, and the blur stack is twelve divs with inline styles, so the assembled
page pays nothing at runtime. The dither tile is read out of `src/gradient.css` so the page
shows the noise that actually ships.

**Two things the build taught, both the same lesson.** The assembled page is LIGHT by
default and a scoped `body{color}` travels with its section: every heading and table value
that inherited `#e8e8e8` went white-on-white while the explicitly-greyed prose survived.
Ink is the host's now; this page states a colour only where it also states the ground. And
the banding demo first spanned **2 levels instead of 18**, because an alpha ramp only has
the range its backdrop gives it — it was measuring the page, not the quantisation.

**`.wm-dither` has to sit after whatever quantises, not under it.** Inside the masked
element the noise modulated the ink before the mask touched it: 19 terraces either way,
126px widest in both. On the wrapper it lands on the composited result and the widest run
collapses to 10px. That generalises past this page.

**`ramps.copy.md` is the writing handoff.** All 31 strings are hoisted into one `COPY`
object with no prose left in the template, so a writing pass edits an object and never
markup. The brief carries the measured figures with a "state nothing that is not on this
list" rule, because several plausible claims about this material are false and the page
exists partly to correct one of them.

`docs/index.html` is NOT in this commit: it inlines `src/`, and that tree currently carries
an unrelated in-flight edit to `AxisSlider.css`. Rebuild with
`python3 docs/system/build.py --linked` once it is clean.

---
## 2026-09-19 — the linter learns what a token IS

**A token can be declared, spelled right, read with a fallback, and still be wrong.**
`--dial-thumb` is the dial thumb's SIZE — `width: var(--dial-thumb, 14px)` — and a host
that reads the name as a colour and sets `#e8e8e8` makes that declaration invalid at
computed-value time. The thumb collapses; because a range input maps a click through its
thumb geometry, EVERY SLIDER IN THE APP then snaps to its minimum on click. No error, no
warning, and the symptom nowhere near the cause. It cost most of an afternoon, chasing a
control that would not drag, before the cause turned out to be one line in the host.

Same failure family as color.css's: a custom property that does not resolve is not a value
you watch go missing, it is a declaration the engine drops.

**Types are inferred, not hand-declared.** A list of expected types is one more thing to
drift out of date. Every read already says what a token is twice — by the property it sits
in (`width:` wants a length) and by its own fallback (`var(--x, 14px)`) — so the type is
read off this package's own usage. Which gives the rule teeth here first: two files that
disagree about what a token is are a problem before any consumer is involved.

**THE PROPERTY ONLY SPEAKS FOR A TOP-LEVEL `var()`.** The first draft read the outer
property whatever the nesting and reported five false positives in this package alone:
`color: rgba(var(--text-rgb), var(--ink-quiet, .62))` is a colour built from a component
list and an alpha, and neither is a colour. Depth is tracked now. `stroke-width` is off the
length list for the same kind of reason — SVG takes it unitless, so `--chevron-stroke: 1.15`
is correct.

**It runs against a consumer too.** Paths on argv are linted alongside `roots`, so
`node scripts/lint-tokens.mjs ../font-proofer/src/app.css` checks that app's declarations
against the contract this package's usage implies — which is where the bug actually was.

---
## 2026-09-19 — a curve per channel

**`blend()` could never have reproduced Mass Driver's tool, and the barrel said it could.**
One ease on the interpolation parameter remaps R, G and B together: it re-spaces the stops
along a path and cannot bend the path. Their resampler gives each channel its own curve.
Stated as a test now — one curve on all three channels lands the midpoint *exactly* on the
straight line between the endpoints; steering G alone puts it 20 levels off it.

**`channelBlend()` reproduces their published output byte for byte.**
`#F65030 → #3050F6`, five samples, no control points →
`linear-gradient(90deg, #f65030, #c45061, #935093, #6150c4, #3050f6)`. Ties round DOWN to
get there: a linear R from 246 to 48 passes through exactly 196.5 and 97.5, and their stops
are 196 and 97. Stops sit at even positions, unlike `rampStops()` — their curves are value
against *position*, so sampling by curve parameter would be reading their graphs wrong.

**It is the one function here that resolves a colour**, and the exception is the point:
steering a channel means knowing what the channel is, and `color-mix()` exists precisely so
this package never has to look. It resolves the way the house rule requires — through the
engine, never a regex. Two hops, because a canvas `fillStyle` cannot expand `var(--accent)`:
computed style first, 1×1 canvas second.

**Their demo pair hides the feature.** G is 80 at both ends of `#F65030 → #3050F6`, so every
curve on it is a no-op — which is why the first render of this looked broken and why the
control now labels that channel `flat` and dashes its curve.

**Two CSS bugs found by rendering it rather than by reading it.** The three editors kept
their `grid-template-columns: repeat(3, 1fr)` inside a 300px rail, at 96px each, because the
stacking rule was a *viewport* media query and the viewport was 1000px wide. Replaced with a
container query — and then the first version of that never fired either, since a container
query styles a container's DESCENDANTS and cannot style the container it queries. The
containment sits on `.grad-controls` and the query names it.

New: `channelBlend`, `resolveRGB`, `rgbToHsl`, `CHANNEL_NAMES`, `ChannelCurves`, a
`'channels'` kind on `GradientSpec`. 29 assertions.

---

## 2026-09-18 — gradients get an engine

**One fade, two spellings, one of them the bug the other one documents.**
`Specimen.css` carries six hand-picked stops and a paragraph explaining that a straight
two-stop ramp "puts a visible edge where the fade starts and then crawls".
`UiKitBoard.jsx` builds its top mask inline as exactly that two-stop ramp. Same shape as
`--dur-fast` before `motion.css`, so it gets the same treatment: `src/gradient.ts`, with
the number in it.

**Four references turned out to be one technique.** The clothoid-gradient pens ease the
ALPHA; Mass Driver's resampler eases the COLOUR by dragging control points onto the
interpolation and sampling back to plain stops; variablur eases a BLUR RADIUS. Three
channels, one cubic Bézier — so one sampler and three emitters (`scrim`, `blend`,
`blurLayers`), not three engines.

**The clothoid IS a Bézier, measured rather than assumed.** Fitting `cubic-bezier()` to
the pen's seven hand-written stops lands on `(0.416, 0.657, 0.695, 1)` at an RMS error of
0.00065 in alpha, worst case 0.0013 — a third of one step in 8-bit. It is the default,
because `linear` is the wrong default for a fade and the default nobody passes is the one
that ships.

**Sampling is by curve parameter, not by position**, which is why the stops crowd toward
the transparent end the way the pen's own do. Sampling `y` at equal `x` draws the same
curve with the stops in the wrong places: smooth where nothing happens, faceted where
everything does.

**Progressive blur composes by quadrature, and that is the whole difference.** Each layer
blurs what the layers under it already blurred, so σ² = σ₁² + σ₂²: a band that should read
at 12px on top of 9px gets sqrt(12² − 9²) = 7.9, not 3. The common version of this trick
hands each layer the curve's value and goes to mush a third of the way in. Tested at 2, 4,
6 and 10 layers — the radii compose back to the radius that was asked for.

**Nothing parses a colour.** Every emitter mixes through `color-mix()`, so a ramp can be
built out of `var(--bg)` without this package learning what `--bg` resolves to — the
colophon-wordmark rule from `color.css`, applied before it could be broken again.

**Named `GradientControls.tsx`, not `Gradient.tsx`.** On a case-insensitive filesystem
`./src/Gradient` and `./src/gradient` are one module: the barrel resolves both imports to
the engine and fails at build with a missing export naming the component. `tsc` caught it;
`SpecimenNav` and `letterbox.js` are already named around the same trap.

**Both call sites took it, and no baseline moved.** `Specimen.css`'s six stops are gone;
`SpecimenNav` sets `scrim('var(--bg)', { dir: 'to top' })` instead. `UiKitBoard`'s inline
two-stop mask is `maskRamp({ from: .55, to: 1, span })`. The claim that these sat under
render baselines was wrong — every committed screenshot is a dial row or `kernpare-ui-seg`,
and nothing shoots either fade — so they were checked by rendering both ramps against their
old strings on identical content.

The tail is visually unchanged, which is the expected result: the clothoid tracks the
hand-fitted t² curve within a few points across the whole ramp, because the hand curve was
aiming at the same thing. The board mask improved at the join — its alpha now decelerates
into full reveal (`.55 → .667 → … → .992 → 1`) where the two-stop version arrived linearly,
and that arrival was the visible edge `Specimen.css` spent a paragraph warning about, in
the one file that was building it.

**`span` earned its way into `RampOptions`** doing it. The board's mask must end EXACTLY at
the chrome's inset, so positions are emitted as a fraction of a length —
`calc(0.1704 * 48px)` — rather than as percentages of a strip that resizes.

New: `src/gradient.ts`, `src/GradientControls.tsx`, `src/gradient.css`,
`tests/unit/gradient.spec.ts` (44 assertions, no browser and no host — the engine is
numbers), [GRADIENTS.md](GRADIENTS.md).
Converted: `src/Specimen.css`, `src/SpecimenNav.tsx`, `src/UiKitBoard.jsx`.

---

## 2026-09-17 — the dial for pages without React

**`dist/dial.js`: one source, a second output.** `a0e1645`
Kernpare and opsz-proofer are not React apps, and the census records what happened when
one of them hand-wrote the dial's markup: the class names with none of the behaviour,
free to drift the first time `AxisSlider.tsx` changed shape. A plain-JS port would be
the same drift with more code. So `AxisSlider.tsx` itself, React inside, is bundled by
esbuild into a script tag (`wmDial.mount(el, props)` → `get / set / update / destroy`),
~70 KB gzipped. The bundle is committed because those pages run no npm; a `dial` job
fails the push that changes the source without rebuilding it, and dispatch waits on it.

**And the two pages took it.** wordmarktools `5f4c808`
opsz-proofer's three hand-emitted rows — the census's 57–59 — are `wmDial.mount` now;
`build.py` inlines the bundle's CSS in place of `AxisSlider.css` and ships `dial.js`
beside the page. Scroll-to-adjust went with the markup: the dial refuses a vertical
wheel on purpose. Kernpare's *Italic angle* and *Glyph size* are dials where two number
inputs were. Fifty-nine sliders in the census; none is a copy any more.

**This log was silent for a night, and that was a bug.** Five entries were inserted by
anchoring each on the heading of the one before, and the first anchor only ever existed
on a side branch. Every insert was a no-op that raised nothing. They are all below now,
under an assertion.

---

## 2026-09-17 — the other controls get their rows

**GESTURES §9 (the triplet) and §10 (the mark), with tests.** PR #17
Thirteen promises: the triplet's stepper, arrows, typing, the carry rule (an edit that
would cross a neighbour moves the neighbour, never clamps the edit), `offset`,
`disabled`; the mark's ladder on both grounds, hover never landing on an active mark,
the swatch only in the dark, `opsz` clamped to the axis, `label` → `aria`.

**A held stepper on the triplet moved one step and stood still.** PR #17
The repeat timer fired on schedule and committed from the band captured at press time
— base+step, base+step, base+step. `AxisSlider` had guarded its own stepper against
exactly this with a ref; the triplet had not. Found by G43 on its first run.

**Open, written down rather than decided:** the triplet still commits a parseable
number on every keystroke (G45); the dial stopped doing that today (G19). Two fields,
one keystroke, two behaviours.

---

## 2026-09-17 — the theme switch is one control

**`ThemeSwitch`, both looks, one engine.** `b5ae658`
Auto / Light / Dark existed twice and was missing once: font-proofer drew three Material
marks, Kernpare three words in a pill, ReCal none (light-only tokens, by decision). Each
had its own storage key and its own idea of what `auto` stamps on `<html>`. `theme.js`
is the engine, plain JS so a page without React drives the same buttons with
`mountThemeSwitch()`; the React form has both looks. One key, `wm-theme`; the attribute
always present; a `wm-theme` event on `<html>` so a canvas painted with token colours
can repaint. Placement stays in the app.

**Chevrons: never a text glyph.** `6dbcb99`, ReCal `6b5f5df`, Kernpare `cb49925`
ReCal's style menus carried `▾` set in Cal Sans — a 9px triangle matching nothing.
Kernpare's preset select wore Chrome's arrow. Both are the house chevron now.

**The parity report earned its keep on day one.** The `track` variant agrees on every
number in every host; the `default` variant is two controls (ReCal 14px rail via the
offered `--dial-track-h`, font-proofer 24px + `padding: 0 16px` unlayered); ReCal's rows
show `cursor: pointer` where the primitive says `ew-resize`. Written down, not changed.

---

## 2026-09-17 — the battery, and the first bug it found

**EVAL.md, GESTURES.md, tests/.** `67aee88` `7da3285` `da86e1a`
A methodology (five audiences, eight decisions), a behaviour spec (36 promises, each
traced to the commit where the opposite was a bug), and the suites: every consumer built
against the commit before any is told to deploy; every dial row in every host held to a
linux baseline with cross-host parity as numbers; the gesture promises run as Playwright
in a real Chromium touch and a synthesised WebKit one; the deploys wait until the site
serves what they built; a docs-only run across three models that put eight missing
sentences into the docs.

**A touch keeps its own capture.** `6325c50`
Found by the behaviour suite on its second run, under a *real* touch — the synthesised
one had passed. Asking `setPointerCapture` for a touch pointer, which the browser has
already captured, made Chromium fire `lostpointercapture` for the hand-over, and
`onLostPointerCapture` is `onTouchUp`. The drag ended on its first live frame,
`data-scrubbing` came off, and the native range carried the rest as ~28 uncoalesced
`input` events. Every promise of the mobile pass held for exactly one frame.

**The field composes; Enter or blur commits.** `7970694`
From the phone: typing toward 1660 had the proof jump to 16, then 166, and a host that
clamps wrote its answer back into the field mid-word. Draft only now; a tap selects the
digits; only an arrow abandons the draft.

---

## 2026-09-13 — flattersatz without a document

**An injected measurer.** `measurerFrom(spec)`, and `layoutParagraph` now takes either a
DOM element or `{ width, measure(text, type) }` where the element used to go.

The probe was the only thing in the file that needed a document, and it is still the right
way to measure text the browser is going to draw — it inherits the axes, the features and
the optical size, and a canvas 2d context silently ignores `font-variation-settings` in
Chrome, so there is no shortcut. But everything downstream of it — the greedy walk, the
Knuth-Plass composer, hyphenation by rule, protrusion, the widow killer — only ever asked
the measurer for `measure`, `space` and `em`. None of it ever touched the DOM.

So a caller that already shapes its own text can hand that in. WORDMAKE is the one that
asked: its preview, its node export and its seven render workers all break the same copy,
and two of those three have no document — but all three can pass `advance(coord, text,
size)` from the shaper they already agree on. Same breaker, same rag, in a browser and in
a worker.

`measureAt` stays optional. Without it `widthAxis()` measures no axis and the expansion
stage leaves the type alone, which is the honest answer for a measurer that cannot move
one — and not a silent scaleX.

The DOM path is byte-for-byte unchanged: `measurerFrom` returns null for anything that is
not a spec, which is how `layoutParagraph` tells an element from one.

---

## 2026-09-13 — the dial answers a finger

The mobile pass. Every item here was reported from a phone, and several of the fixes
replaced an earlier fix of mine that had made things worse.

**Drag from anywhere on the rail.** `d14ae6a`
The direction of a gesture was decided on the *first* move sample past 3px, and a sample
that looked vertical killed the gesture outright with no way back. A finger rolling
slightly on the way down — which is most of them, on a 32px bar — lost the drag before it
began, leaving only what the native input does: jump on tap, drag from the thumb. Now it
waits for 6px of real movement and concedes only when the gesture is *clearly* vertical
(1.5×); anything ambiguous stays a drag.

**touch-action: the two wrong answers before the right one.** `ffa2e95` after `ab84960`
`pan-y` left a horizontal drag to be won or lost against the scroller, and the scroller
won nearly every time — the rails read as dead. `none` won the drag by taking the page's
vertical scroll away from every row, so a phone got *neither* gesture. Neither can be
right, because `touch-action` states one answer before anyone has moved a finger. The
direction is judged per gesture in JS instead, with `pan-y` held so the browser can always
scroll.

**A resting shelf.** `0a0429c`
Every track row was 48px of live target sitting 6px from the next: nowhere on the rail to
put a thumb that was not a control. Big rows, unusable for exactly that reason — so the
fix was subtraction. The row stays 48px always and only the *bar* inside it changes, so
nothing reflows. At rest the bar is 32px, leaving ~8–11px of inert band (shelf plus seam)
between bars. Touching one fills the row for three seconds.

The input is inset *less* than the bar and asymmetrically — 3px above, 5px below. A finger
hides what it is over, so people aim with its visible top edge and miss high.

**The stepper was what blocked the shelf.** `0a0429c`
A bar cannot be shorter than its tallest content, and the stepper pair stood 46px, propping
every bar open to the full row. It also threw the two marks to the row's extremes, which is
why they read as too high and too low. 16px boxes let the bar rest at 32 and bring the marks
within 6px; the touch area returns as padding and leaves layout via an equal negative
margin, capped at 3px because stacked buttons any larger would overlap and make up-vs-down
ambiguous at the seam.

**The value field and the arrows stopped eating drags.** `0a0429c`, `d14ae6a`
Both sit over the rail's right end, so between them most of that side was undraggable —
exactly where a high value parks its own thumb. Each now takes a tap and passes a drag: the
field focuses for typing on a tap and drives the value on a horizontal drag; the stepper
fires its step immediately on press (hold-to-repeat needs that) and cancels the repeat if
the press becomes a drag.

**The lag was never easing.** `d14ae6a`
Type appeared to ease behind the finger. There was no transition on the preview anywhere.
It was *frequency*: `pointermove` fires ~120Hz and each event was a setState, a re-render
and a re-raster of a 400px variable word, so the work queued and caught up after the
gesture stopped. Drag updates are coalesced to one per frame, always the latest — positions
the eye never saw are dropped rather than rendered late.

Coalescing needs a **synchronous flush on release**, because rAF is not guaranteed to run:
a hidden tab or a backgrounded phone starves it, and the last value of a drag would sit in
the queue forever. The frames in between are an optimisation; the value you let go on is
not.

**`data-scrubbing` on the root.** `d14ae6a`
Set for exactly the duration of a live drag, so a host can ease a *committed* value and
refuse to ease a *dragged* one. An attribute rather than a prop: otherwise every consumer
threads the same flag through every slider, and the fact is global anyway — either the user
is dragging a control or they are not. Ignoring it costs nothing.

**Typing could not clear the field.** `ffa2e95`
The field is controlled and clamped on every keystroke, so clearing it parsed as NaN, the
handler returned without propagating, and React rendered the old value straight back.
Worse, selecting 88 on a min-8 dial and typing "2" committed 8 that instant, then "4" made
84 — the small number you were reaching for was unreachable. The field now keeps a draft
while focused and the clamp moves to blur. Nothing out of range ever reaches `onChange`;
the intermediate states of typing are simply allowed to exist.

**Stock is a mark on the bar's foot.** `4cf89bf`
The reference marker was a 28px rhombus at 45°, written to *mirror* the diamond thumb. With
the thumb gone from the track variant it was mirroring nothing and lay across the row at an
angle. Its position is clamped, because at stock = axis floor it hung off the bar's rounded
corner, where any shape reads as damage — as a triangle it read as a speech-bubble tail.

---

## 2026-09-09 — light, and what carries it

**The ink ladder ends where each ground needs it.** `5a7f38e`
Active's GRAD was read off the axis rather than off the ladder: −50 is the floor of the
shipped `fvar`, so the mark went visibly thin the moment the pointer left. Each theme now
states its own end value, one rung below its own hover — dark `50 · 100 · 75`, light
`100 · 150 · 100`.

**Light takes no HDR at all, and that is physics.** `5a7f38e`
The boost exists only for pixels brighter than SDR white; a mark on a light ground has to go
*darker* to read as chosen. Ungated, the swatch painted the chosen mark white on a light
page — the faintest thing in the row rather than the fullest.

**Hover stopped landing on active marks.** `5a7f38e`
The guard covered the `--active` modifier but not a mark made active by a host ancestor
carrying `.active`. Since `background-clip: text` only reveals the image where the text is
transparent, repainting at ink-quiet covered the swatch entirely: the HDR did not dim under
the pointer, it was *replaced*.

**A press is light on the chevron, not a disc behind it.** `bf491f7`
Both steppers acknowledged a press with a shape, putting a second object in a 9px box that
already held a chevron. The mark answers instead. Momentary is two durations rather than an
animation: opacity snaps on at `:active` and eases back out on release, so the flash cannot
lag the press or be re-triggered mid-decay by the hold-repeat timer.

**Material Symbols, subset to the 24 marks we draw.** `e3b6676`
3.79 MB → 15.6 KB; the shipped face carried 6,607 glyphs to draw 24. **The trap:**
subsetting with `--text` of the letters saves 5.8%, because every icon name is spelled in
`[a-z0-9_]` and keeping those letters makes every ligature *reachable*, so layout closure
retains all 6,583. `--no-layout-closure` is what makes it 53 glyphs. Also: `pyftsubset`
drops glyph names to `post` format 3, so verifying by glyph name reports a false failure —
verify by rendering.

**The swatch baker learned colour, gamut and a falloff.** `15ed551`
A white swatch masked onto a coloured control flattens it to white, so each hue needs its
own bake. **The gamut error worth remembering:** the container is BT.2020 (`nclx 9`), so
linear sRGB components handed to it are reinterpreted as BT.2020 coordinates and every
channel that is not the peak lands too low. Measured on the zone green: written
`[0.203, 1, 0.333]` where the true value is `[0.502, 1, 0.415]`. It looked vivid, which is
why it passed the eye — but the HDR swatch was a *different colour* from the flat fallback
beneath it, so a control shifted hue as the boost engaged.

**The hero's gloss: one mask, one map, one origin.** `b380a35`, `2931c60`, `c334fbe`
Four separate defects at one join. The mask was 1px, because a `<use>` does not inherit the
CSS that styles its referent. The pattern was sized off the SVG's own viewBox, so the bend
sampled the field ~3× zoomed against the bar. The conversion had to come from
`getScreenCTM()`, not `boundingRect/viewBox` — that quotient is only right when box and
viewBox share an aspect ratio. And on a cold load the header measured 0 wide, so the pattern
shipped at `width="0"`: a gloss exactly zero pixels across, invisible locally because
localhost settles layout before the script runs.

`non-scaling-stroke` went with it: it is *defined* to ignore the CTM, so the SVG strokes
held 8px while the CSS bar grew with page zoom. At 100% they agreed, which is why every
screenshot looked clean.

---

## 2026-09-08 — one chevron, one stroke

**One chevron, at one angle, with a stroke that follows its size.** `42bc938`, `bbd89d2`
Round caps after flat ones were tried and rejected. `strokeFor(w)` derives weight from
width, so 12-wide gets 1.26 and 10-wide gets 1.15 — a difference, not a drift.

**Self-hosted Material Symbols, and the marks recorded on the system page.** `8b30eec`
A subsetted `icon_names` link under the *same* font-family silently wins over a fuller face
and prints ligature names as text.

**Coarse pointers: reset the transform the position change left behind.** `da26495`
`position: static` without `transform: none` left a 44px stepper pulled up 22px, overhanging
its neighbours and swallowing the touches meant for the track. A position change without the
matching transform reset is the trap.

---

## Rules this log keeps re-proving

- **A measurement beats a reading.** Half the entries above are a fix for a fix, and the
  wrong one always looked right in the environment it was written in.
- **localhost hides cold-load bugs.** Layout settles before the script runs, so anything
  derived from a measured box needs a guard *and* something watching for the real value.
- **Specificity fights come in threes.** `AxisSlider.css`'s header documents two; the value
  field's touch target made three. At equal specificity, source order decides.
- **An effect that is invisible in a screenshot can only be judged on the device.** HDR is
  the sharpest case; touch is the next.
- **A synthesised event tests the component; only a real one tests the browser.** The
  capture bug passed every synthetic run and failed the first real touch.
