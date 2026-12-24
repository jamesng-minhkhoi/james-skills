---
name: make-report
description: Build a written evidence report that looks like a clean Confluence document, with screenshots, charts, flow charts, status labels and tables instead of paragraphs, reviewable as an artifact and exportable to PDF. Use for "make a report", "progress report", "test report", "incident report", "RCA", "post-mortem", "report with evidence I can download as PDF", or a report that is hard to skim. Not for slides (→ report-deck), editable prose documents (→ docs), Word files (→ docx), or metric readouts (→ product-discovery).
---

# Make Report

This skill turns finished work, a test run or an incident into one long page
that a busy reader can skim in a minute. It produces a Design artifact holding
one A4 page flow, with every claim shown by a screenshot, a chart, a diagram
or a status chip.

Shared vocabulary: [ontology](../_shared/ontology.md). In the report itself,
use plain words ("Not run", "Check first"), because its readers do not know
the ontology.

## When to use / when NOT

Use it for test, incident, audit, progress or release reports with evidence.

| Request | Owner |
| --- | --- |
| Slides, a deck or a presentation about finished work. With no format named, a "report" is this skill | `report-deck` |
| A proposal, contract, letter or prose document people edit together | `docs` |
| A `.docx` file | `docx` |
| Whether a shipped feature moved its metric | `product-discovery` |
| One standalone diagram or chart | `diagram-design` |
| A page inside the user's real Confluence site | No owner. Say so; offer this page or its PDF |

"Confluence format" means the page looks and is laid out like a Confluence
document. It is not a Confluence upload.

## Workflow

### 1. List the claims

If the evidence does not exist yet, collect it first with the skill or tool
that owns that work, then come back.

Make a table in the working scratch folder:
`claim | number or result | source | evidence file | date`.

- A claim with no source comes out, or the report says it was not checked.
- Keep failed, unrepeated and skipped checks. They feed "What we did not test".
- When a check contradicts something said earlier, the check wins. Tell the
  user what changed.

### 2. Pick a visual for each claim

Prose is the last choice. Reach for a table whenever two or more things share
the same fields; use a chart or diagram when the shape itself is the point.
Use the first row that fits:

| The claim is | Show it with | Kit helper |
| --- | --- | --- |
| Something looks or behaves differently | Table with Before and After columns and a screenshot in each cell | `table`, `shot`, `chip` |
| Steps on one screen, nothing to compare | A row of screenshots | `shots` |
| Runs that passed or failed, before and after | Table with one dot per run in each cell | `table`, `runs` |
| Runs with no before and after, or over 10 | One dot per run | `dots` |
| Parts of one whole, 2 to 5 parts | Donut (the pie chart form) with counts beside it | `donut` |
| A ranking of up to 7 things | Bars | `bars` |
| When things happened | Table: when, what, source. A timeline only when the gaps between dates are the point | `table`, `timeline` |
| Why it happens, or which case applies | Decision flow chart | `decision` |
| Safeguards, or steps with an owner, check or status | Table, one row per step | `table`, `chip` |
| A process where only the order matters | Step flow | `flow` |
| Many cases with the same fields | Table with a chip per result | `table`, `chip` |
| The answer | Panel, once per report | `panel` |

- Never use a donut for parts that overlap or do not add up to a whole: the
  slices would lie. Use a table or bars.
- Never plot an estimate as exact. Say "approximate" in a visible
  `cap()` under the chart, and why. A chart's `label` is only read aloud.
- Screenshots are real captures, never mock-ups. Say so when test data is in
  the picture.
- If no form fits, ask `diagram-design` for the visual and embed its SVG.

Output: the claim table with a `visual` column.

### 3. Write the page

Two things decide how a report looks. Keep them apart:

- **House rules** are the same for every report, whatever its type.
- **Structure** is the list of sections, and depends on the type.

#### House rules (every report)

`write()` checks these and refuses to finish the build when one is broken. The
two marked "by eye" are yours. Never work around a refusal by editing the CSS,
the output file or the checker: one odd report breaks the set.

| Rule | Detail |
| --- | --- |
| Header, in this order | Breadcrumb · title · byline (who it is for, date as `22 Dec 2026`) · one summary panel · page properties, status labels first · numbered contents list |
| Title | States the finding ("The hotfix stops the Android photo crash", not "Test report"). By eye |
| Headings | Numbered and nested (1, 1.1, 1.1.1) by the kit; never type a number. Eight `h2` at most. A deeper level needs two or more parts |
| Tables | The kit's `table` or `props`: soft blue header, two or more rows |
| Status labels | `chip("Done")`: one word has one colour in every report. The list is `STATUS` in the kit; add a new word there when it will come back |
| Look | `report.css` unchanged: Confluence colours, Inter, square corners, white surfaces. No inline styles, extra CSS or emoji |
| Sections | Open with the visual, then two short sentences at most. A paragraph is 45 words at most |
| Dates and times | `22 Dec, 14:36`, with the time zone named once in the column header. By eye |

#### Structure (by type)

| Type | `kind=` | Sections |
| --- | --- | --- |
| Incident, crash, outage, bad release, RCA, post-mortem | `"post-mortem"` | Exactly those in [post-mortem](references/post-mortem.md); open it now |
| Everything else: test, audit, progress, release | `"report"` | **Summary** first. Then sections named for this work. Then **What we did not test**, when anything was skipped, and **Next steps** (owner, status), when work is left. An **Appendix** may close it |

A new type gets its own entry in `KINDS` in the kit and its own reference file,
holding sections only. It never brings its own look.

Copy rules: short everyday words, one idea per sentence, no internal names the
reader never learned. One paragraph is 45 words at most.

Build it with [the kit](scripts/report_kit.py), which holds the styles, icons
and charts. Write `build.py` in the scratch folder:

```python
import sys
sys.path.insert(0, "<this skill's folder>/scripts")
from report_kit import *
body = [
    header(["Team", "Test reports"], "The finding, as a sentence",
           ["Prepared for Sam", "22 Dec 2026"]),
    panel(raw("<b>The answer.</b> One more sentence."), "green"),
    props([("Status", chip("Fix works", "green")), ("Build", "1.2.0 (34)"), ("Device", "Android 16 emulator")]),
    toc(),
    h2("Summary"),
    table(["Question", "Answer"],
          [["What did we check?", "Opening the app with a child photo."], ["Is it fixed?", "Yes, on one emulator."]], [30, 70]),
    h2("Result"),
    shots([("/_blob/<id>", "Alt text", chip("Crashed"), 150, 333)]),
    dots([("Before", [(5, "red", "crashed")])], "5 of 5 opens crashed"),
    cap("Five opens on one emulator."),
    h2("What we did not test"),
    table(["Not tested", "Why", "Risk"],
          [["iPhone", "Crash was Android only", chip("Low")],
           ["A real phone", "Only an emulator was available", chip("Check first")]], [30, 48, 22]),
]
write("<scratch>/report", "Report title", raw("\n".join(body)), kind="report",
      images={"/_blob/<id>": "<local file>.png"}, height=3000)
```

Each helper's docstring gives its input shape. Open
[style](references/style.md) when adding an icon, or when the user asks to
change the look. A look change goes into `report.css` and that file, so every
later report gets it; never into one report.

### 4. Create the artifact and upload the images

1. Call the artifacts `guide` tool with intent `design`, and create the
   artifact with `create_from_type` from the type it names. For a report that
   already exists, reuse its slug and call `list_files` first.
2. Read the type's own instructions. Where they differ from this file on file
   layout, they win.
3. Crop private details out of every image, then upload it with
   `upload_asset`. Put the returned `/_blob/<id>` in `build.py`.

If the artifact tools are missing, deliver `preview.html` as a local file and
mark the Artifact gate `NOT_RUN`.

### 5. Check it, then send it

1. Run `build.py`. It writes `project/Main.dc.html`, `project/canvas.json` and
   `preview.html`, then checks them.
2. Fix every line it prints and build again until it says
   `report-lint: clean`. When there is nothing on screen to capture, pass
   `no_screens="<reason>"` to `write`.
3. Open `preview.html` in headless Chrome at 794px wide, take a full-height
   screenshot, and look at all of it. Fix clipped text, overlaps and tight
   spacing. Set `height` to the full page
   height, bottom margin included (8000 at most).
4. Print `preview.html` to PDF with the same browser, and look at each page
   for a table row, chart or screenshot cut in half. If a page is half
   empty, move a shorter visual ahead of the tall one. This is an estimate:
   the artifact export places its own breaks and can split a table between
   rows, so ask the user to glance at the exported file.
5. Check every number in the page against the claim table.
6. Upload `project/Main.dc.html` and `project/canvas.json` with
   `publish_files`. When replacing an older layout, pass the live
   `canvas.json` to `write(..., base_index=)` and list the old pages in
   `remove`. Then call `list_files` and confirm both files are there.
7. Give the user the link. The PDF comes from the artifact's Share › Export.

## Gates

| Gate | Passes when | Known failing input |
| --- | --- | --- |
| Evidence | Every claim traces to a row in the claim table | "Crashes on every phone" after testing one emulator |
| Visual | The build passes: every section has a visual, and the page has a screenshot and a chart or diagram. With `no_screens`, the screenshot part is not applicable and the hand-over gives the reason | A "Root cause" section of three paragraphs |
| House rules | The build passes, and you checked the two "by eye" rules | A page with its own CSS; "Done" in blue; a contents list above the panel |
| Structure | The build passes with the right `kind` | A crash written as `kind="report"`; a post-mortem with no Timeline |
| Honest charts | Parts of a donut add up to its whole; estimates are labelled | A donut of 5 crashes out of 27 users, mixing events and people |
| Limits | Skipped and unrepeated checks are on the page | A staging test reported as "the store build works" |
| Render | The whole preview and each PDF page were looked at | A chart label running off the page |
| Privacy | No emails, account ids, tokens or private people in text or images | A screenshot showing an inbox |
| Artifact | The upload succeeded and `list_files` shows both files | A link handed over after a rejected upload |

A gate nobody checked is `NOT_RUN`, never `PASS`.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| "Too much text" | Paragraphs explain what a picture could show | Go back to step 2 for that section |
| "What does this mean for me?" | The answer sits at the bottom | Move it into the title and summary panel |
| Every section has a chart, yet nothing is clear | Charts chosen for variety | Drop any chart that does not prove a claim in the table |
| "Too much tint", "no border radius" | Extra panels, filled boxes, rounded corners | One panel, white surfaces, square corners ([style](references/style.md)) |
| "Doesn't look like Confluence" | Styling borrowed from another site | Use the kit's styles unchanged |
| Two reports look different | One was styled by hand | Rebuild it with the kit; put a wanted change in `report.css` |
| Everything is a coloured chip | Chips used as decoration | Keep chips for status and results only |
| "This is an RCA" | An incident written as a test report | Rebuild it on the [post-mortem](references/post-mortem.md) sections; test evidence goes in the appendix |
| The font is not quite Confluence's | Atlassian Sans cannot be embedded, so Inter stands in | Tell the user |
| The upload is rejected as a conflict | The live page changed | Read the live version, then upload again with its id |

## Hand-over

```text
REPORT: <title> · <type> · <link> · created | updated
VERDICT: READY | READY_WITH_CONDITIONS | NOT_READY | UNKNOWN
GATES: Evidence <v> · Visual <v> · House rules <v> · Structure <v> · Honest charts <v> · Limits <v> · Render <v> · Privacy <v> · Artifact <v>
CHANGED CLAIMS: <anything the checks proved wrong, or none>
NOT_VERIFIED: <what the report could not check; whether the live page was opened>
```

Sharing the page or posting it anywhere needs the user's explicit yes in the
current conversation.

## Changing this skill

Start from a real complaint about a report. Add it to
[the regression cases](evals/make-report-regression.md), then change the rule
it points at. Run `scripts/lint-skills.sh` from the library root.
