// Barrel for WORDMARK's shared cross-app UI primitives. The component modules
// import their own token-based CSS, so consumers just import from here.

// The named-style / scope picker: rows + label + spec chips, single- or multi-select.
export { StyleScopeList, default as StyleScopeDropdown } from './src/StyleScopeDropdown'
export type {
  ScopeChipKind, ScopeChip, ScopeRow,
  StyleScopeDropdownProps, StyleScopeListProps,
} from './src/StyleScopeDropdown'

// A one-word emphasis toggle that sits in the text it marks up.
export { InlineEmphasisBubble } from './src/InlineEmphasisBubble'
export type { InlineEmphasisBubbleProps } from './src/InlineEmphasisBubble'

// Caret capture and restore for contentEditable blocks.
export { placeCaretAtStart, placeCaretAtEnd, placeCaretAtOffset, caretCharOffset } from './src/caret'

// The inline-markup tokeniser the editable blocks share.
export { splitInlineMarkup, isPlainRun } from './src/inlineMarkup'
export type { InlineTokenType, InlineToken } from './src/inlineMarkup'

// UI-kit board (component gallery preview). JS module — consumers on tsc need allowJs.
export { default as UiKitBoard } from './src/UiKitBoard'

// (A push touching src/ or this file runs .github/workflows/consumers.yml: every consumer
// is built and tested against the commit, then told to redeploy.)

// The dial: one number on one axis, with a rail, a field and a stepper. Four variants.
// The spec is DIAL.md, the promises GESTURES.md, the tests tests/behaviour.
export { AxisSlider } from './src/AxisSlider'
export type { AxisSliderProps } from './src/AxisSlider'

// min / desired / max as ONE control. Extracted from ReCal's H&J rail, which had the
// right layout on native number inputs -- platform steppers that cannot be themed and
// a hyphen where a minus belongs.
export { AxisTriplet } from './src/AxisTriplet'
export type { AxisTripletProps, Band } from './src/AxisTriplet'

// Named stops with a thumb that travels between them -- a different control from the
// dial, not a variant of it. Extracted from docs card 04 (SLIDERS.md, row 13) for
// WORDMAKE's GEOM rail; it takes its stops as a prop and names none of them.
export { StopSlider } from './src/StopSlider'
// `Stop` is also gradient.ts's ramp stop (line ~173); this one is the named kind.
export type { StopSliderProps, Stop as NamedStop } from './src/StopSlider'

// The one chevron, at the house angle, with a stroke derived from its width.
export { Chevron } from './src/Chevron'
export type { ChevronProps } from './src/Chevron'

// Icon — a Material Symbols mark on the same axes as the type beside it. The HOST loads
// the font (see Icon.tsx for the link tag and its four axes); this exports the component
// and the ink/weight contract only.
export { Icon } from './src/Icon'
export type { IconProps } from './src/Icon'

// ThemeSwitch -- Auto / Light / Dark, both looks (marks, words) over one engine. The
// engine is plain JS so a page without React (Kernpare) drives the same control with
// mountThemeSwitch(); the head-script stamp before first paint is bootTheme().
export { ThemeSwitch } from './src/ThemeSwitch'
export type { ThemeSwitchProps } from './src/ThemeSwitch'
// The theme engine itself, for a page without React (bootTheme in a head script).
export { THEMES, THEME_KEY, readTheme, applyTheme, bootTheme, mountThemeSwitch } from './src/theme.js'
export type { Theme } from './src/theme.js'

// AccentButton -- the two acid buttons, Q5 and Q6 to N4, as a pill (the Download button) or a
// chip. The light is pre-rendered, dithered AVIF (assets/accent/), never a CSS gradient. Dark
// ground only; the pill is a full render at its own size. Spec: the Interface chapter of the system page.
export { AccentButton } from './src/AccentButton'
// html.wm-jxl when the browser decodes JPEG XL (src/jxl.js, a plain script; AccentButton imports it). wmJxl() -> Promise<boolean>.
export { wmJxl } from './src/jxl.js'
export type { AccentButtonProps } from './src/AccentButton'

// BlockStyleRail — h1/h2/h3/¶ stacked in the margin of the block being edited, at the
// bottom of the ink ladder until you reach for them.
export { BlockStyleRail } from './src/BlockStyleRail'
export type { BlockStyleRailProps } from './src/BlockStyleRail'

// Glyph-set matching + cmap parsing (Glyphs scene). Each app composes its own
// extra groups / alternates on top of the shared base groups.
export { makeGlyphSets, parseCmapRanges, isSupported, enumerateCmap } from './src/glyphset'
export type { CmapRanges, GlyphGroups } from './src/glyphset'

// A real minus (U+2212) for readouts, never a hyphen.
export { nbMinus } from './src/format'

// Canonical contentEditable text-block lifecycle (raw-while-focused, commit-on-blur,
// caret capture/restore). Pairs with caret.ts + editRail.css.
export { EditableTextBlock } from './src/EditableTextBlock'
export type { EditableTextBlockProps } from './src/EditableTextBlock'

// Interactive glyph browser: equal-sized cell grid + viewer/U+ readout, search,
// copy-to-clipboard, ssXX alternate groups (wm-primitives #2).
export { GlyphPicker } from './src/GlyphPicker'
export { measureGlyphMetrics } from './src/GlyphPicker'
export type { GlyphPickerProps, GlyphPickerGroup, GlyphPickerCell, GlyphPickerMetrics, GlyphCellState } from './src/GlyphPicker'

// The letterbox: the house wordmark scanned and packed with prose (Charlie Clark's
// pretext effect). Plain-JS engine, because wordmark.nyc and this repo's system page
// script-tag it directly, and ReCal's landing pages load it as a module. No React
// wrapper: three of the four call sites have no React at all, and a Letterbox.tsx
// cannot sit beside a letterbox.js on a case-insensitive filesystem.
export { createLetterbox, JEROME } from './src/letterbox.js'
export type {
  LetterboxConfig, LetterboxHandle, LetterboxSpeckle, LetterboxLayers,
} from './src/letterbox.js'

// The house button (src/button.css -- no JS to export). The boxed one: .wm-btn, with
// .active, --solid, --quiet. The mark (.wm-icon-btn) lives in icon.css, the pill (.ui-seg)
// in toggleGroup.css. CHROME.md is the census that produced it.

// The chosen buttons (src/button-sets.css -- no JS to export), graduated from the study on
// 2026-10-08: 06 Menu, the primary (.wm-menu, .wm-menu--row, .wm-menu-list -- an enclosure
// means chosen), and 03 Rule, the secondary (.wm-rule -- the type is the control). Never both in
// one panel. Additive: .wm-btn is unchanged and nothing imports this yet. docs/system/pages/button-sets.html.

// The house grid (src/grid.css -- no JS to export): 24 columns (12 below 1024), the page
// margin, the card inset, and a 3px line that .wm-lines puts text baselines on. Its partner
// src/gridSnap.js is a plain <script> for static pages, not a module: it measures what CSS
// cannot (a block below an image) and sets --snap. GRID.md is the standard and the adoption
// checklist; docs/grid.html and the system page's Grid part show both.
// The dial whose value rides in the handle (src/dialHandle.css -- no JS to export, and
// src/dialHandle.js, a plain script): variant 03 of the system page, promoted for the Cal
// Sans case study, which loads no React. wmHandleDial.mount(el, {...}); horizontal or
// vertical; the docs card mounts this same code.
// The zoom control (src/zoomControl.css -- no JS to export, and src/zoomControl.js, a plain
// script like dialHandle.js): zoom_out, the dialHandle rail with the % in the lozenge, zoom_in,
// fit_screen, applying CSS zoom to a target. <div class="wm-zoom" data-target="#page"> is
// mounted at DOMContentLoaded, or wmZoom.mount(el). Under the theme switch it is the stacked
// alternate, .wm-theme-stack (themeSwitch.css): one width, one right edge. GESTURES.md §12.
// The phone's version, .wm-theme-stack--vertical (themeSwitch.css): the marks top to bottom,
// fixed top right, no ground; the zoom inside opens down (.wm-zoom--down). Dismissal is
// src/themeStack.js, a plain script (data-hide="scroll swipe", wmThemeStack.mount(el)).
// The host puts the class on under its own phone rule. GESTURES.md §13.
// The scrollover (src/scrollover.css -- no JS to export, and src/scrollover.js, a plain script
// like zoomControl.js): a rollover that scrolls the control's own label. Any element with
// data-scrollover -- a pill, a .wm-btn, a link -- is mounted at DOMContentLoaded, or
// wmScrollover.mount(el); a child with data-scrollover-sep (an arrow) rides between the
// repeats; data-scrollover="ital" adds Cal Sans's press-to-italic; --so-dur / --so-dir /
// --so-gap are the knobs. The element keeps its own look and never changes width. The whole
// recipe is the header of scrollover.css; the page to look at is tests/fixtures/scrollover.html.
// Born on wordmark.nyc's pills as css/marquee.css (2026-11-11).
// The house chip (src/chip.css -- no JS to export): one of a set, every option visible,
// the chosen one filled. .wm-chip / .wm-chip-row, --small, --switch, --chip-color. A chip
// chooses; .wm-btn does. Kernpare's context dial and font-proofer's preset bar draw it.
// A native <select> wearing the house chevron (src/select.css -- no JS to export):
// .wm-select-wrap around .wm-select, with a <Chevron/> hung off the wrapper.

// Motion tokens. Additive like type.css -- it defines --dur-* and styles no element.
// Apps import it from their entry stylesheet, beside type.css. Before it existed the
// system had three "fast" values and a --dur-fast only ReCal defined, at 140ms, against
// a .12s fallback everywhere else: one component, two speeds, depending on the app.
// (src/motion.css -- no JS to export.)

// wmConfirm -- the click confirm: on a press that WORKED, the control's press look blinks
// off 80ms, on 80ms, then it settles (GESTURES.md §14). Adds .wm-confirm, which runs the one
// keyframe in motion.css; no-op under reduced motion. The primitives call it on their own
// outcomes; an app calls it on its own successes. Also on window for plain scripts.
export { wmConfirm } from './src/confirm.js'

// wmCorners -- the eased corner law's pill finder (CHROME.md "Corners"). The law is CSS
// (corners.css) behind <html data-corners="eased">; this marks every element (or ::before /
// ::after) whose radius is at least half its short side, so its eased cap can be clipped.
// Starts itself on import and does nothing until the flag is set. Also on window.
export { wmCorners } from './src/corners.js'

// toast -- one line of news in a corner, with at most one thing to do: Plate, --surface-hi,
// the hairline, the house corner, a 06 Menu action and a 06 mark to dismiss. Top right on a
// desktop, the bottom on a phone (CSS, not an option; --toast-top / --toast-bottom clear the
// host's chrome). Leaves after --dur-hint unless persist; one at a time; same id updates in
// place. Plain JS for Kernpare; the host imports src/toast.css beside button-sets.css.
export { toast } from './src/toast.js'
export type { ToastOptions, ToastAction, ToastHandle } from './src/toast.js'

// iosFocusGuard -- iPhone Safari flings the page when a tap focuses editable text; this holds
// the window and every scroller around el where they were. Plain JS and one file, so a page
// without React imports it or copies it. No-op off iOS. EditableTextBlock already uses it.
export { iosFocusGuard } from './src/iosFocusGuard.js'

// Colour tokens. color.css is additive like type.css and motion.css -- it declares the
// ramp (--bg/--surface/--surface-hi/--text/--text-muted/--text-dim/--border) and styles
// no element. A theme is seven numbers, not a second palette. It sits in @layer wm.color
// so an app's unlayered :root always wins no matter the import order. These are DEFAULTS
// under the host contract, not a replacement for it: before them, 150 var() reads in this
// package resolved to nothing and INHERITED a colour rather than falling back to one.
// (src/color.css -- no JS to export. Read them from JS via the engine, never a regex:
// they compute to oklch(), and a number sweep paints 93.1% grey as rgb(93, 0, 0).)

// Type tokens (TYPOGRAPHY.md). type.css is additive — it defines --type-*/--poster-*/
// --ink-*/--track-caps and the opt-in `t-*` classes, and styles no element type, so
// importing it cannot reach existing markup. Apps import the CSS from their entry
// stylesheet and must supply --ui-font and --text-rgb (comma-separated).
export { ROLES, POSTER, INK, TRACK_CAPS, LANDINGS, type as typeStyle, ink } from './src/type'
export type { Role, Landing } from './src/type'

// Wordset, the line fitter: justified, or a rag (an alternating measure fitted line
// by line). Plain JS so a static page can script-tag it; `applyTo` fits an element in
// place, `layoutParagraph` + `lineStyle` are for consumers that render their own lines.
// Ported from Seth Thompson's demo, built on Cheng Lou's PreText.
export { layoutParagraph, lineStyle, applyTo as applyWordset,
         DEFAULTS as WORDSET_DEFAULTS, SWISS_PRESET,
         // deprecated: the names from before the engine was Wordset, until
         // font-proofer, ReCal and wordmark.nyc move
         applyTo as applyFlattersatz, DEFAULTS as FLATTERSATZ_DEFAULTS } from './src/wordset'

// A disclosure box that measures its own content, so a section's height is never a
// number anyone has to keep up to date. Used by the fitting panel's two sections.
export { Collapse } from './src/Collapse'
export type { CollapseProps } from './src/Collapse'

// The line-fitting controls. The engine above is consumed directly by static pages; this
// is the interface both paragraph views render — font-proofer in its sidebar, ReCal in
// the floating Type panel. Alignment stays with the app; everything downstream travels.
export { FittingControls, fittingMode, AlignmentButtons, ALIGNMENTS, FittedParagraph } from './src/Fitting'

// Long public-domain works: authored whole in specimens/<slug>.txt, served as the chunks
// build-specimens.mjs cuts at each FORM FEED, fetched only as far as the reader asks.
export { SPECIMENS, specimenChunks, parseSpecimen, loadSpecimen,
         type SpecimenBlock } from './src/specimen'
// The tail control travels with the loader: both apps draw the same buttons because
// they render the same component, not because two files agree today. Named for the
// component and not "Specimen", which on a case-insensitive filesystem resolves to
// specimen.ts — the loader — and fails at build with a confusing missing export.
export { SpecimenNav } from './src/SpecimenNav'
// The four paragraph styles both paragraph views show, and the one-liner that turns a
// style plus the font's H&J bands into fit options. The keys, labels, numbers and the
// resolver only; each app keeps the font fields it draws with, and its own block CSS.
export { PARA_STYLE_ORDER, PARA_STYLE_LABEL, PARA_STYLE_DEFAULTS, fitOptionsFor } from './src/paraStyles'
export type { ParaStyleKey, ParaStyleBase } from './src/paraStyles'

export type { FittingControlsProps, Alignment } from './src/Fitting'
export type { FitMode, FitOptions, FittedLine } from './src/wordset'

// Gradients — the shape of a ramp, and the three things a ramp can carry. The package
// already faded in three places and spelled it two ways; one of those spellings was the
// two-stop fade the other one wrote a paragraph explaining you must not use. Same shape
// as --dur-fast before motion.css. GRADIENTS.md has the reasoning.
//
// One mechanism, because the four techniques it was built from are one: a cubic Bézier's
// control points, sampled by curve parameter. The "clothoid gradient" of Lukas Hermann's
// and Takehiko Ono's pens IS cubic-bezier(0.416, 0.657, 0.695, 1) — fitted to their seven
// hand-written stops, RMS 0.00065 in alpha. Mass Driver's resampler eases colour with the
// same control points; variablur eases a blur radius with them.
export { EASES, resolveEase, bezierPoint, bezierY, rampStops, scrim, maskRamp, blend, blurLayers, declaration } from './src/gradient'
export type { Bezier, Ease, EaseName, RampOptions, Stop, Space,
              BlurLayer, BlurOptions } from './src/gradient'

// Mass Driver's schema: a curve PER CHANNEL, not one curve on the interpolation. The
// difference is the path — one ease re-spaces the stops along a fixed line through
// colour space, three curves move the line. Reproduces their published output exactly
// (tests/unit). It is the one thing here that resolves a colour, because steering a
// channel means knowing what the channel is; it resolves through a 1x1 canvas, the way
// letterbox.js does, and never with a regex.
export { channelBlend, resolveRGB, CHANNEL_NAMES } from './src/gradient'
export type { Triple, ChannelSpace, ChannelBlendOptions } from './src/gradient'

// A scrim and a blend are declarations and need no component. Progressive blur is not a
// declaration — it is a stack of masked backdrop layers, so it is DOM, and the stack is
// here once instead of in each consumer (where the Gaussian quadrature gets dropped and
// the blur arrives far too fast). GradientControls is the curve editor, because the
// numbers that matter in a gradient are the two control points and you cannot type those.
// Named for the headline export: ./src/Gradient and ./src/gradient are one module on a
// case-insensitive filesystem, the same trap SpecimenNav is named around.
export { ProgressiveBlur, CurveEditor, ChannelCurves, GradientControls, GradientPreview, gradientCss, GRADIENT_DEFAULTS } from './src/GradientControls'
export type { ProgressiveBlurProps, CurveEditorProps, GradientControlsProps,
              GradientSpec, GradientKind } from './src/GradientControls'

// Overlays (src/overlays.tsx -- deliberately NOT exported here): usePopoverTrigger, Popover,
// usePopoverPanel, Menu, MenuItem, Dialog, useOverlayClose -- Escape, the outside press, focus in
// and back, the trigger's ARIA, a modal's inert page and trap, on React Aria. It needs the
// react-aria and react-stately peers, which no consumer has installed yet, and font-proofer and
// ReCal import this barrel: one re-export here would break both builds. Import the file by path
// after `npm i react-aria react-stately`. GESTURES.md §16.
