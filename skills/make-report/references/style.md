# Style: a Confluence document

Open this when adding an icon, or when the user asks to change the look. It
applies to every report type. A change here also goes into `report.css`, never
into one report. The page should look like a clean Confluence document. Colours
were read from Atlassian's published `@atlaskit/theme` package, and the status
label from `@atlaskit/lozenge`, on 2026-12-22. Heading and spacing sizes are
our own match to a Confluence page. The styles live in
[assets/report.css](assets/report.css).

## Type

Atlassian Sans is Atlassian's own font and is not ours to embed, so the page
asks for an installed copy and falls back to Inter, loaded from Google Fonts.
Body is 16px on 24px lines. Weights: 400 text, 600 headings, 700 labels.

## Colour

| Part | Fill | Text |
| --- | --- | --- |
| Page, table body | `#FFFFFF` | `#172B4D`, secondary `#5E6C84` |
| Table header row, and the left column of page properties | `#DEEBFF` | `#172B4D` |
| Link | none | `#0052CC` |
| Table border | `#C1C7D0` | |

| Tone | Label fill | Label text | Use for |
| --- | --- | --- | --- |
| green | `#E3FCEF` | `#006644` | Passed, works, done |
| red | `#FFEBE6` | `#BF2600` | Failed, crashed |
| amber | `#FFF0B3` | `#172B4D` | Check first, partial |
| blue | `#DEEBFF` | `#0747A6` | In progress, information |
| purple | `#EAE6FF` | `#403294` | Waiting, scheduled |
| grey | `#DFE1E6` | `#42526E` | Not run, not started |

- No other fills. The user complained about "too much unnecessary tinted"
  (2026-12-22), so flow boxes, captions and body cells stay white.
- One panel per report: the answer at the top. Other notes are plain text with
  a short bold lead ("**Known gap.** …").
- Every corner is square, on the user's request. This is the one place the page
  differs from Confluence on purpose. Dots, donuts and the panel's round icon
  are marks, not boxes.
- A label is short and uppercase, with no icon. One tone keeps one meaning
  across the report.

## Icons

Icons belong in flow charts and between screenshots, not in labels, bylines or
headings. The set in [assets/icons.json](assets/icons.json) is Radix Icons. To
add one, copy the `d` value of each path from
`packages/radix-icons/icons/<name>.svg` in `github.com/radix-ui/icons`. No
emoji.

---

Icons: [Radix Icons](https://github.com/radix-ui/icons), MIT, © 2022 WorkOS.
See [NOTICE](../../../NOTICE.md).
