# TIMELINE.md — the time-series chart proposal, and what is left to decide

**Status: one chart drawn, seven open questions as live toggles. Nothing chosen, nothing shipped.**
The page is [`docs/system/pages/timeline.html`](docs/system/pages/timeline.html). It is linked from
*WIP primitives · pages to decide from* and deliberately **not** registered in `build.py`'s
`SECTIONS`, for the reason [TRANSPORT.md](TRANSPORT.md) gives: Pages serves it in place, and a page
whose purpose is to be argued with must not need a rebuild to be seen.

"Timeline" here means an **interactive time-series line chart**: several series traced through
dated snapshots, read by pointer, touch, or keys, and pinned to compare. It is not the transport
(TRANSPORT.md) and not a chronology of events. The model is Mark's private "Google Fonts
popularity, 2020–2026" chart (100 families, 13 snapshots, eight hues, system-ui). The job is to make
that a wm-primitives citizen, and it is meant to be the system's **first public-facing
deployment**, so it is held to that bar.

---

## 0 · What was decided before the drawing (2026-12-06)

- **Style it on simple data first.** Six families only: Google Sans, Noto Sans JP, Inter,
  Montserrat, Poppins, and Lato, real rank and yearly views from the same 13 snapshots. No grey
  background lines and no "all 100" switch.
- **What that data makes hard is the brief.** Inter enters at #974 while the rest sit at 3–12;
  Noto Sans JP starts at #30; Google Sans exists only in the last two snapshots; at the right edge
  six labels want ranks 3 to 8, about 50px of height. Two holes in the record (Mar 2020 → Jul 2022,
  Apr 2023 → Jul 2025) are each two years long.
- **A primitive candidate, not a one-off.** Everything on the page is one draw function over
  `{ dates, series: [{ name, values }] }` and the option set; nothing reads Google Fonts.

## 1 · What every option obeys

| | |
|---|---|
| tokens | Ground, ink, hairline, and the three inks from `color.css`. No color is written except the **proposed** `--series-*` set, drawn only when Series = Hues. |
| type | The seven roles of `type.css`: axis ticks are micro, labels and readings ui, the readout's name body, the chart title lede. Every figure is tabular. No tracking but `t-label`'s. |
| one reading | One point is current at a time. Its reading has one home (the slot, or the floating tip). The URL hash carries the current point (`at=Inter@2025-07-01`), the pins, and every option that is off its default. |
| keys | The chart is **one Tab stop** (`role="group"`, `aria-roledescription="chart"`, described by the readout). ←/→ move between snapshots, ↑/↓ between the series present at that snapshot in screen order, Home/End jump to the ends, Enter or Space pins, Escape lets go. The ring (`--signal-ink`, 2px) is never removed. |
| touch | Nothing depends on hover. A tap reads the nearest point (36px reach, 24px for a mouse) and pins its series; the table's buttons pin too. The plot is `touch-action: pan-y`, so a page scroll that starts on it still scrolls. |
| pins | With nothing pinned, all six read alike. Pinning one or more sends the rest to the faint ink at 1px with no marks. Pinning all six is the same as none, and clears. |
| entry | A series' first appearance after the first snapshot is an open ring, whatever the series style, and the readout says "first listed". Before it, the readout says "not listed until …". |
| a11y | The SVG is `aria-hidden`; the readout is `aria-live="polite"`; the pin list is a `<table>` with a `<button aria-pressed>` per family; every value in the chart is also in "The data as a table" (13 snapshots × 6 families, follows the measure). |
| targets | 44px. The pin rows are 44px as padding. The house toggle-group stays its drawn size; a transparent `::before` carries the 44px hit area (see § 4, bent). |
| motion | Only `--dur-fast` / `--ease` on stroke changes; none under `prefers-reduced-motion`. |
| no acid | `--signal` is spent only by the focus ring, unless Active = Signal is chosen to be judged. |
| loading | Cal Sans from `docs/fonts`, `font-display: block`, and the label column is re-measured on `document.fonts.ready`, so nothing re-flows when the face lands. The plot's height is computed from its width, never from text. |

## 2 · The seven questions, and what each answer costs

Defaults on the page are the recommendation (**bold**).

| question | options | what each costs |
|---|---|---|
| **Series** — how six lines are told apart | Ink · **Markers** · Dashes · Hues | *Ink*: no new token; identity is carried by labels alone, and the 2025 crossings have to be followed by eye. *Markers*: a shape per series at each snapshot, the same shape in its label sample and table row; survives greyscale, print, and color blindness; six is about the limit at 7px. *Dashes*: no markers to crowd a cluster, but a two-point series (Google Sans) never shows its pattern, and it collides with Gaps = Dashed. *Hues*: clearest at a glance; adds tokens (§ 3). |
| **Labels** — six names, 50px | **Leaders** · Ranked list | *Leaders*: each name at its line's end, spread to the ui leading (15px), with a hairline elbow back to the point; honest about position, costs right margin. *Ranked list*: names set as a list in end order, value first, on the ui leading; never collides, but the tie to each line is only the mark, so with Ink it says nothing. |
| **Gaps** — two-year holes | Straight · **Dashed** · Broken | *Straight*: the original chart's choice; only the footnote admits the holes. *Dashed*: a span across a hole is dotted (`1 5`), "the change is real, the path is unknown"; free, but clashes with Series = Dashes. *Broken*: pen lifts, the holes are `--surface-hi` bands marked "no data"; the chart becomes three islands. |
| **Time** — spacing | **By date** · Even | *By date*: true distances; the dense 2022 and 2025 runs crowd (four snapshots in 4 months). *Even*: Morf's rule ("dates are labels, never distances"); readable, and it hides that two steps are two years each, so the axis draws a break there. Here when matters, so by date. |
| **Range** — the log axis | Whole · Fit · **Split** | *Whole*: #1–#1000 (1M–10T); comparable between charts, ranks 3–8 share a sliver. *Fit*: spans what the data reach; buys almost nothing here because Inter's #974 sets the floor. *Split*: two log scales on one axis, #1–#30 (≥10B for views) in the top three quarters, the rest below, a break drawn at the seam; the cluster finally gets room, and a slope crossing the seam is not comparable to one that does not. |
| **Readout** — where the reading lives | **Slot** · Floating | *Slot*: a fixed two-line home above the plot, kin to the transport's readouts; never covers a line, same for touch and keys, never shifts layout. *Floating*: beside the point, nearest the eye; covers the neighbors it is being compared with, and under a thumb. |
| **Active** — the current series | **Ink** · Signal | *Ink*: thickens to 3px in full ink with a ring on the point. *Signal*: takes `--signal-ink`; unmistakable, and the acid is then on a chart line on every page that has one. |

Ticks are 1·2·3·5 per decade, thinned to one per 18px; years sit on 1 January (on the first snapshot of the year when Even), never closer than 30px, with a short tick per snapshot.

## 3 · Hues, if they are wanted: a proposed token set

The system has one hue, and it is a signal. If a public chart needs categorical color, this is the
proposal the page draws (scoped to the page; **not** added to `color.css`):

```css
--series-l: 78%;  --series-c: .13;                 /* dark */
--series-l: 52%;  --series-c: .15;                 /* light */
--series-N: oklch(var(--series-l) var(--series-c) H);
/* H for N = 1..8: 250, 30, 165, 330, 290, 75, 200, 0 (the page draws 1–6) */
```

One lightness and chroma for all eight, per theme, so no series outranks another; hue 115 (the
acid) is left out. A key names a hue in that hue: with Series = Hues the labels take their
series' color. Not done: a color-vision-deficiency check, contrast against `--bg` for each hue
as text, an sRGB fallback pair (color.css writes every token twice; these are OKLCH only).

## 4 · Laws bent, and why

- **The toggle-group's target.** `.ui-seg` buttons draw at micro size, about 16px tall. The 44px
  target is a transparent `::before` (`inset: -14px 0`), not padding, so the house look is kept.
  Adjacent groups are spaced so the hit areas do not overlap.
- **Copied sheets.** Pages serves `docs/`, and `src/` is not under it (so `../../src/*.css`
  links, which some proposal pages carry, 404 on Pages). The page inlines `color.css`, `type.css`,
  `space.css`, `motion.css`, `grid.css`, and `toggleGroup.css`, comments stripped, unedited; the
  header names the commit. They will drift from `src/` until the primitive ships.
- **No numerals.** The options are rows, not numbered schemas, so the page has no chapter head
  and gives up no column; transport.html's micro numbers beside headings are the dropped design
  and are not copied.
- **SVG strokes** use literal widths (1, 2, 3px) and marker radii; there is no stroke token.

## 5 · What none of it has had

- [ ] **No screen-reader pass.** Roles and the live region are set; nothing has been near
      VoiceOver or NVDA. Whether a `group` with arrow keys should instead be `application`, or
      a grid of points, is undecided.
- [ ] **No coarse-pointer test on a device.** Tap-to-pin and the 36px reach were checked with
      Playwright's touchscreen at 375×700, not on a phone. A tap that means "read" also pins,
      which may be wrong for touch.
- [ ] **Narrow and short.** Checked at 375×700, 1024×800, and 1440×900, light and dark, in
      Chromium and WebKit; no horizontal page scroll. At 375 the plot is about 200px wide after
      the label column, and on a 700px-tall phone the chart starts below the fold of this page
      (the header comes first; a public page would lead with the chart).
- [ ] **No density test.** The original has 100 families; six were asked for. Ink-weight
      receding, labels, and hit-testing are written for any N, but Leaders will need a cap.
- [ ] **No real Safari.** WebKit headless renders it without console errors; desktop Safari
      has not been opened (headless WebKit misses Safari paint bugs).
- [ ] **No icons.** Nothing needs one yet. A "clear pins" or "download data" control would; the
      subset has neither `push_pin` nor `download` today (check `scripts/lint-icons.py`).

## 6 · The order the decisions have to be taken in

1. **Series** — it decides whether the system gains tokens (Hues) or not, and whether Gaps can
   use dashes.
2. **Range** — Split is a scale the system has never drawn; if it is rejected, the cluster
   problem moves to Labels.
3. **Labels, Gaps, Readout, Active** — independent of each other once 1 and 2 are taken.
4. **The primitive** — `src/timeseries.js` + `timeseries.css`, plain script like `letterbox.js`
   (no React wrapper), mounted on a container with `{ dates, series, measure }`; the page becomes
   its fixture, and the a11y pass and a behaviour spec land with it.
5. **The public page** — the full 100-family data, behind whatever density answer 4 settled.
