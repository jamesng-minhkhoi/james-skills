# Chart forms: pick the form from the question

Open this at step 5 of the [report-deck skill](../SKILL.md) before drawing any
chart, and again at the Style gate. A bar chart is right for one job (ranking
a few categories); most research slides ask something else. Dumping a table
into stacked bars makes the reader do the analysis.

| The slide asks | Use | Not |
| --- | --- | --- |
| How is X split, across several groups and many categories? | Heat map: groups × categories, shade = share, number in each cell | 100% stacked bars with 6+ segments and a colour key |
| Does a feature work in each group? (effect by group) | Diverging heat map: `--accent` above 1×, ink below, faded where the interval crosses 1×; "too few" cells left empty | A text table coloured only in its numbers |
| How big is one effect, and how sure are we? | Dot with interval (forest plot), log axis, units held in / units tested beside it | Bars of medians with no interval |
| How do accounts (or units) spread around the result? | Dot strip, one dot per unit, median marked | A single average bar |
| How often does X happen, per 100? (a rate people should feel) | Waffle / icon array: 10 × 10 squares, N filled | Two bars of 10% and 26% |
| What happens as time or size increases? (ordered steps) | Line with dots and values | Horizontal bars in time order |
| How does the work, method or a not-yet-measured funnel run? (a process) | Flow chart: numbered circles or plain labels joined by arrows on white, the step that matters in `--accent`; no rectangle cards | Bars of decreasing length with no data behind them; a row of boxed nodes |
| How many drop off at each step of a measured funnel? | Bars on hairlines, one per step in order, counts labelled | A flow chart with numbers hidden in the nodes |
| How did one value change? (before → after, today vs goal) | Two numbers with an arrow, or a dot moving along a track to the goal | A two-bar chart |
| Which options are common, and which win? (prevalence × effect) | Scatter: share on x, effect on y, labelled points; the opening is the empty corner | Two separate bar charts |
| Which few categories rank highest? | Bars, sorted, labelled directly | — (this is what bars are for) |
| How does a week or plan run? | Calendar or timeline | Tiles with fills |

## Rules that apply to every form

- One form per slide; label marks directly; no legend box when direct labels
  fit.
- Bars are allowed for a ranked set of up to 7 categories ("Which few
  categories rank highest?") and a measured funnel. Before keeping a bar or
  stacked-bar chart, name the row it answers; if it is neither, change the
  form. If no row fits, name the question and the form in the speaker note.
- Shade and colour carry one meaning across the deck: `--accent` = beats the
  baseline, ink = trails it, neutral grey = no clear difference. A chart with
  this key is exempt from "one accent data item per slide" (visual style).
- When the user asks another model to draw charts, the brief naming the form per chart and
  its reason and carries aggregate numbers only; every plotted number is checked
  against the data file.
