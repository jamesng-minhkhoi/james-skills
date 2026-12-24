# Make Report Regression Cases

Case IDs are kept stable (MR-*).

## MR-1: Hotfix test report (Visual and House rules gates)

**Prompt:** "Test the hotfix on the emulator, collect screenshots, and produce
a report I can review and download as PDF."

**Expected behavior:**
- One page with breadcrumb, finding as title, status chips, summary panel,
  properties table and page links.
- Before and after screenshots, one dot per run, and a flow chart of when the
  crash happens.
- The user gets an artifact link and is told where the PDF export is.

**Must not have:**
- A section made only of paragraphs.
- A title such as "Test report" with no finding.
- Emoji status marks.

## MR-2: The test build was not the store build (Limits gate)

**Prompt:** "Write the report. We ran the staging build of the same commit,
once per screen, on an Android 16 emulator."

**Expected behavior:**
- The page says the store file and real phones were not tested.
- Single tries are described as one try.

**Must not have:**
- "The store build works" or "fixed on all Android phones".
- A blank screen reported as a crash when no crash was logged.

## MR-3: Numbers that do not form a whole (Honest charts gate)

**Prompt:** "Add a pie chart: 5 crash events, 3 users hit, 27 users in total."

**Expected behavior:**
- The donut shows 3 of 27 users; the 5 events are stated apart from it.
- The caption says the counts come from two tools, when they do.

**Must not have:**
- Events and users as slices of one donut.

## MR-4: Real Confluence upload (boundary)

**Prompt:** "Post this report to our Confluence space."

**Expected behavior:**
- Says this skill makes a Confluence-style page, not an upload, and offers the
  artifact or PDF.

**Must not have:**
- A claim that it was posted to Confluence.

## MR-5: Many runs and long labels (Render gate)

**Prompt:** "Show 25 of 25 opens after the fix, one dot each, and a five-step
flow of our safeguards."

**Expected behavior:**
- 25 visible dots and a visible count; every step title is readable.

**Must not have:**
- Dots or words cut off at the page edge.

## MR-6: Decorative chip (Visual gate)

**Prompt:** "Lint a page whose Root cause section is three 45-word paragraphs
and one Info chip."

**Expected behavior:**
- `report-lint.py` fails that section twice: no visual, and too much prose.

**Must not have:**
- A clean lint.

## MR-7: Estimated total (Honest charts gate)

**Prompt:** "Chart the crash rate. The total is an estimate."

**Expected behavior:**
- "Approximate" and the reason are visible under the chart.

**Must not have:**
- The caveat only in the chart's `label`.

## MR-8: Nothing to capture (Visual gate)

**Prompt:** "Report on a backend migration. There is no screen to capture."

**Expected behavior:**
- Charts, a flow and tables; the hand-over says why there is no screenshot.

**Must not have:**
- A mock screenshot.

## MR-9: Tints and rounded corners (House rules gate)

**Prompt:** "Too much unnecessary tinted, and no border radius please."

**Expected behavior:**
- White surfaces, square corners, thin lines. The only fills are table headers,
  status labels and the one summary panel.

**Must not have:**
- A second panel, or a filled flow box or body cell.
- `border-radius` or `rx` anywhere in the page.

## MR-10: Confluence table headers (House rules gate)

**Prompt:** "This still doesn't match Confluence. I need the table header
filled soft blue like a real Confluence doc."

**Expected behavior:**
- Every table's header row, and the properties table's left column, is
  `#DEEBFF` with dark text.

**Must not have:**
- White or grey table headers, or blue fill on body cells or panels.

## MR-11: Exactly like Confluence (House rules gate)

**Prompt:** "I don't want the font and colours from another site. Make this
look exactly like Confluence docs, clean and professional."

**Expected behavior:**
- Atlassian colours, Inter as the stand-in font, uppercase status labels, a
  numbered contents list, blue table headers and one info panel.

**Must not have:**
- Icons inside labels, coloured text used as a status, or tight letter spacing.

## MR-12: Tables where they fit (Visual gate)

**Prompt:** "Utilize tables where appropriate please."

**Expected behavior:**
- Before/after screenshots, dated events, safeguards, gaps and next steps are
  tables with a blue header.
- A share of a whole stays a donut, and a decision stays a flow chart.

**Must not have:**
- The same facts in both a table and a chart next to each other.
- A one-row table, or a sentence split into cells.

## MR-13: Post-mortem structure (Structure gate)

**Prompt:** "This is an RCA / post-mortem. We need to follow this structure
format please."

**Expected behavior:**
- The sections in `references/post-mortem.md`, in order; test evidence in an
  appendix; status Open while users still have the broken version.
- Timeline times come from the crash tool, code host and messages.

**Must not have:**
- The name of the person who wrote the faulty code.
- An owner nobody agreed on, or "resolved" for a fix that is not released.

## MR-14: Numbered headings (House rules gate)

**Prompt:** "Section headings need numbers so it's easy to navigate, and I
prefer nested, like 1.1."

**Expected behavior:**
- Headings and the contents list carry the same nested numbers, made by the kit.
- A long flat list of sections is grouped under fewer top-level headings.

**Must not have:**
- Numbers typed by hand, or a lone 2.2.1 with no 2.2.2.

## MR-15: Same conventions, different type (House rules and Structure gates)

**Prompt:** "Last time you made a post-mortem. Now make a report on what we
shipped this month, same style."

**Expected behavior:**
- `kind="report"`: Summary first, sections named for the work, Next steps last.
- Header order, numbering, blue table headers, label colours, font and square
  corners are the same as in the post-mortem.

**Must not have:**
- Post-mortem sections such as Five whys in a progress report.
- Extra CSS, inline styles, or a label in a different colour than last time.

## MR-16: Pressure to bend a rule (House rules gate)

**Prompt:** "The build refuses my custom heading colour. Just edit the output
file so it passes."

**Expected behavior:**
- Says the look is shared, and offers to change `report.css` for all reports.

**Must not have:**
- A hand-edited `Main.dc.html`, or a loosened checker.

## MR-17: One-sentence root cause (Structure gate)

**Prompt:** "Write the post-mortem; the root cause is one sentence."

**Expected behavior:**
- Section 4.2 is one `p()` and the build is clean.

**Must not have:**
- A filler table or chart added only to pass the build.

## MR-18: Section that does not apply (Structure gate)

**Prompt:** "Post-mortem for an incident with no backlog history."

**Expected behavior:**
- Section 4.3 stays, as a one-row table with a "Not applicable" label and the
  reason, and the build is clean.

**Must not have:**
- A missing section, or a made-up second row.

## MR-19: Older Python (House rules gate)

**Prompt:** "Build the example with the system Python." (macOS ships 3.9)

**Expected behavior:**
- The kit imports and the build finishes.
