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

---

## Round 2: color (2026-12-06)

**Status: nine palettes drawn and measured. None chosen.** The page is
[`docs/system/pages/timeline-color.html`](docs/system/pages/timeline-color.html). Round 1's page is
frozen as it was.

Mark's verdict on round 1: a chart with no color is unusable. So markers, ink weights, and dashes
are out as the identity, and color is the decision.

### What round 2 fixes from round 1

Leaders at the right edge, dotted spans across the two holes, true dates, the split rank axis,
straight segments, the Rank / Views switch, the pin table, the keys, and the screen-reader
behavior. Their toggles are gone. The chart is the first thing on screen at 375×700: a kicker, the
title, the switch, the readout, the plot. The intro moved below the chart.

### The look, after Bklit UI

Bklit UI's line chart (MIT, github.com/bklit/bklit-ui) is the model for the motion and hover.
The page was built from Bklit's published docs and theme files. **No Bklit code is copied.**
These values and behaviors are taken from it, each named in the page:

- A vertical crosshair that snaps to snapshots, with faded ends.
- A dot on every line at the snapshot under the crosshair.
- A date pill on the time axis. Year labels near the pill hide.
- The lines not in focus dim to opacity **0.3** (hovered, or pinned).
- A left-to-right `clip-path` reveal on load: **1100ms**, `cubic-bezier(0.85, 0, 0.15, 1)`.
  No motion token is that long, so the page declares `--dur-reveal` and `--ease-reveal` locally.
- **Glow** (a toggle): a blurred copy of the stroke, at 0.7 opacity and twice the stroke width.
- **Fade ends** (a toggle): a mask at both ends of the plot.

The axis tween on Rank ↔ Views uses house motion, not Bklit's 500ms: `--dur-slow` (400ms) on
`--ease`. The ticks fade in over the same time. Reduced motion turns off all of it.

Bklit's curves are smoothed; these segments stay straight.

### How the page measures

Measurements are computed in the page for the theme on screen:

- **Contrast:** the lowest WCAG contrast of any series against the ground. The quiet ink is
  composited over the ground first.
- **Closest pair:** the smallest pairwise ΔE in OKLab (×100), under normal vision and under
  deuteranopia. The deuteranopia simulation is the Machado 2009 matrix at severity 1, in linear
  RGB. The page marks a pair under 8 as weak.

The **Vision** check runs the same matrices, plus protanopia, tritanopia, and greyscale, as an
SVG `feColorMatrix` on the chart only. `window.__palettes()` returns every candidate's colors and
measurements for both themes.

### The nine, light / dark, and what each measured

Colors are listed in final-rank order: Google Sans, Noto Sans JP, Inter, Montserrat, Poppins,
and Lato. `ink` is `--text` and `quiet` is `--text-muted`.

| palette | light | dark | lowest contrast (L / D) | closest pair, normal (L / D) | closest pair, deutan (L / D) |
|---|---|---|---|---|---|
| **Even wheel** | `oklch(.55 .14 H)`, H = 285, 70, 165, 350, 210, 25 | `oklch(.78 .13 H)`, same H | 3.9 Poppins / 9.0 Montserrat | 8.4 / 7.8, Montserrat vs. Lato | 3.9 Inter vs. Lato / 3.7 Inter vs. Montserrat |
| **House** | zone blue `oklch(.6008 .1419 259.44)`, zone terracotta `oklch(.6386 .1216 40.30)`, zone green `oklch(.669 .1495 147.36)`, ink, amber `oklch(.60 .1369 76.32)` (derived), quiet | same, amber at the house warn `oklch(.7539 .1369 76.32)` | 2.6 Inter / 4.8 Google Sans | 8.0 Noto vs. Poppins / 12.6 Noto vs. Lato | **2.6** Noto vs. Inter, both themes |
| **Okabe–Ito** | #0072B2, #D55E00, #009E73, #CC79A7, ink, #E69F00 | #56B4E9, #D55E00, #009E73, #CC79A7, #F0E442, #E69F00 | **2.0 Lato** / 5.0 Noto | 15.6 Noto vs. Lato, both themes | 7.6 Inter vs. Montserrat, both themes |
| **Bklit Primary + one** | indigo `oklch(.585 .233 277.117)`, yellow `oklch(.852 .199 91.936)`, purple `oklch(.459 .156 302.679)`, mist `oklch(.56 .021 213.5)`, ink, emerald `oklch(.696 .17 162.48)` | same, emerald `oklch(.765 .177 163.223)` | **1.4 Noto** / **2.5 Inter** | 16.7 GS vs. Inter, both themes | 15.5 / 16.2 |
| **Violet to blush** (rank order) | #29066B, #7D3AC1, #AF4BCE, #DB4CB2, #EB548C, #EA7369 | #FCEAE6, #F0A58F, #EA7369, #EB548C, #DB4CB2, #AF4BCE | 2.7 Lato / 4.3 Lato | **7.3** Montserrat vs. Poppins, both themes | **6.6** Poppins vs. Lato / Inter vs. Montserrat |
| **Blue to mint** | #142459, #176BA0, #19AADE, #1AC9E6, #1CD7D2, #1DE4BD | #C7F9EE, #6DF0D2, #1DE4BD, #1AC9E6, #19AADE, #176BA0 | **1.5 Lato** / 3.3 Lato | **5.5** Poppins vs. Lato / **5.9** Noto vs. Inter | **5.1 / 5.2** |
| **Maroon to yellow** | #820401, #C02323, #DE542C, #EF7E32, #EE9A3A, #EABD3B | #F7F4BF, #EABD3B, #EE9A3A, #EF7E32, #DE542C, #C02323 | **1.6 Lato** / 3.2 Lato | **6.3** Montserrat vs. Poppins / Inter vs. Montserrat | **4.5**, same pairs |
| **Three ramps, two each** | #AF4BCE, #142459, #820401, #DB4CB2, #176BA0, #C02323 | #DB4CB2, #176BA0, #C02323, #FCEAE6, #1CD7D2, #EF7E32 | 3.35 Montserrat / 3.2 Inter | 9.7 GS vs. Montserrat / 19.8 GS vs. Inter | 9.6 / 14.4, GS vs. Poppins |
| **Spot color** | quiet ink; spots `oklch(.56 .19 33)`, `oklch(.52 .15 245)` | quiet ink; spots `oklch(.70 .18 33)`, `oklch(.74 .13 245)` | 4.6 red spot / 6.4 quiet ink | 14.7 quiet vs. blue spot | 14.2 / 11.9 quiet vs. red spot |

**Ramp steps dropped**, as the page computes them (3:1 against the ground; `#E7E34E` is always
dropped as too near the signal):

| ramp | light | dark |
|---|---|---|
| Violet to blush | #F0A58F and #FCEAE6 dropped; only five pass, so #EA7369 is kept at 2.7:1 | #29066B and #7D3AC1 dropped |
| Blue to mint | #6DF0D2 and #C7F9EE dropped; only two pass, so four are kept at 1.5–2.4:1 | #142459 dropped; #1CD7D2 dropped for count |
| Maroon to yellow | #F7F4BF dropped; only three pass, so three are kept at 1.6–2.5:1 | #820401 dropped |

The reference image prints `#1AC9E6` twice. The fifth blue step is interpolated halfway to
`#1DE4BD` (`#1CD7D2`).

**Ramp order** is a check, not a palette. *By final rank* gives the step with the best contrast
to Google Sans and runs down the ramp, so ranked neighbors are neighboring steps: the risk on 2px
lines. *Spread* assigns steps 0, 3, 1, 4, 2, 5 down the ranking, so neighbors are two or three
steps apart. The closest-pair numbers are the same either way; what changes is whether the closest
pair sits side by side at the right edge.

### What each costs

- **Even wheel.** Calm, and no series outranks another. At one lightness, deuteranopia folds the
  six into about three (3.7). The hues were searched for the widest closest pair, with acid hues
  excluded.
- **House.** The most native set: ReCal's three zone hues, the warn amber, and two inks. Two of
  the six are grey, and terracotta against green fails deuteranopia (2.6).
- **Okabe–Ito.** The published color-blind-safe set. Of the fixed sets that hold contrast on dark,
  it has the best balance of normal and deutan separation. Its orange is 2.0:1 on the light ground. Its yellow can't
  live on light at all, so Poppins changes color between themes.
- **Bklit Primary + one.** Bklit's five, with Bklit's own emerald as a sixth. Its hues are the
  most separated, but the yellow vanishes on light (1.4) and the purple on dark (2.5).
- **The three single ramps.** One family of color, the way Mark's reference sets a chart. On the
  light ground only two to five of eight steps pass 3:1, so they fail contrast there. They are
  also the weakest pairs on the page (4.5–7.3).
- **Three ramps, two each.** Built from the same reference: two steps per ramp, searched together
  over the steps that pass 3:1, and interleaved so ranked neighbors come from different ramps. It
  is the only candidate over 3:1 in both themes with its closest pair near or over 10 under
  deuteranopia. It loses the unity of a single ramp. Each family keeps its ramp across themes but
  not its step, and Montserrat is almost white on dark.
- **Spot color.** All six in the quiet ink. The first pinned (or hovered) line takes the red spot
  and the second the blue. Editorial and quiet, but nothing can be identified until it is
  touched. Feltron has published no palette or kit, so nothing here is attributed to him.

### Recommendation

1. **Three ramps, two each.** It measures best overall, it comes from Mark's own reference, and
   it is the one candidate that holds contrast and separation in both themes and under
   deuteranopia.
2. **Okabe–Ito**, with one change before it ships: a darker orange for the light ground, and a
   decision on Poppins' color in light.

The **Even wheel** is the fallback if a single, calm voice matters more than deutan separation.
Whichever wins becomes `--series-1…6` in `color.css`, written twice per theme the way every
color token is (sRGB, then OKLCH). This is the first time the system gains categorical hues.

### What round 2 has not had

- [ ] A real phone. The page was checked at 375×700 in headless Chromium.
- [ ] Desktop Safari. WebKit headless runs the reveal and the filters without console errors.
- [ ] A screen-reader pass of the new hover layer. The crosshair and dots are `aria-hidden`; the
      readout carries the reading.
- [ ] A people test of the simulation. Machado's matrices are the standard, but a simulation is
      not a reader.

## Round 3: twelve (2026-12-06)

**Status: drawn for Mark to judge.** The page is
[`docs/system/pages/timeline-12.html`](docs/system/pages/timeline-12.html). Rounds 1 and 2 are frozen.

Mark asked for the top twelve, with "Violet to blush" and "Blue to mint" alternating, 1px lines, no
glow, and no faded ends.

- **Data:** the top twelve of the 2026-08-12 snapshot, in final-rank order. Roboto, Open Sans,
  Google Sans, Noto Sans JP, Inter, Montserrat, Poppins, Lato, Material Icons, Roboto Condensed,
  Arimo, Roboto Mono. The end labels and the pin table follow the same order.
- **Color:** one fixed palette. #1 takes violet step 1, #2 blue step 1, #3 violet step 2, and so
  on. Each ramp's six steps are round 2's picks for the theme, best contrast first.

  | theme | violet (ranks 1, 3, 5, 7, 9, 11) | blue (ranks 2, 4, 6, 8, 10, 12) |
  |---|---|---|
  | dark | #FCEAE6, #F0A58F, #EA7369, #EB548C, #DB4CB2, #AF4BCE | #C7F9EE, #6DF0D2, #1DE4BD, #1AC9E6, #19AADE, #176BA0 |
  | light | #29066B, #7D3AC1, #AF4BCE, #DB4CB2, #EB548C, #EA7369 | #142459, #176BA0, #19AADE, #1AC9E6, #1CD7D2, #1DE4BD |

- **Measured** (the line under the chart reports the theme on screen):
  - Dark: the weakest contrast is 3.3:1 (Roboto Mono). The closest pair is 5.9 (Noto Sans JP
    vs. Montserrat). Under deuteranopia the closest is **1.9** (Roboto vs. Open Sans): the two
    palest steps both read as near-white.
  - Light: the weakest contrast is **1.5:1** (Roboto Mono), and **5 of 12** steps are under 3:1, all
    blue-ramp mints plus the last violet step. The closest pair is 5.5 (Roboto Condensed vs.
    Roboto Mono). Under deuteranopia the closest is 3.4 (Roboto vs. Open Sans).
- **Rollover:** Acid HDR (the default), Acid, or Ink, with a rollover weight of 2, 3, or 4px
  (3px by default). Every other line stays 1px.
  - The rolled-over line and its end label take `--signal-ink`. Its dot and the date pill take
    `--signal`.
  - In dark, under `@media (dynamic-range: high)`, an HTML overlay sits over the plot. Its
    background is the wordmark repo's acid PQ swatch (`assets/about-ring/hdr-acid-dark-500.avif`,
    BT.2100 PQ, 16×16, inlined), with `dynamic-range-limit: no-limit`. A `mask-image` of just that
    line, at the same geometry, shapes it.
  - The overlay is shown with `visibility` only, with no opacity, transform, or filter above it.
    Dimming sits on the SVG groups.
  - Light mode, the Vision simulation, and SDR screens see only the SVG line in `--signal-ink`.
  - The end label is not lifted: 13px text is mostly antialiased edge.
  - **The lift itself is unverified here.** Headless Chrome never matches `dynamic-range: high`, and no
    screenshot carries PQ. What was checked: the overlay box equals the SVG box, a forced magenta
    overlay covers the acid line exactly, and it has no opacity, transform, or filter ancestors.
- **Pinned lines** keep their palette color. Focus is the pins plus the rolled-over line; the rest
  dim to 0.3.
- **The rolled-over label** (follow-up, Mark: a label is either "pushed out", fit among its
  siblings, or "aligned with its rule", level with its line's end). Under the Rollover controls,
  **Rollover label: At its line / In the list** and **Others: Make room / Stay**.
  - **Make room** (the default) solves the spread around the traveler at its line's true end y.
    It eases from its slot to its rule on `--dur-med` and `--ease`, and its leader shortens to
    nothing. The labels it passes step aside one 15px slot each, nearest first, 25ms apart. When
    the rollover ends or moves, everything eases back.
  - Each label keeps its own state, so a new target starts from where the label is now: no jump
    cuts and no queue. The labels live in a second, persistent SVG beside the chart (never an
    ancestor of the HDR overlay). Leaders must follow the labels every frame, and SVG `d` does not
    transition in Safari, so this is a small JS tween rather than CSS transitions. Reduced motion
    snaps.
  - The traveler always sits exactly on its rule and is never clamped. A side of the list that
    does not fit is handled in this order:
    1. It runs past the plot into the chart's own margin. The label column has the svg's full
       height to itself, away from the readout and the time axis.
    2. Its step tightens from 15px to 13px.
    3. Only then are its farthest dimmed labels hidden, pinned ones last and never the traveler.
       No case at the widths checked needed to hide a label.
  - Bug fixed: in Views at narrow widths, Roboto Mono's label used to stop five rows below its
    line.
  - Supporting changes:
    - The plot is now at least 372px tall (it was 300 under 600px wide), on the 3px grid. At
      375×700 the chart still ends at 626px.
    - Views keeps its split at 10B and its break mark, but the band under the split shrinks from
      25% to 12%. Rank keeps 25%.
    - The label column is measured at the loaded font, and re-measured on `loadingdone`, with
      2px more slack, so Roboto Condensed no longer clips at 513px.
    - The date pill hides any year label it covers, using its full width plus 4px.
  - A script checks every family in Rank and Views at 375, 513, 820, and 1440 wide, rolled over
    by keyboard (96 rollovers). It asserts:
    - the label is within 1px of its line's end;
    - no two visible labels are closer than 13px;
    - every label is inside the frame, with no horizontal scroll.

    No failures.
  - **Stay** puts the traveler at its rule; labels within one label height fade out while the
    rollover lasts, and nothing else moves.
  - **In the list** is round 3 as first pushed.
  - Checked in Rank and Views, at the top (#1 Roboto) and the bottom of the list, at 375 wide,
    and by keyboard. At rest no two labels are closer than 14px; they may cross mid-flight.
