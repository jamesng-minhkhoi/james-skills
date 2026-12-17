---
name: report-deck
description: Build a progress or report slide deck that shows stakeholders work already done, with real evidence — before→after numbers, real screenshots with highlight boxes, click-by-click reveals, every slide readable with zero context. Use for "make a presentation/report deck of this work", "progress update slides for the team", or fixing a deck called wall-of-text, AI slop, unbelievable, or hard to follow. Not for social carousels (→ social-carousel), .pptx (→ pptx), Google Slides (→ google-workspace), or video (→ product-video).
---

# Report Deck

This skill turns finished work into a slide deck that a reader with no context
can skim and believe. It produces a Slides artifact with one `<section>` per
slide. Every number on a slide has a real capture of its source, and every
slide is checked by rendering it.

Shared vocabulary: [ontology](../_shared/ontology.md). A slide that shows a
real capture is evidence at the `rendered` rung. A number with no capture
stays `unverified`.

## When to use / when NOT

Use this skill when someone asks for a presentation, report deck, progress
update or "slides like last time" about work that has already been done. Use
it again when a deck draws complaints like "too much text", "AI slop",
"nobody cares", "make it believable" or "guide people visually".

Requests this skill does not own:

| Request | Owner |
| --- | --- |
| Instagram, TikTok or LinkedIn photo carousel | `social-carousel` |
| A `.pptx` or `.potx` file | `pptx` |
| Google Slides | `google-workspace` |
| A written report or document, not slides | `docs` |
| A post-launch metric readout, or a judgement on a shipped feature | `product-discovery` |
| One standalone chart or diagram | `diagram-design` |
| A promo or walkthrough video | `product-video` |

Pitch decks, and decks that ask for a decision about future work, have no
owner in this library. Name that as a routing gap in the hand-over rather
than stretching this skill to cover it.

## The audience rule

Write for someone who has never heard of the project and lands on any slide
at random. Each content slide carries three things so it stands on its own:

1. **Kick**: a small caps label naming the part and the topic, for example
   "App Store · Brazil".
2. **Headline**: one plain sentence saying what happened or what the slide
   shows. Never a teaser or a bare label.
3. **Foot**: one line giving the source and date of every number on the
   slide.

Put explanations in the speaker notes (`<aside>`), not on the slide.

## Workflow

### 1. Open or create the deck

When there is an existing deck to edit, or a reference deck to match:

1. Call `list_files`, then `read_file` on `project/deck.json`,
   `project/deck.css` and two slides.
2. Note the classes to reuse: part divider, screenshot frame, highlight box,
   big number, bar animation.
3. Open [Slides artifact mechanics](references/slides-artifact-mechanics.md)
   now.

When there is no deck and no reference:

1. Call the artifacts `guide` tool with intent `slides`.
2. Create the deck with `create_from_type`, using the type that `guide` names.
3. Follow that type's own SKILL.md.
4. Open [Slides artifact mechanics](references/slides-artifact-mechanics.md)
   before you write the first slide.

Output: the deck's slug, plus the classes to reuse (or "none").

### 2. List every claim

Before you write any slide, make a table with the columns
`claim | number | source | capture file | date`. Every number the deck will
show gets a row.

- A number with no source either comes out, or its slide says plainly that
  the source is missing and the number stays `unverified`.
- Never invent a volume, a rank or a metric. If an impact number does not
  exist yet, show the baseline and the date it will be measured.
- Check each number against a second place, such as the console, the data
  file or the summary slide. Slides that contradict each other are the most
  common defect.

Save the table under `evidence/`, a folder next to the deck sources in the
working scratch directory.

### 3. Set the scope: what was done

The default order:

1. Cover.
2. What changed, shown as up to four before→after tiles.
3. Why these choices: the problem and the reasoning, shown before any results.
4. What we did, with proof: before→after pairs and screenshots.
5. Current status, with screenshots from the console.
6. How we'll know it worked. This section always has three parts:
   - **Baseline.** Today's numbers for each channel the work targets (store
     search rank, impressions, downloads, web position), each from a dated
     capture. A zero from a script also needs a positive control: the same
     check where the result is known to be non-zero.
   - **Peer comparison.** Where we stand against similar apps or rivals,
     such as the store's own benchmarks or competitors' rating counts.
   - **Dated goals.** One card per goal, revealed one per click: date,
     a short label, a small drawn picture of today vs goal (bars, dots,
     blocks) and "today → goal" underneath. Never a text timeline. The
     reason for each goal goes in the speaker notes. Label goals as our
     own targets, never forecasts.

Long decks get a part divider with an agenda between these sections.

**Left out by default:** to-dos, asks, decisions still to make, "what we need
from you", and known product gaps or app limitations, even when they are
true. Put those in the chat reply instead. The "when we measure" slide stays,
because it says how the finished work will be judged.

**If the user explicitly asks** for asks, gaps or to-dos in the deck, add
exactly one clearly labelled closing slide (for example "Open items") and
nothing more. Tell the user this breaks the default.

Output: the ordered slide list, one line per slide with its headline.

### 4. Capture the evidence

Every slide with a number shows a **real capture of where that number came
from**. Never stand in a drawn mock: no fake phone, search result or console
panel. Mocks drift from the truth, and readers stop believing the deck.

| Source | Capture |
| --- | --- |
| A console or dashboard (store console, search console, analytics) | A page screenshot, filtered to the same date range and dimension as the claim |
| An API, a script or a saved data file | The same fact on a public web page in the browser (e.g. the store's own search page), or a chart we draw from the data. Never a Terminal capture: the audience reads it as "a nerd thing" |
| A code or text change | The real diff (the PR's files view or `git diff`), or before and after screenshots |
| A third-party report | A screenshot of the report page with the figure visible |

- Re-run the query just before you capture it. If the capture and the slide
  disagree, change the slide.
- Crop out personal names, emails, account and organization names, and shell
  prompts (`user@host`). A deck travels further than the chat it was made in.
- Save every capture in `evidence/` and log it in the claim table.
- For the browser recipe and for placing highlight boxes, open
  [evidence capture](references/evidence-capture.md).
- If a capture comes out black, or the screen cannot be recorded, the
  Evidence gate is `BLOCKED`. Ask the user to fix the permission. Never fall
  back to a mock.

Prefer charts we draw ourselves over library defaults. Each one still needs a
foot naming its source, and its data must appear in a capture somewhere in the
deck. Generated illustrations belong only on the cover and part dividers,
never as evidence.

### 5. Write each slide

- **One visual per slide** carries the point: a screenshot with highlight
  boxes, a before→after pair, a bar chart we drew, or big-number tiles.
- **No wall-of-text cards.** Labels are six words or fewer, and a body is at
  most one line. Use chips, tiles and before→after pairs instead of
  paragraphs.
- **Gloss every foreign word** with its English meaning beside it.
- **Highlight what is quoted.** Every figure the headline or a side note
  quotes gets a highlight box on the capture. Each box is its own fragment.
  The boxes appear in the order the speaker talks about them, and each box's
  caption shares its `data-fragment-index`.
- **Use motion to guide the eye.**
  - Bars and tiles build in on arrival, staggered with `--i`.
  - Each further point is a click fragment, revealed in reading order.
- **Part dividers** show the part number, a title, one question, and an agenda
  strip with the current part lit.
- **The minimum font size is 24px** on the 1920×1080 canvas. This includes
  labels.

### 6. Headline and copy pass

Read only the headlines, in order. Together they must tell the story without
the slides. Reject any headline that:

- teases or labels instead of stating, for example "Four things left, all
  small.", "Round 2 at a glance" or "The results";
- uses internal jargon the reader never learned, such as process names,
  codenames, "gate", "scoreboard" or "round 2";
- claims more than the capture shows. "Live" means live in the capture, not
  merely submitted.

### 7. Upload and render-check every slide

Use the Claude in Chrome tools.

1. **Layout.** For each slide, navigate to the artifact URL with `#slide-N`,
   wait for it to load, and `zoom` into the slide area. Fix any overflow,
   overlap or clipped text, then check again.
2. **Click steps.** The editor view and `#slide-N` jumps show every fragment
   at once, so they prove nothing about click steps. Instead:
   1. Press the play button in the deck toolbar to start present mode.
   2. Press `ArrowRight` once per step, taking a screenshot after each press.
   3. Confirm that each item appears on its own click, in the right order.
3. **Highlights.** Confirm each highlight box sits on the line it quotes.

Never show the user a slide you have not rendered.

## Gates

| Gate | Passes when | Known failing input |
| --- | --- | --- |
| Evidence | Every slide with a number shows a real capture, or a chart we drew whose data is captured elsewhere in the deck | A drawn phone mock labelled "App Store suggestions" |
| Scope | No to-do, ask, decision or product-gap slide; if the user asked for one, exactly one labelled closing slide | An unrequested slide titled "4 problems only an app change can fix" |
| Text | No card body longer than one line; labels of six words or fewer | Four cards, each with a three-line paragraph |
| Headline | Every headline states what happened, in plain words | "Four things left, all small." |
| Standalone | Every content slide has a kick, a headline and a foot; foreign words are glossed | Chinese text with no English meaning |
| Consistency | The same quantity shows the same value on every slide | "1 → 23" on one slide and "2 → 24" on another |
| Render | No overflow at 1920×1080; in present mode, fragments reveal one per click | A highlight box on the wrong line; text running under the foot |
| Privacy | No personal or account names and no shell prompt in any capture | A capture ending in `name@Machine ~ %` |

A gate that was not checked is `NOT_RUN`, never `PASS`. A gate that cannot be
checked because a permission is missing is `BLOCKED`.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| "Wall of text", "nobody reads this" | Cards carry the explanation | Move it to `<aside>`; keep labels to six words or fewer, with one visual |
| "AI slop", "nobody has context" | Teaser headlines and internal jargon | Rewrite each headline as the plain sentence a newcomer needs |
| "Not believable", "made up" | A mock or a bare number stands in for the source | Capture the real source (step 4) and highlight the figure |
| "Nobody cares about this" on a gap or to-do slide | The slide covers future work or product gaps, not the work done | Delete that slide and move the item to the chat reply; keep the "when we measure" slide |
| A new CSS rule restyles old slides | The class name already existed | `grep` `deck.css` before adding a class, and prefix it per slide |
| The cover image is missing | A CSS `url(/_blob/…)` background did not load | Use an `<img>` element instead |
| The upload is rejected with a conflict | The page saved a version of its own | Re-read the live version and retry; warn that the user's page edits may need re-applying |
| Fragments look always on | Checked in the editor, or via a `#slide-N` jump | Re-check in present mode with `ArrowRight` |
| A slide disagrees with its source | It was written from memory | Re-query, then rebuild the slide from the capture |

## Hand-over

Return this block:

```text
DECK: <title> · <link> · updated (never "published" for a private artifact)
VERDICT: READY | READY_WITH_CONDITIONS | NOT_READY | UNKNOWN
SLIDES: <count> · removed: <ids and why>
EVIDENCE: <claims with capture>/<claims total> · unverified: <claims without capture, or none>
GATES: Evidence <v> · Scope <v> · Text <v> · Headline <v> · Standalone <v> · Consistency <v> · Render <v> · Privacy <v>
PROOF: rendered (layout viewed: <slides>) · interactive (present-mode clicked: <slides>) · NOT_RUN: <slides>
LEFT FOR CHAT: <to-dos, asks, decisions kept out of the deck>
ROUTING GAP: <pitch or decision deck requested, or none>
```

Sharing the deck, or posting it anywhere, needs the user's explicit yes in the
current conversation.

## Changing this skill

Start from a real complaint about a deck. Add it as a case in
[the regression cases](evals/report-deck-regression.md), then change the rule
the case points at. Facts about a specific product belong in that product's
repo, not in this skill.
