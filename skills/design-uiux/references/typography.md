# Typography

Use when an option changes the type family or scale, or when the screen is
long-form reading (article, help, legal, long description). Project truth wins: a project's type
tokens and documented ramp override every value here, and a departure is
marked new with its reason.

Owners elsewhere, linked rather than restated: one display size per screen
is counted in [slop and consistency](slop-and-consistency.md#consistency-check);
tabular numerals and the platform type ramp live in
[mobile principles](mobile-principles.md#visual-language); spacing between
groups and text tiers are [gate 7](critique-and-proof.md); token hygiene and
the scale (no unitless line-height, no sub-12px text outside a documented
exception, no off-scale value) are gate 10.

## Contents

- [Roles and scale](#roles-and-scale)
- [Line length](#line-length)
- [Leading](#leading)
- [Families](#families)
- [Line breaks and rag](#line-breaks-and-rag)
- [Loading and fallback](#loading-and-fallback)
- [Large text and languages](#large-text-and-languages)
- [Checks](#checks)
- [Sources](#sources)

## Roles and scale

Name roles before sizes: display, title, heading, body, secondary, caption,
label, numeric. Each role is one token holding size, weight, leading, and
tracking together, so a screen never mixes a heading size with a body
weight by hand.

Sizes come from a fixed scale whose steps grow as they get larger (for
example 12, 14, 16, 18, 20, 24, 30, 36, 48), so neighbouring steps are easy
to tell apart. Wathan and Schoger recommend a hand-picked scale over a pure
ratio because a ratio produces fractional sizes and too few small steps
(*Refactoring UI*, 2018; `attributed`). A value between steps (13, 15, 22)
is a gate 10 finding unless the project's ramp has it.

Hierarchy is set by weight and colour tier before size; the rule and its
measurement are in [gate 7](critique-and-proof.md). Large display type is
tracked slightly tighter and all-caps labels slightly looser than body; body
keeps the face's default tracking.

## Line length

Body text on a wide screen sits at about 45–75 characters per line, with
around 66 as a comfortable target (Bringhurst, *The Elements of Typographic
Style*, 1992, as carried by Santa Maria, *On Web Typography*, 2014;
`attributed`). Set it with a `max-width` in `ch` on the text column, not by
shrinking the font. On a 390 phone, body naturally lands near 35–45
characters; that is expected, not a finding.

Measure the rendered line: count characters on the longest full line at 1440
and at 390. A paragraph spanning a 1440 content area (often 120+ characters)
is a finding. Captions, table cells, and UI labels are not held to the
reading range.

## Leading

Leading follows line length and size: the longer the line, the more leading
it needs so the eye finds the next line; the larger the type, the less it
needs (Santa Maria 2014 and Wathan/Schoger 2018 both make this point;
`attributed`). As a reasoning aid, body near 1.4–1.6× its size, headings and
display near 1.1–1.25×. For scripts with stacked diacritics (Vietnamese),
headings start near 1.3× (a house value, not a standard) and the longest
locale heading is checked on the render for marks touching the line above.
Store the result as the system's absolute value (for
example 24 on 16), because gate 10 bars unitless line-height tokens. The
handoff's ceiling of 3× the size still applies.

## Families

Default to one family and build emphasis from its weights, per
[mobile principles](mobile-principles.md#visual-language). A second family is
allowed only for a named role (display or numeric) and only when the brand
already uses it or the option argues for it as new. Two families pair by
contrast in structure (a serif display over a sans body) with similar
x-heights, never two faces that are almost alike.

Before proposing any family, confirm it covers every script and character
the product ships: Vietnamese stacked diacritics (ệ, ữ, ở), currency
symbols, the weights the roles need, and tabular figures if numbers are
compared. A missing glyph falls back to another face mid-word.

## Line breaks and rag

- Headings break at sense, not at a word that changes the promise; check the
  longest real heading at each width.
- `text-wrap: balance` on headings and `text-wrap: pretty` on body are
  progressive enhancement; the layout must read correctly without them.
- Left-aligned, ragged-right body on the web. Justified text without
  hyphenation opens rivers; if a project justifies, it sets `lang` and
  `hyphens: auto` and the render is checked at 390.
- No single word alone on the last line of a short paragraph or card copy,
  and no punctuation wrapping to the start of a line (see
  [slop and consistency](slop-and-consistency.md)).

## Loading and fallback

Web fonts arrive late. Name the strategy in the handoff: which faces are
preloaded (the body regular and the hero display at most), the
`font-display` choice (`swap` for brand text, `optional` where a fallback is
acceptable), and a metric-matched fallback (`size-adjust`, `ascent-override`
or a library such as `next/font` that generates them) so the swap does not
shift layout. A board capture cannot show the swap: T7 stays `NOT_RUN` until
the built page is loaded with fonts delayed, and is named as a gate for
engineering.

## Large text and languages

- **Mobile:** render the screen at the platform's largest standard text size
  and at one accessibility size (iOS Dynamic Type, Android font scale). Rows
  grow taller, labels wrap instead of truncating, and the primary action
  stays reachable. A fixed-height row that clips at large text is a finding.
- **Web:** 200% zoom without loss of content or function (WCAG 2.1 SC 1.4.4)
  and the text-spacing overrides of SC 1.4.12 (line height 1.5×, paragraph
  spacing 2×, letter spacing 0.12×, word spacing 0.16×) without clipping
  (W3C 2018; `attributed`).
- **Languages:** render the longest locale the product ships. Vietnamese and
  German labels run longer than English, and stacked diacritics collide when
  leading is tight; let the container grow rather than shrink the type.

## Checks

A check reports a measurement; it does not get a verdict. A failed check
becomes a finding under the gate it feeds, and the gate gets the verdict.
Measure on the shipped page before options and on a capture of the board's
own HTML for a proposal, and say which; a capture keeps the rung at
`declared`. Write `NOT_RUN` for what neither can show. At handoff each check
becomes a row of the handoff rules (`ID | rule | status | checked by`).

| ID | Check | Feeds gate | Finding when |
| --- | --- | --- | --- |
| T1 | Roles | 10 | A text element has no role token, or a role is restyled by hand |
| T2 | Scale | 10 | A size, weight, or leading value is off the project's scale |
| T3 | Measure | 7 | Reading body exceeds about 75 characters per line at 1440 |
| T4 | Leading | 7 | Ascenders, descenders, or diacritics touch, or a long measure has display leading |
| T5 | Families | 10 | A second family appears without a named role, two faces are near-identical, or a face lacks a glyph the product ships |
| T6 | Breaks | 8 | A heading breaks mid-promise, or a lone word or punctuation mark sits alone on a line |
| T7 | Loading | 12 | No preload or fallback strategy is named, or the swap shifts layout on the built page (`NOT_RUN` before a build) |
| T8 | Large text | 11 | Text clips or truncates a primary label at the largest standard size, 200% zoom, or the longest locale |

## Sources

- Jason Santa Maria, *On Web Typography*, A Book Apart, 2014.
- Robert Bringhurst, *The Elements of Typographic Style*, Hartley & Marks,
  1992 (line length range, via Santa Maria).
- Adam Wathan and Steve Schoger, *Refactoring UI*, 2018 (hand-picked scale,
  leading by size and length, weight and colour before size).
- W3C, WCAG 2.1, 2018: SC 1.4.4 Resize Text, SC 1.4.12 Text Spacing.

Ideas are paraphrased; no text is copied from the books.
