# Showcase style standard

This is the look for the showcase quizzes, simulators and Moodle course. It replaces the TAFE NSW look, so demos to other RTOs don't show a competitor's branding.

- Values: [showcase-theme.css](showcase-theme.css).
- Preview: [preview.html](preview.html). Open it in a browser and use the Light / Night button.

## 1. Direction

- **Light ("Clean") is the default.** It is plain, readable and accessible: what an RTO's teachers, compliance staff and procurement people expect to see.
- **Dark ("Night") is the personality.** It is a calmer version of the site's cyberpunk style: obsidian navy, a faint grid, and cyan and green glows. Students like it, and it shows off the simulators.
- **The brand frames the content; it never competes with it.** Circuit colours carry meaning (voltage, current, resistor…), so brand colours stay out of diagrams.

## 2. Colour

The old brand sheet gives two sets of numbers for each swatch, and they don't match:
- The **RGB values** describe a blue, cyan and pale-blue set. The sheet's own headings use these.
- The **hex values** describe the logo square: mid blue, bright green and teal.

This standard keeps both sets: one as anchors, the other as accents. The surfaces come from Gemini's "option 2" (ice-white light mode, obsidian dark mode), with fixes for contrast.

| Name | Hex | Role | On white | On dark panel (#0d1e3a) |
|---|---|---|---|---|
| Obsidian | `#071326` | Dark-mode background, header gradient start | n/a | n/a |
| Navy | `#0a2a5c` | Headings (light), header gradient | 14.0 ✓ | n/a |
| Brand blue | `#0443a8` | Primary buttons, links, focus (light), header gradient end | 8.9 ✓ | n/a |
| Sky | `#3288dd` | Logo square, large shapes | 3.7 (large text only) | 4.3 (large text only) |
| Cyan | `#0ab9e2` | Primary (dark), progress bar, accent bars | 2.3 ✗ decoration only | 7.2 ✓ |
| Teal | `#59bebc` | Spare accent | 2.2 ✗ decoration only | 7.0 ✓ |
| Signal green | `#57fd75` | Logo lines, "correct" (dark), glows | 1.3 ✗ never on white | 12.4 ✓ |
| Mist | `#d5f1fb` | Logo lines on dark, circles in headers | n/a | n/a |

The numbers are contrast ratios. WCAG AA needs 4.5 for body text and 3 for large text and UI parts.

**Surfaces:**
- **Light:** background `#f6f9fc`, panels white, tint `#eef5fb`, border `#d8e3ef`, text slate `#1e293b`, labels `#475569`.
- **Dark:** background `#071326`, panels `#0d1e3a`, tint `#132a4f`, border `#1e3a66`, text `#e2e8f0`, labels `#94a3b8`.
- **Header:** the same dark gradient in both modes (obsidian → navy → brand blue), with white text.

**Feedback colours:**
- **Light:** correct `#15803d` (5.0), wrong `#dc2626` (4.8). Gemini's `#16a34a` was too pale for text (3.3).
- **Dark:** correct is the brand green `#57fd75`, wrong `#ff6b6b`.
- Never use colour alone to mark right and wrong. Always add ✓ / ✗ or words.

**Circuit and quantity colours** stay as they are in `quiz-common.css`, including their light and dark sets, so worked solutions keep matching the diagrams.

## 3. Type

| Use | Font | Weight |
|---|---|---|
| Page titles (H1) | Raleway | ExtraBold 800 |
| Headings (H2–H5) | Raleway | Bold 700 |
| Question text | Atkinson Hyperlegible Next | Bold 700 |
| Body, options, explanations | Atkinson Hyperlegible Next | Regular 400 / Medium 500 |
| Readouts, meters, scores, units | Share Tech Mono | Regular |

- **Why Atkinson Hyperlegible:** it was designed by the Braille Institute so similar characters can't be confused: capital I (current), lower-case l and the digit 1, and O and 0. That matters in electronics. Poppins, the font on the old brand sheet, draws I and l the same.
- **Anything a student must read exactly** (questions, options, values) uses Atkinson or Share Tech Mono, never Raleway. Raleway is for headings only.
- **Size:** Atkinson runs small, so body text is 1.05 rem (`--font-body-size`).
- **Raleway numbers:** Raleway draws old-style numbers by default (some digits drop below the line). Always set `font-variant-numeric: lining-nums` on headings.
- **Fallbacks:** Arial for body text, Segoe UI or Arial for headings.
- **Licences:** all three fonts are under the SIL Open Font License, so they're free to use commercially.
- **Hosting:** before going live, serve the fonts from the tool server rather than Google Fonts. It's faster, works on locked-down college networks, and avoids a privacy question from IT.

## 4. Shape and layout

- **Cards:** 14 px radius, a soft shadow, and a 1 px border.
- **Buttons:** pill shaped.
  - **Primary:** filled brand blue, or cyan in Night mode.
  - **Secondary:** an outline in the same colour.
- **Circles** are the brand shape. Use them as soft Mist circles in headers and covers, never in question areas.
- **Gradients** run obsidian to navy to brand blue. Use them in the page header, covers and dividers only, never behind text that has to be read closely.
- **Grid:** a faint graph-paper grid on the page background in both modes. It ties in with electronics and with the original site.
- **Worked solutions:** a tinted panel with a teal bar on the left, stacked fractions, and colour-coded quantities.
- **Glow:** on the primary button and the progress bar only: a soft blue shadow in light mode, a cyan glow in Night mode.

## 5. Logo and name

- **The mark is the slanted "AHT" monogram** (redrawn from Gemini's design). Each letter has its own colour, running green → cyan → blue from left to right.
- **Files:**
  - [aht-logo-dark.svg](aht-logo-dark.svg): for dark backgrounds and the header.
  - [aht-logo-light.svg](aht-logo-light.svg): for white backgrounds.
  - [aht-logo-dark.png](aht-logo-dark.png) and [aht-logo-light.png](aht-logo-light.png): transparent PNGs, 240 px high, for Moodle and anywhere SVG is not accepted.
  - The files use fixed colours. When the logo is placed inline in a page, give its paths `fill="var(--logo-a)"` and so on, and the theme sets the colours.
- **Colours:**
  - **Dark backgrounds:** green `#57fd75`, cyan `#0ab9e2`, sky `#3288dd`.
  - **Light backgrounds:** green `#15803d`, teal-blue `#0a7ea4`, brand blue `#0443a8`. Gemini's light version used cyan for the T, which is too faint on white (2.3).
- **Header:** the header is dark in both modes, so the logo there always uses the bright colours.
- **Favicon** (browser tabs, bookmarks, phone home screens): the three letters without the H's notch, on an obsidian rounded square.
  - [favicon.svg](favicon.svg): for modern browsers.
  - [favicon.ico](favicon.ico): 16, 32 and 48 px, for older browsers and Moodle.
  - [apple-touch-icon.png](apple-touch-icon.png): 180 px, for phones.
  - These are the master copies. The tool server and Moodle each get their own copy.
- **Undecided:** the name. "Anderson Home Technology – Makes IT fun not frustrating" reads like home IT support. For RTOs, consider keeping **AHT** as the company and giving the quiz line its own product name. That choice is Don's.
- **Copyright line** on every page footer: "© AHT. Licensed to *College name*. Not for redistribution." This goes with the per-college builds.

## 6. Voice

- Plain, friendly and exact. Write as a good teacher would explain it at the bench.
- Use Australian spelling, SI units with a space (`4.7 kΩ`, `12 V`), and V<sub>BE</sub> = 0.6 V conventions as in the content repo.

## 7. Where it gets applied

1. **Quiz and simulator pages.** Done: `tools/college/theme-showcase.css` in the content repo, laid over the brand-free layout `tools/college/base.css`; `build_college.py --theme showcase` picks it. The TAFE look (`theme-tafe.css`) stays the default for Don's own course.
2. **Moodle.** Set the Boost theme's brand colour to `#0443a8`, upload the logo, and add a few lines of SCSS for fonts and the header gradient.
3. **Tool pages** (home page, picker, launch info). Use the same CSS file.
