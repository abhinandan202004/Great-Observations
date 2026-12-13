---
name: InfraWatch 2.0
description: Unified observability, incident management and root cause analysis.
colors:
  paper: "oklch(13% 0.006 155)"
  paper-raised: "oklch(17.5% 0.006 155)"
  ink: "oklch(97% 0.004 155)"
  ink-soft: "oklch(87% 0.005 155)"
  muted: "oklch(72% 0.006 155)"
  rule: "oklch(42% 0.006 155)"
  phosphor-green: "oklch(80% 0.18 150)"
  phosphor-ink: "oklch(16% 0.03 150)"
  alarm-red: "oklch(72% 0.17 25)"
  caution-amber: "oklch(82% 0.15 80)"
  series-1: "#338ced"
  series-2: "#e76624"
  series-3: "#00a888"
  series-4: "#d28e05"
  series-5: "#e24d8b"
  series-6: "#0aac23"
  series-7: "#9887ef"
  series-8: "#eb6263"
typography:
  hero:
    fontFamily: "Silkscreen, ui-monospace, monospace"
    fontSize: "clamp(2rem, 1rem + 4vw, 4rem)"
    fontWeight: 400
    lineHeight: 1
  display:
    fontFamily: "Silkscreen, ui-monospace, monospace"
    fontSize: "1.728rem"
    fontWeight: 400
    lineHeight: 1.15
  headline:
    fontFamily: "Silkscreen, ui-monospace, monospace"
    fontSize: "1.2rem"
    fontWeight: 400
    lineHeight: 1.25
  title:
    fontFamily: "Manrope, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Manrope, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Manrope, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
  figure:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "1.44rem"
    fontWeight: 400
    fontFeature: "tnum"
  data:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "0.75rem"
    fontWeight: 400
    fontFeature: "tnum"
rounded:
  card: "0"
  control: "0"
  pill: "0"
spacing:
  3xs: "2px"
  2xs: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "40px"
  2xl: "64px"
  3xl: "96px"
components:
  button:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "2.75rem"
  button-hover:
    backgroundColor: "color-mix(in oklab, oklch(80% 0.18 150) 10%, transparent)"
    textColor: "{colors.phosphor-green}"
  button-disabled:
    backgroundColor: "transparent"
    textColor: "{colors.muted}"
  input:
    backgroundColor: "{colors.paper-raised}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
    height: "2.75rem"
  tag:
    backgroundColor: "transparent"
    typography: "{typography.data}"
    rounded: "{rounded.pill}"
    padding: "0 8px"
  health-down:
    backgroundColor: "{colors.alarm-red}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    padding: "0 8px"
  step-current:
    backgroundColor: "{colors.phosphor-green}"
    textColor: "{colors.phosphor-ink}"
    rounded: "{rounded.pill}"
    padding: "4px 12px"
  dialog:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "24px"
---

# Design System: InfraWatch 2.0

## Overview

**Creative North Star: "The Night Shift Console"**

A responder's screen at 3 a.m.: dark, quiet and dense, and the only light on it is what needs them. Every page wears the same near-black paper, the same dashed hairlines and the same square corners, so nothing competes with the reading. Colour is held back until it means something: one phosphor green for focus, the current step, success and the live signal; red and amber only for state.

The pixel face (Silkscreen) is the console's voice: the wordmark and every heading, set in one weight, uppercase by design of the face itself. Body copy is a plain, legible sans (Manrope), and figures are monospaced (JetBrains Mono) so columns line up and numbers read at a glance. Observability pages add one signature: the signal stream band under the header, and a short staggered rise-in as the page's boxes arrive, both still when motion is not welcome.

The binding visual reference is `src/Final theme.png`, applied as one theme on every page. Observability pages opt into its signal band with `data-theme="ops"` on `<main>`; ticketing and reading pages use the same theme without it.

**Key Characteristics:**
- Near-black, green-tinted paper; ink in three steps; no pure black or white.
- One accent, phosphor green, never used as decoration.
- Square corners on everything; dashed hairline rules draw every box and row.
- Flat: no shadows anywhere.
- Pixel headings, sans body, monospaced data.
- State is always a word first; colour repeats it.

## Colors

A monochrome green-black console with one phosphor accent and two alarm colours reserved for state.

### Primary
- **Phosphor Green** (`oklch(80% 0.18 150)`): focus rings, the current navigation underline, the current incident step, hover on controls, success, and the signal band. Text on a green fill is **Phosphor Ink** (`oklch(16% 0.03 150)`).

### Neutral
- **Night Paper** (`oklch(13% 0.006 155)`): the page and dialog background.
- **Raised Paper** (`oklch(17.5% 0.006 155)`): inputs, selects and text areas.
- **Ink** (`oklch(97% 0.004 155)`): headings, body and values.
- **Soft Ink** (`oklch(87% 0.005 155)`): labels, navigation links and button borders.
- **Muted** (`oklch(72% 0.006 155)`): table heads, captions, hints and `.status` text.
- **Rule** (`oklch(42% 0.006 155)`): every dashed hairline.

### State
- **Alarm Red** (`oklch(72% 0.17 25)`): errors, invalid fields, breaches, critical and down health.
- **Caution Amber** (`oklch(82% 0.15 80)`): warning health.
- Success reuses Phosphor Green.

### Chart series
Eight series colours (`series-1` to `series-8`) in a fixed order, validated on Night Paper for lightness band, chroma, adjacent colour-blind and normal-vision separation, and 3:1 contrast. Series take colours in that order and keep them by entity, never by rank.

### Named Rules
**The One Light Rule.** Phosphor Green is the only accent. It marks what is focused, current, healthy or live; if a green element does none of these, remove the green.

**The Word First Rule.** Every state is written ("Up, 200 in 7 ms", "Budget spent", "critical"); red, amber and green only repeat it. A screen read in greyscale loses nothing.

## Typography

**Display Font:** Silkscreen (fallback `ui-monospace, monospace`), one weight (400), for the wordmark and every `h1`/`h2`. Its pixel caps are the console's voice; never bold it, italicise it or set body text in it.
**Body Font:** Manrope (fallback `ui-sans-serif, system-ui, sans-serif`), for prose, labels, controls and `h3`.
**Data Font:** JetBrains Mono (fallback `ui-monospace, monospace`) with tabular figures, for figures, table cells on observability pages, code and identifiers.

All three are self-hosted by `next/font` at build time. The scale is a 1.2 ratio from 1rem (`--text-xs` 0.75rem to `--text-3xl` 2.074rem).

### Hierarchy
- **Hero** (Silkscreen 400, `clamp(2rem, 1rem + 4vw, 4rem)`, line-height 1): the headline on reading pages (home, sign in, request access) only.
- **Display** (Silkscreen 400, 1.728rem, line-height 1.15): the page `h1`; 1.2rem inside dialogs.
- **Headline** (Silkscreen 400, 1.2rem, line-height 1.25): section `h2`; 1rem inside dashboard panels.
- **Title** (Manrope 600, 1rem, line-height 1.3): `h3` and card titles.
- **Body** (Manrope 400, 1rem, line-height 1.55, measure 70ch): prose; headings balance, paragraphs wrap pretty.
- **Label** (Manrope 400, 0.875rem, Soft Ink): field labels, navigation, buttons (600) and table heads (600, Muted).
- **Figure** (JetBrains Mono, 1.44rem, tabular): the headline numbers in `.stats` and health counts.
- **Data** (JetBrains Mono, 0.75rem, tabular): table cells on observability pages, tags.

## Layout

- **Containers:** reading and form pages use a 48rem shell; working pages add `.wide` for the 76rem container. Gutters are 32px, 16px below 40rem. Content is centred and capped; wide screens grow the margins, not the measure.
- **Rhythm:** children of `main` are spaced 16px apart; sections open with 40px above their `h2`. Spacing steps follow the token scale (2px to 96px).
- **Grids:** dashboard panels auto-fill at `minmax(min(100%, 24rem), 1fr)` with 16px gaps; panels are container-query roots, so figures enlarge when a panel is wider than 20rem. The home hero splits 6fr / 5fr and stacks below 52rem.
- **Navigation:** one sticky header row that wraps; the wordmark sits first and pushes the links right.
- **Wide tables** scroll inside a keyboard-focusable `.table-wrapper` region, never the page.
- **Density:** working screens are dense by intent; controls keep a 2.75rem minimum height.

## Elevation & Depth

Flat and ruled. There are no shadows anywhere, and none are to be added. Structure comes from dashed hairline rules on one paper; Raised Paper is used only for form fields, not to lift surfaces. The sticky header is the one translucent layer (88% paper with a 12px backdrop blur), and dialogs separate from the page with a dimmed backdrop (80% paper), not a shadow.

**Shadow Vocabulary:** none.

### Named Rules
**The Hairline Rule.** A box is a 1px dashed Rule-coloured border on the same paper. If something needs more emphasis, change its words or its type, not its depth.

## Shapes

Square everywhere: cards, controls, tags, dialogs and status steps all have a 0 radius (`--radius-card`, `--radius-control` and `--radius-pill` are all 0). Borders are 1px hairlines: dashed for boxes, table rows, the header edge and the status steps still to come; solid for buttons, inputs, tags, fieldsets and the steps already done. Invalid fields thicken to a 2px solid Alarm Red border.

## Components

### Buttons
Outlined, square and quiet until touched.
- **Shape and colour:** transparent fill, 1px solid Soft Ink border, Ink label (Manrope 600, 0.875rem), 2.75rem minimum height, 16px inline padding.
- **Hover:** border and label turn Phosphor Green over a 10% green wash; **active** deepens the wash to 18%.
- **Focus:** a 2px Phosphor Green outline, 3px offset, shown instantly.
- **Disabled** (`disabled` or `aria-disabled="true"`): Rule border, Muted label, no wash, not-allowed cursor. Busy buttons use `aria-disabled` so they stay focusable.
- There is one button style; destructive actions are confirmed in a dialog rather than coloured red.

### Inputs and fields
- Raised Paper fill, 1px solid Muted border, 0 radius, 2.75rem minimum height, 8px by 12px padding. Hover lifts the border to Soft Ink; focus adds the green outline and a green border.
- Labels sit above in Soft Ink; hints are Muted `.status` text linked by `aria-describedby`.
- Errors wait for `:user-invalid`: the border becomes 2px Alarm Red and the field's `.error-msg` appears, with an error icon and a sentence saying what to enter.
- Checkboxes and radios use the native controls tinted with `accent-color`; choices sit in `.choice` rows, with a one-line explanation under the label.

### Navigation
The sticky header holds one wrapping row: the Silkscreen wordmark first, then Manrope links in Soft Ink at 0.875rem. Hover brightens to Ink with an underline. The current page is Ink, weight 700, with a 2px Phosphor Green underline, never colour alone.

### Cards and sections
`.task` cards and every top-level section of an observability page are dashed Rule boxes with 16px by 24px padding and no fill. Dashboard `.panel`s are the same box at 16px padding. Headings inside drop their top margin.

### Tables
Full width, 0.875rem, every row closed by a dashed hairline. Heads are Muted, weight 600; cells use tabular figures, and on observability pages cells switch to JetBrains Mono at 0.75rem and wrap anywhere. Sortable heads are buttons in the header cell.

### Tags and health badges
`.tag` is a small outlined label (1px border in the current colour, 0.75rem, 8px padding) for kinds such as "Auto", "From SLO" or "Silenced". `.health` badges carry the health word in its state colour (Phosphor Green, Caution Amber or Alarm Red); "down" inverts to a solid Alarm Red fill with Night Paper text.

### Incident status bar (signature)
The seven incident states as a row of square steps: steps still to come are dashed and Muted, done steps are solid and Ink, and the current step is filled Phosphor Green with Phosphor Ink text, weight 700, marked `aria-current="step"`.

### Dialogs
Native `<dialog>` opened with `showModal()`: Night Paper, a dashed Rule border, 24px padding, at most 32rem wide (40rem for editors, scrolling inside). Confirmations use `form method="dialog"` with "Keep it" focused first and the action second.

### Meters and figures
Budget-style quantities use a native `<meter>` (full width, 0.75rem tall, tinted by `accent-color`) with an `aria-label`, always next to the value in words. Headline numbers sit in a `.stats` list: the figure in JetBrains Mono at 1.44rem, then its meaning in body text.

### Charts
ECharts on the paper, with Muted axis labels, Rule split lines at half opacity and series colours in their fixed order. Each chart is a `role="img"` with a sentence saying what it plots, over what range. Two to four series are labelled at the line's end.

### Signal stream band (signature)
An animated signal line under the header, shown only when `main[data-theme="ops"]`, with a "Pause animation" control; it stays still when reduced motion is requested.

## Do's and Don'ts

### Do:
- **Do** put `data-theme="ops"` on `<main>` for every observability page, and nowhere else.
- **Do** take every colour, font and space from the tokens in `apps/web/src/app/tokens.css`; never write a literal colour or `font-family` in a component.
- **Do** write each state as a word first ("Down: HTTP 503, expected 2xx", "Budget spent"); colour may only repeat it.
- **Do** draw boxes and rows with the 1px dashed Rule hairline, and keep every corner square (0 radius).
- **Do** use JetBrains Mono with tabular figures for numbers that line up or are compared.
- **Do** give every interactive element an instant 2px Phosphor Green focus outline.
- **Do** give motion a `prefers-reduced-motion` fallback, and keep content visible without it.
- **Do** use native controls: `<dialog>`, `<meter>`, checkboxes, radios and selects, styled by the tokens.

### Don't:
- **Don't** add box-shadows or rounded corners.
- **Don't** introduce a second accent colour or use Phosphor Green for decoration.
- **Don't** set body copy, labels or numbers in Silkscreen, or give it a second weight.
- **Don't** signal a state with colour alone, or paint a destructive button red instead of confirming it.
- **Don't** use pure black (`#000`) or pure white (`#fff`); the paper and ink are green-tinted.
- **Don't** reorder or reassign the chart series colours by rank.
