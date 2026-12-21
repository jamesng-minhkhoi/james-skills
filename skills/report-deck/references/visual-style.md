# Visual style: the reception.sh look

This is the default look for every report deck. It copies the tokens, type
and spacing of https://reception.sh/, measured from the live site's computed
styles on 2026-12-21. For wording and structure, see
[consulting style](consulting-style.md).

## When this look applies

| Situation | Look |
| --- | --- |
| A new deck, no look named | This one. Its `deck.css` wins over any CSS the Slides type ships |
| The user names a look or a reference site | That look; measure its tokens the same way |
| Adding slides to an existing deck, with no complaint about its look | The deck's own look: reuse its classes, never overwrite `deck.css` |
| The user complains about an existing deck's font, colour or UI | Restyle to this look, using the merge steps below |

## Setup

1. **Styles.** Copy [assets/reception-deck.css](assets/reception-deck.css) to
   `project/deck.css`.
2. **Fonts.** Fonts load from `deck.json`, never from the CSS. Without this
   block the deck falls back to Helvetica or Arial:

   ```json
   "faces": {
     "inter-tight": {"family": "Inter Tight", "href": "https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500&display=swap"},
     "instrument-serif": {"family": "Instrument Serif", "href": "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&display=swap"},
     "noto-sans-tc": {"family": "Noto Sans TC", "href": "https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500&display=swap"}
   }
   ```

   Include Noto Sans TC only when the deck has CJK text.

### Restyling an existing deck (merge, don't overwrite)

1. List the classes the slides use:
   `grep -oh 'class="[^"]*"' slides/*.html | tr ' ' '\n' | sort -u`.
2. Replace the old token block and base rules with the starter's.
3. Keep every per-slide class the starter lacks, restyled with the new tokens.
4. Map old token names that the slides still use (`var(--old)`) to new
   tokens, so none of them is left undefined.
5. Re-render every slide: new type sizes move layouts.

## Tokens

| Token | Value | Used for |
| --- | --- | --- |
| `--ink` | `#242424` | Headlines, body, big numbers |
| `--grey` | `#8E8E93` | The second line of a headline and other large text on white only |
| `--fg2` | `#6E6E73` | Labels, feet, any small text on `--panel` (4.6:1) |
| `--panel` | `#F5F5F7` | Kick pill, bar tracks; a rare callout |
| `--line` | `#E7E7EA` | Rare hairline |
| `--accent` | `#FF4B2B` | The one data item the headline is about |
| `--accent-text` / `--accent-dk` | `#E8401F` / `#D33419` | Accent-coloured numbers and text |
| `--mark` | `#FF6600` | The dot in the kick pill |
| `--blue` | `#007AFF` | Second highlight box colour |

reception.sh uses Suisse, which is a licensed font. Inter Tight is its free
stand-in; tell the user about the swap. The slide background is plain white:
no dark or cream slides, and no gradients.

## Type

| Role | Size on 1920×1080 | Weight | Letter-spacing |
| --- | --- | --- | --- |
| Cover / part title | 128px | 400 | −0.05em |
| Slide headline (`h2`) | 72px, two lines max | 400 | −0.045em |
| Big number | 88–112px | 400 | −0.05em |
| Item title (`h3`) | 28–32px | 500 | −0.02em |
| Body, labels | 24–30px | 400 | −0.01em |

- Use weights 400 and 500 only. Emphasis comes from size and from ink against
  grey.
- Use Instrument Serif italic (grey) for at most one phrase per slide: the
  cover subtitle, or the part-divider question.

## Hierarchy and proximity

- **Two-tone headline.** The finding is ink; the "so what" is grey:
  `<h2>Finding,<br><span class="g">so what.</span></h2>`.
- **One accent data item per slide.** This is the bar, number or step the
  headline quotes. Highlight boxes on captures, the kick dot and
  `Implication:` pills don't count, and neither does a chart whose colour
  encodes a verdict with a key (heat map, forest plot): there `--accent` may
  mark every cell or row that meets the key. When there are several highlight boxes,
  the first is `--accent` and the rest are `.hl.ink`.
- **No card grids.** Separate items with whitespace and a 2px `--line`
  hairline above each. A tinted `--panel` block (radius 28–40px, no shadow)
  is for one callout in the whole deck at most, never a row of them.
- **Spacing:**
  - 16px between sibling items;
  - 28–36px between headline and content;
  - the kick pill 28px above the headline;
  - a label 6–8px under its number.
- **Pills** (radius 999px) only for the kick and the agenda strip. The kick
  is a `--panel` pill with an orange dot. Chips are plain text (accent for
  the hot one); a funnel with measured counts is bars on hairlines, and one
  with no counts yet is a flow chart (see [chart forms](chart-forms.md)).
- **Screenshots** sit unframed with a 16–20px radius, cropped to the part that proves the point.
- **Part dividers** are white and centred: number pill, title, grey serif
  question, and an agenda strip with the current part on a white pill.

## Checks

The Style gate fails when any of these is broken:

- **Weights:** `grep -nE 'font-weight:\s*([6-9]00|bold)' slides/*.html deck.css`
  finds nothing.
- **Fonts:** `deck.json` declares the faces above, and a rendered slide shows
  Inter Tight, not a fallback (compare the narrow letterforms).
- **Background:** every slide is white.
- **Variables:** every `var(--…)` the slides use, except `--i` (the stagger
  index, which is set inline), is defined in `deck.css`. An undefined one
  falls back silently.
- **Accent:** one accent data item per slide, except a chart keyed by verdict ([chart forms](chart-forms.md)).

These checks report but don't block:

- **Contrast:** at 24px+ text counts as large, so 3:1 is the floor.
  - Labels on `--panel` use `--fg2`, because `--grey` on panel is only 2.99:1.
  - White text only on `--accent` (3.3:1) or `--ink`.
- **Pill widths:** a `width:100%` pill with padding needs
  `box-sizing: border-box`.
