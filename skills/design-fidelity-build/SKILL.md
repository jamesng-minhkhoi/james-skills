---
name: design-fidelity-build
description: Build or fix mobile (Expo/React Native) UI so it matches an approved design artifact exactly, including the screen and state transitions the design already defines, and prove it with a rendered side-by-side loop. Use when implementing from design images, a prototype or Figma, or when a build "doesn't match the design" or lacks transitions. Not for choosing the design (→ design-uiux), web UI (→ frontend-web-engineering), generic mobile engineering (→ frontend-mobile-engineering), or review (→ auditor).
---

# Design fidelity build

Turn an approved design into running mobile UI that matches it, measured rather
than eyeballed, with every transition the design system or artifact already
defines. The artifact is a built screen set, a fidelity sheet per screen
(reference above, render below), a findings list with numbers, and a motion
inventory whose rows were seen running.

The owner already did the design. Re-deciding, softening, or "close enough" is
the failure this skill exists to stop. Functional e2e passing proves a flow
completes; it never proves a design match.

Shared vocabulary: [ontology](../_shared/ontology.md). A screen is `declared`
until built, `rendered` once captured next to its reference, `interactive` once
driven through its states. A PASS here is at most `rendered`/`interactive`; an
audit verdict belongs to the `auditor`.

## When NOT to use

- Deciding what the screen looks like → `design-uiux`.
- Web pages → `frontend-web-engineering` (and `transitions-dev` for catalogued web transitions).
- Data, routing, native modules, tests with no design source → `frontend-mobile-engineering`.
- Motion feel the design does not specify → ask the owner; once they specify it,
  `animate-expo` builds it and this skill verifies the result.
- Independent verdict on finished UI → `auditor`.
- Disk full during the loop → [`dev-disk-hygiene`](../dev-disk-hygiene/SKILL.md).

## Workflow

### 1. Reference index (nothing is built before this exists)

Collect every source of truth for the screens in scope: the artifact's images
or pages, prototypes, Figma exports, the repo's design docs and motion tokens,
and decisions already made in the session. Get images onto disk in a local
`design/ref/` folder: for a claude.ai artifact use the artifact file-read tool
(`read_file` on each image path, or `read_artifact` for a page), otherwise a
browser screenshot or the tool's export. A link is not a reference. If images
cannot be obtained, G1 is `FAIL`: ask the owner, never build from memory.

One row per screen: `screen | image path | state shown | notes`.

Scope is the whole flow the artifact shows, not the part that is easy to
build. List every screen in the artifact's flow (read the page, not just the
first images), mark each `built`, `reuse as is` (the artifact labels it as the
owner's existing screen) or `not built`, and report that coverage to the owner
at the start and at hand-over. Declaring a flow done while screens are
`not built`, or comparing only the screens you built, is the failure.

A row is `BLOCKED` (needs the owner) when it has no image, when two references
disagree (one shows chrome, another does not), or when the design conflicts with
a repo rule (a banned easing, icon or primitive; repo rules such as the
project CLAUDE.md may outrank the artifact). Ask; do not pick. In a headless or
delegated run that cannot ask, stop that screen and hand it over as `BLOCKED`.

### 2. Measured spec per screen (before code)

Set the target device (default iPhone 390x844 pt). Reference scale = reference
pixel width ÷ 390. Open each image and write numbers in points for: background,
progress/back chrome, every element's x/y/width/height, corner radii, font size,
weight and face, colour (sample the hex from the capture with a script, for
example Pillow `getpixel`), exact copy, and each state shown (selected,
disabled, empty, loading, error). Photos and user data in a reference are
excluded from comparison; say so.

Derive font size from a string's rendered width in your capture vs the
reference (ratio method). A correct size constant can still render narrower when
the wrong font face or optical size is chosen; compare widths, not constants.

### 3. Motion and state inventory (before code)

Table, one row per moment: `screen | moment | source | primitive/token | rung`.
Enumerate for every screen: entrance (first arrival and back), exit or handover
(including an object that persists across screens, which stays one component
that animates), press/release of each control, selection change, disabled to
enabled, error and recovery, loading to content, items arriving or leaving,
values the user scrubs, and keyboard open/close shifting layout.

Sources, in order: the artifact for that exact moment; the repo's design and
motion docs (tokens, primitives, forbidden patterns); decisions already made in
the session; an existing shipped screen solving the same moment (reuse its
primitive). A row with no source, or whose source breaks a repo rule, is
`BLOCKED` and goes to the owner; never invent a motion and never leave a state
change instant because nobody specified it. Use the project's tokens, never new
duration literals.

### 4. Build in slices; the lead keeps the loop

Per slice: edit, run the project's static checks. If delegating, the brief holds
the reference image paths and the measured spec and motion rows verbatim; a
prose summary is not a brief. The lead (not the delegate) runs step 5 and does
not accept a delegate's "done". Keep stable test ids; when an interaction
changes (a step now auto-advances), update every automation flow that used the
old control.

Assets: the design shows only screenshots, so a loose asset (a bowl, an icon) is
not in it. Look in the repo first. If nothing matches, generate a raster in the
design's art style (an image model, then cut out the background) and say so in
the deviations file. Never draw it as SVG or code, and never ship an approximation
as final. Owner decisions that differ from an image go in one deviations file
that the render loop applies before measuring.

Replace, then delete: when a screen replaces an older one, delete the old
screen, route, step, constants, strings and tests in the same slice, and sweep
for orphans (reachable only from the old flow, or only from tests) before the
PR. A screen the design does not show must not stay reachable, including through
fallback branches such as "not sure".

### 5. Render loop until the sheet is clean

1. Build the real app (a release-style build when the project has one) and
   drive it to every state in the spec with the project's automation. Capture
   with the keyboard open where the design shows input.
2. Build a sheet with a script: reference on top, render below, both resized to
   the same width, one column per screen. Read the images.
3. Record each difference as a finding `F-fidelity-<n>` with severity and the
   measured numbers (for example "bubble text 219 pt wide, reference 242 pt").
   Tolerance: geometry within 1 pt, colour exact hex within sampling noise,
   copy an exact string, text width within 2 percent. Anything beyond is a
   finding; "close enough" is not a verdict.
4. Fix, rebuild, recapture. Repeat. Stop only when no finding remains or each
   leftover is an owner-approved exception or `BLOCKED`.

Never describe a screen you did not capture; read the images, do not infer from
code.

### 6. Motion proof

Record the running app (iOS simulator: `xcrun simctl io <udid> recordVideo
out.mp4`), extract frames around each transition (at least start, mid and end),
and mark each inventory row `interactive` (seen) or `declared`. Rows not run are
`NOT_RUN`. State the platforms run; Android or large text not run is `NOT_RUN`.

### 7. Hygiene around the loop

Builds fill disks. Run `dev-disk-hygiene` at the start and end of the loop and
at once on a no-space error.

### 8. Gate, then hand over

Do not open the PR, queue a store build, or say "done" while any gate is
`FAIL`, `BLOCKED` or `NOT_RUN` unless the owner accepted it. If a store build is
already queued with a known mismatch, propose cancelling it and wait for the
owner; do not cancel on your own.

## Gates

| Gate | Passes when | Known failing input |
| --- | --- | --- |
| G1 Reference index | Every screen in the artifact flow has a local image, a state and a coverage mark (built, reuse as is, not built) | A flow of 35 screens where only 8 were indexed |
| G2 Measured spec | Every element has numbers in pt | "Matches the design" with no values |
| G3 Rendered sheet | Each screen has reference-above, render-below | Only an e2e pass |
| G4 No findings | Empty, or each is an owner-approved exception, at the tolerance above | A 2 pt offset called "within tolerance" |
| G5 Motion seen | Every row `interactive`; unseen rows are listed `NOT_RUN` and block "done" unless the owner accepts | A row ticked from code review |
| G7 Flow walked | `flow-walk-verify` matrix is complete: every path, step, back and swipe-back observed on a running build | Per-screen matches with a dead-end back |
| G6 No guessing | Every ambiguity or repo-rule conflict went to the owner | Choosing between two conflicting references |

Row, chip and option states have one recipe: pressed is the row highlight,
selected is a deeper fill plus a mark, and the label keeps its weight, size and
colour (no bold, no blue, no border). Capture default, pressed and selected for
every such control and compare them to the artifact; the project's design docs own
the exact tokens.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| Owner says it looks nothing like the design | Flow tested, appearance never compared | Steps 2 and 5; e2e is not G3 |
| Text narrower than the reference at the same size | Wrong optical face or tracking | Compare rendered widths; switch face |
| Primary action hidden behind the keyboard | Layout checked with keyboard closed | Capture the keyboard-open state |
| Delegated build drifts from the design | Brief was a summary | Re-brief with image paths and spec rows |
| Automation fails after a UI change | A step now auto-advances | Update every flow that tapped the old control |
| Screens animate differently from the design system | Inventory skipped | Do step 3 and observe each row |
| Design shows a pattern the repo bans | Artifact outranked or ignored repo rule | `BLOCKED`, ask the owner |
| Old screens still appear in the new flow | Replaced screens were left reachable, or a fallback branch still plays them | Reachability sweep against the design flow; delete the rest |
| An asset was drawn as SVG | No cut-out existed in the design | Generate a raster in the art style, cut it out, record it |
| A delegate CLI got a literal `$(cat ...)` or swallowed its prompt | Nested quoting; a multi-value flag consumed the prompt | Pass the prompt from a file by stdin or one `$(cat file)` and check the log's first lines |
| No space left mid-loop | Build caches filled the disk | Run `dev-disk-hygiene` |

## Hand-over

```text
SCREENS: <built / in scope>
REFERENCE: <index path>
SHEETS: <paths, one per screen>
FINDINGS: <F-fidelity-n open, with numbers, or none>
BLOCKED: <questions sent to the owner>
MOTION: <rows interactive / declared / NOT_RUN>
GATES: G1..G6 PASS | FAIL | BLOCKED | NOT_RUN
NOT_VERIFIED: <platforms, text scale, locales not run>
```

## Changing this skill

Start from an owner correction, add the case to
[the regression set](evals/design-fidelity-build-regression.md), then change the
rule it points at.
