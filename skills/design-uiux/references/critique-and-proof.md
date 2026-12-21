# Critique and proof

Use before drawing options for a redesign, a "fix the UI" request, or a
critique of shipped work, and again after the proposal is rendered. Source
inspection can answer most gates; it cannot replace looking at the rendered
work. Run [slop and consistency](slop-and-consistency.md) first.

## The twelve gates

Answer every gate before options, and re-answer the same table before handoff.
One row per gate, with the evidence that decided it:

| # | Gate | Verdict | Evidence |
| --- | --- | --- | --- |
| 1 | Job | PASS / FAIL / BLOCKED / NOT_RUN | file:line or measurement |
| 2 | One primary |  |  |
| 3 | One way in |  |  |
| 4 | Row is the target |  |  |
| 5 | Disclosure |  |  |
| 6 | Structure |  |  |
| 7 | Hierarchy |  |  |
| 8 | Words |  |  |
| 9 | State and motion |  |  |
| 10 | System |  |  |
| 11 | Touch, platform, and access |  |  |
| 12 | Proof |  |  |

Verdicts are literal. `PASS` needs evidence. `FAIL` needs evidence and a user
cost. `BLOCKED` names the access or artifact that is missing. `NOT_RUN` names
what would prove it; for a gate that does not apply, write `N/A` in the
evidence. "Looks good", "seems clean", and "modern" are not verdicts.

1. **Job.** One sentence: user, job, primary action, success. Entry, next
   step, back, cancel, and recovery are part of it. Two jobs on one screen is
   a finding unless the screen names their order.
   **Two gulfs:** for the primary action, say from the render how a
   first-time user knows what to do (the signifier they see) and how they
   know it worked (feedback where their eyes already are). Either answer
   being "they learn it from the docs or a tooltip" is a finding (Norman,
   *The Design of Everyday Things*, revised 2013, gulfs of execution and
   evaluation; `attributed`). With nothing rendered, answer from the
   source's states and label it source; a gulf the source cannot settle is
   `NOT_RUN`, and the gate follows gate 11's rule (`FAIL` if any part fails,
   otherwise `NOT_RUN`).
   **Trunk test:** a page reachable by URL (web, admin, dashboard) also
   passes the [trunk test](web-patterns.md#web-specific-checks).
2. **One primary.** At most one filled/primary control per card, sheet, or
   screen. A second filled control is a finding even when it does a different
   thing. An empty screen does not repeat the toolbar's create action in its
   empty state, and does not keep a filled action for a task the empty state
   cannot yet do.
3. **One way in.** Each action has one trigger; each fact is said once. Count
   the controls that open the same sheet or write the same record. Two
   "Thêm" buttons, a row's own action repeated in its ⋯ sheet, a table chip
   plus a note with the same table, or a status badge under a status tab are
   findings.
4. **Row is the target.** A list row opens the record, not only its title.
   The whole row is tappable, with press feedback that matches the hit area.
   Keep the ⋯ button a sibling; an overlay button or link can make the row
   the target without nesting controls. Secondary actions sit behind one
   labelled ⋯, not on the row face. A switch or button in the row's figure
   column is a second action; justify it or move it.
5. **Disclosure.** Level one is complete for the frequent task; rare actions
   are one labelled control away. A cap is "+N món nữa", a control, not a
   fade. A ⋯ menu with one non-destructive item is a button, not a menu; a lone
   destructive action may stay in ⋯ as the safety rung. A disqualifying state
   (out of stock, unpaid, blocked) stays at level one.
6. **Structure.** The container fits the task: list for scan-and-act, table
   for comparison, sheet for a focused edit. No box inside a box for one
   item; no scroller inside a sheet's scroller; no table squeezed narrow. An
   empty field is an ordinary row, not a lone tile.
   **Mapping:** a control sits next to what it changes and moves the way its
   effect moves (a range is a slider, an order is a drag, a toggle beside the
   list it filters). A control that changes something out of view or in
   another card is a finding: move it into the header of the section it
   changes, as the chrome budget below requires. Only a global parameter
   the chrome budget keeps in the top row (date range, export) may sit away
   from its effect (Norman 2013; `attributed`). Which control sits where is
   this gate's; the gaps around it once placed are gate 7's.
   **Sheet gate (hard FAIL):** a sheet never holds a tab bar, segmented
   control, or chip rail, in any option or board. A sheet is one focused
   job; if it needs views, it is a screen. Choosing among a few answers is
   rows, a wheel, or a menu.
   **Chrome budget:** desktop navigation and global parameters (date range,
   export) must share **1 single horizontal row** (height <= 64px), never
   splintering into 2 or 3 stacked control rows. Mobile must never stack multiple
   consecutive tab/segmented rows or place full-width outline pseudo-buttons at
   the top. Methodology or section-specific toggles must live inside their
   section header, never as orphaned global chrome.
7. **Hierarchy.** One focal point per screen; one scan order. Rows in a group
   do not all lead with the same glyph unless the glyph is what is being
   scanned. Whitespace groups before borders or shadows.
   **Grouping (Proximity):** parts that belong together sit closer to each
   other than to anything else (Gestalt law of proximity, Wertheimer 1923;
   `attributed`); people read nearness as belonging before they read a
   label (`inferred`).
   Measure on the render, not the tokens: for each group, compare the largest
   gap inside it with the smallest gap to a neighbouring group. The inside gap
   is at most half of it (for example 8 inside, 24 between, in the project's
   spacing steps). The ratio is a house rule, not a standard; this gate owns
   it, and other files link here instead of restating it. A uniform stack
   (every block 16 or 20 apart) is a finding, because the next group reads as
   part of the last one: a row of shortcut buttons under a question's answers
   reads as more answers. Fix in this order: the spacing; then a shared
   surface only when the group is a set (gate 6 still bars a box around one
   item); then a hairline, only where neighbouring groups do different jobs.
   Groups that do different jobs also look different (similarity): answers
   and navigation never share one shape. When answers become icon-and-label
   buttons, the places beside them keep their own shape (for example round
   buttons with the label underneath), and a gap or hairline separates the
   two groups.
   **Emphasis by contrast:** the focal element wins because the rest steps
   back, not because it grows. Set hierarchy with weight and colour tier
   first and size last (Wathan and Schoger, *Refactoring UI*, 2018;
   `attributed`). Reading text uses at most three colour tiers from tokens
   (primary, secondary, tertiary) and two or three weights per screen.
   Placeholder, error, link, disabled, and on-accent text keep their own
   tokens and do not count as tiers or weights. When two
   elements compete, lower the one that matters less (a lighter tier, a
   regular weight) before enlarging the other. A value shown with a label
   leads with the value ("12 orders", not "Orders: 12") unless the label is
   what is scanned. Measure on the render: list the reading-text colours and
   weights in use. A fourth reading tier or a card where every line is bold
   is a finding; an off-scale value is gate 10's. On a spacing small fix,
   name a tier or weight problem in one line for James to schedule rather
   than fixing it there. When an option changes the type family or scale, or
   the screen is long-form reading, or a heading uses a script with stacked
   diacritics, also load [typography](typography.md).
   Depth stays with the slop table: this rule is about type and colour, not
   shadows.
   **Time-to-first-figure:** primary business metrics or status must be visible
   above the fold on entry without initial scrolling.
8. **Words.** Labels are at most four words in English and five in the
   product's other language; verb + object; no sentence labels; one fixed
   term per concept; no caption that repeats the title. Real labels, data,
   nulls, errors, prices, and translations fit.
9. **State and motion.** Empty, loading, error, long, translated, dense, and
   first-use states exist where they can occur. State is glyph + word, not
   colour alone. Destructive actions climb rather than sit on the face.
   Name which error the design prevents (Norman 2013; `attributed`). A
   **slip** is the right intent with the wrong action: a mis-tap, the wrong
   one of two neighbouring controls. Between two harmless controls, fix it
   with spacing. A destructive control on a row's face moves to its own home
   (gate 4: swipe or the ⋯ menu) with undo; widening the gap is not the fix. A
   **mistake** is a wrong idea of what will happen ("Remove" read as
   "hide"). Fix it with the outcome named on the control and a preview.
   A delete the user can reverse (soft delete, restore window) gets undo
   and no confirm, in bulk too: the undo toast states the count. An
   **irreversible action** (hard delete, a payment, or a change only someone
   else can reverse), except an outward send the product can hold back for an
   undo window ([AS-2](app-screen-defaults.md#as-2-optimistic-with-undo)), gets a confirm that names the object, and the count
   when there are several. When the backend's behaviour is unknown, treat the action as
   irreversible and list "can this be undone?" as an open question in the
   handoff. Each
   motion is necessary, classified, cancellable where a gesture drives it,
   and has a reduced-motion path.
10. **System.** Tokens only, and every size, weight, leading, and spacing
    value on the project's scale, or on the platform type ramp when the
    project has none (13 on a 12/14/16 web scale is a finding; 13 and 15
    are on the iOS ramp): no
    raw palette for semantic colour, no unitless
    line-height, no shadowed spacing token, no sub-12px text outside a
    documented exception. Run the project's guards and cite their output.
11. **Touch, platform, and access.** 44px targets on coarse pointers, 16px
    inputs, no hover-only action, safe-area clear, platform convention or a
    stated reason. Names, roles, focus order, contrast, zoom, and reduced
    motion preserve the task. Without a device or emulator, mark only the
    device-only parts `NOT_RUN` (targets as felt, platform behaviour, screen
    reader); contrast, affordance, and target geometry are measured on the
    render. The gate is `FAIL` if any measured part fails; otherwise
    `NOT_RUN`, naming the device parts still to check.
    **Looks tappable:** at rest, each control reads as a control before its
    label is read: a filled or raised surface, an outline at 3:1, or a
    chevron on a row. A pale pill whose only edge is a near-background
    hairline reads as text and FAILs. On a screen, an answer set (Yes / Not
    yet, Better / Worse) is drawn as buttons, raised in the style the product
    already uses for buttons (not a new shadow); when the project's docs ask
    for skimming by picture, each answer carries an icon that says it before
    the word does. In a sheet, gate 6 applies: rows, a wheel, or a menu.
    **Non-text contrast:** icons, outlines, focus rings, and control edges
    are at least 3:1 against what is actually behind them, such as a tinted
    disc, a card, or a photo. WCAG 2.1 SC 1.4.11 (W3C 2018; `attributed`)
    sets 3:1 for graphics needed to understand the content and for control
    boundaries that identify a control; applying it to every icon and edge is
    a house rule, stricter than the standard.
    Measure the rendered pixel, not the token: an SVG with its own gradient
    fill ignores the colour passed to it and can fade to nothing. Measure a
    fade or scrim under a floating bar at the scroll position where the last
    content stops above the bar: the fade starts at the bar's top edge, and
    text above it keeps its full contrast. A text-only contrast audit does not answer this gate.
12. **Proof.** Rendered at the real sizes (390/768/1440 or the project's
    equivalent), with the primary flow's states. No render, no `PASS`: mark
    `NOT_RUN` and name the gate for engineering.

Walk the gates in order 1–12; do not reorder by taste. The table is coverage;
the findings table is triaged by severity.

### Determinism

- Same screen + same evidence = same verdicts. If a second run differs, the
  evidence was insufficient; fix the evidence, not the verdict.
- Stop when all twelve are answered, not when the screen looks good.
- Re-run the same table after refinement. A verdict that regresses is a new
  finding even if the screen looks better.
- Give the table and the rendered sheet to a fresh-context critic (a
  subagent or new session). The critic re-runs the gates blind; disagreement
  becomes `NOT_RUN` or a finding.
- At most two fix rounds after the first full diagnosis; then hand over what
  remains.

Surface-specific first questions:

- **Dashboard:** Does the first viewport serve a real decision rather than a
  KPI wall? Can users tell what changed, what is urgent, what is stale, and
  what to do?
- **Landing page:** Can a new visitor explain the offer after the first
  viewport? Does every major claim have nearby, credible proof? Is the CTA
  honest about what happens next?
- **Mobile:** Is the primary action reachable with one hand and named by its
  outcome? After each one-way door, does every back path fail to re-enter the
  old state?

## Rendered-state matrix

Render at least the rows that apply:

| Dimension | Evidence |
| --- | --- |
| Journey | Entry, primary action, result, next step, back/cancel |
| Content | Typical, longest realistic, translated, empty, no-results, dense, error |
| Network | Loading, slow, partial, success, recoverable error, offline if supported |
| Interaction | Pressed, hover, focus-visible, selected, disabled, keyboard, sheet or dialog |
| Platform | Small and large phone, safe areas, dark mode, large text (mobile); narrow, tablet, desktop, zoom (web) |
| Data (dashboard) | One, dense, null, stale, conflicting; search, filter, sort, pagination; permissions |
| Message (landing) | First viewport, headline wrapping, CTA, proof, form pending/success/error |
| Motion | Rest, in progress, threshold, completion, cancellation, reduced motion |
| Recovery | Retry, undo, rollback, permission denial, interruption and resume |

A static artboard cannot prove timing, focus return, keyboard behavior,
gesture feel, or recovery. Mark those as unknown and leave them as gates for
engineering.

## Interaction-state proof

For each primary action and important component, record:

| Check | Evidence |
| --- | --- |
| Intent | The goal it supports and why it is visible or disclosed |
| Trigger | Pointer, touch, keyboard, route, delay, or system event |
| Rules | What can and cannot happen, and the starting value: never start from zero (prefill the likely value from the last choice or context) and bring the data forward (the trigger shows the state it will change, such as a count or "Muted until 8:00") |
| Feedback | Pressed, focus, pending, progress, toast, or status |
| Outcome | Success, partial success, error, empty, stale, or permission result |
| Recovery | Cancel, close, undo, retry, resume, or alternate path |
| Accessibility | Name, role, state, focus order and return, non-color cue |
| Motion | Timing and easing, interruption, reduced-motion behavior |
| Loops and modes | What changes on repeat use or over time (an expiry, a second visit that skips the explainer); any mode is named on screen with a visible way out |

Trigger, rules, feedback, and loops and modes follow Dan Saffer,
*Microinteractions* (O'Reilly, 2013; `attributed`).

## Finding shape

| ID | Priority | Gate | Screen/viewport/state | Evidence | User impact | Proposed fix | Rule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F-design-01 | P0–P3 | 1–12 |  | file:line or measurement |  |  | R-... |

Sort by P0–P3, then gate, then screen. Every finding keeps its ID from
diagnosis to fix to re-audit; use the project's prefix, or `F-design-<n>`.
Every finding names the gate and the rule it breaks; a rule the project has
not written gets `R-<surface>-<nn>` and is added to the project's doc.

## Completion report

State the artifact, the screens and states rendered, the content fixtures,
the device or viewport, the decisions made, and the gates left to
engineering. Do not call product behavior complete because a design or
prototype looks right.

### Handoff rules

When the design is approved, the plan ends with the rules the build must
keep. One row each: `ID | rule | status | checked by`.

- Reuse the project's rule IDs. Mint `R-<surface>-<nn>` only for a decision
  the project has not recorded; a rewritten rule keeps its ID.
- `status`: `proposed` until a shipped screen or a failing fixture proves it,
  then `established`.
- `checked by`: `static` (source scan), `rendered` (real layout), or
  `manual` (review). Manual is a to-do for a guard, not a resting place.
- Existing violations are a shrink-only baseline, never a pass. A new rule
  starts at zero.
- What a static design cannot prove — timing, focus return, gesture feel,
  recovery — is a `NOT_RUN` gate owned by engineering.

Labels are part of the handoff: at most four words in English (five in the
product's other language), one fixed term per concept, no sentence labels.

Checks static guards cannot see are worth naming for the build: runaway
leading (at most 3× the font size), icons collapsed by a shadowed size token,
a sheet inset under 16px, targets under 44px, clipped or wrapped labels,
sideways scroll at the narrowest width, pinned chrome left uncovered, and the
primary flow's round trip.

The build either passes these rules or the rule was wrong. If a rule keeps
being waived, change the rule and its reason; do not quietly stop checking
it.
