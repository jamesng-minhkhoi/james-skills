---
name: report-deck
description: Build a progress or report slide deck that shows stakeholders work already done, with real evidence: charts from the data, real screenshots, every slide readable with zero context. Use for "make a presentation/report deck of this work", "progress update slides for the team", or fixing a deck called wall-of-text, slop, boxy, messy, unbelievable, ugly, wrong chart types, no examples, or not "McKinsey style". Not for social carousels (→ social-carousel), .pptx (→ pptx), Google Slides (→ google-workspace), or video (→ product-video).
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

Use it for a presentation, report deck or progress update about work already
done, and again when a deck draws complaints ("too much text", "AI slop",
"don't box stuff", "too deep per case", "write it like McKinsey"). Each also runs step 8.

Requests this skill does not own:

| Request | Owner |
| --- | --- |
| Instagram, TikTok or LinkedIn photo carousel | `social-carousel` |
| A `.pptx` or `.potx` file | `pptx` |
| Google Slides | `google-workspace` |
| A written report, or a "report" with no format named | `make-report` with evidence, `docs` for prose |
| A post-launch metric readout, or a judgement on a shipped feature | `product-discovery` |
| One standalone chart or diagram | `diagram-design` |
| A promo or walkthrough video | `product-video` |

Pitch and decision decks have no owner: name the gap in the hand-over.

## The audience rule

Write for someone who has never heard of the project and lands on any slide
at random. Each content slide carries three things so it stands on its own:

1. **Kick**: a small pill naming the part and the topic, for example
   "02 · App Store · Brazil".
2. **Headline**: an action title, one sentence stating the finding with its
   number, and a grey second line with the "so what". Never a teaser or a
   bare label.
3. **Foot**: "Source: who, what, date", plus "Note:" for definitions, for
   every number on the slide.

Wording and structure follow [consulting style](references/consulting-style.md);
the look follows [visual style](references/visual-style.md).

Put explanations in the speaker notes (`<aside>`), not on the slide.

## Workflow

### 1. Open or create the deck

When there is an existing deck to edit, or a reference deck to match:

1. Call `list_files`, then `read_file` on `project/deck.json`,
   `project/deck.css` and two slides.
2. Note the classes to reuse: part divider, screenshot, highlight box,
   big number, bar animation.
3. Open [Slides artifact mechanics](references/slides-artifact-mechanics.md)
   now.

When there is no deck and no reference: call the artifacts `guide` tool with
intent `slides`, create the deck with `create_from_type` from the type it
names, follow that type's SKILL.md, and open the mechanics reference above.

Output: the deck's slug, plus the classes to reuse (or "none").

### 2. List every claim

Before you write any slide, make a table with the columns
`claim | number | source | capture file | date`. Every number the deck will
show gets a row.

- A number with no source either comes out, or its slide says plainly that
  the source is missing and the number stays `unverified`.
- Never invent a metric. No impact number yet: show the baseline and the
  date it will be measured.
- Check each number against a second place (console, data file, summary
  slide). Slides that contradict each other are the most common defect.

Save the table under `evidence/`, a folder next to the deck sources in the
working scratch directory.

### 3. Set the scope: what was done

The default order:

1. Cover, whose title is the governing thought (an assertion, not a topic).
2. Summary: answer first, with situation and complication in one line and
   three to five MECE points as a numbered list (line, big number, proving
   slides), not cards.
3. What changed, shown as up to four before→after pairs.
4. Why these choices: the problem and the reasoning, shown before any results.
5. What we did, with proof: before→after pairs and screenshots.
6. Current status, with screenshots from the console.
7. How we'll know it worked. This section always has three parts:
   - **Baseline.** Today's numbers for each channel the work targets (store
     search rank, impressions, downloads, web position), each from a dated
     capture. A zero from a script also needs a positive control: the same
     check where the result is known to be non-zero.
   - **Peer comparison.** Where we stand against similar apps or rivals,
     such as the store's own benchmarks or competitors' rating counts.
   - **Dated goals.** One item per goal on a hairline, one per click: date,
     a short label, a small drawn picture of today vs goal (dots on a track)
     and "today → goal" underneath. Never a text timeline. The
     reason for each goal goes in the speaker notes. Label goals as our
     own targets, never forecasts.

Long decks get a part divider with an agenda between these sections.

**A research deck, or any deck over 15 slides, ends on a do / don't section**
that turns every finding into an action ([consulting style](references/consulting-style.md) rule 6).

**Left out by default:** to-dos, asks, open decisions and known product gaps,
even when true; they go in the chat reply. The "when we measure" slide stays.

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

- Re-run the query just before capture; if they disagree, change the slide.
- Crop out the deck owner's names, emails, accounts and organization, and
  shell prompts (`user@host`). Blur private people. A brand or creator
  promoting their own work (a business bio, or the post sells their own
  product; a verified badge alone is not enough) may stay. A deck travels further than the chat it was made in.
- Save every capture in `evidence/` and log it in the claim table.
- For the browser recipe, placing highlight boxes and blurring, open
  [evidence capture](references/evidence-capture.md).
- If a capture comes out black, or the screen cannot be recorded, the
  Evidence gate is `BLOCKED`. Ask the user to fix the permission. Never fall
  back to a mock.

Charts we draw need a foot naming their source. Generated illustrations
belong only on the cover and part dividers, never as evidence.

### 5. Write each slide

- **Look.** Open [visual style](references/visual-style.md). Its table says
  when the reception.sh look applies, how to load its fonts in `deck.json`,
  and how to merge it into an existing deck without losing classes.
- **Exhibits.** Label each chart "Exhibit N · measure, unit, cut", colour only
  the mark the title quotes (a chart keyed by verdict is exempt), and label
  marks directly. Pick the form with [chart forms](references/chart-forms.md):
  heat maps for group splits, flow charts for a method or unmeasured funnel,
  bars for a ranking or measured funnel, lines for steps, waffles for rates.
- **One visual per slide** carries the point: a chart, a screenshot with
  highlight boxes, or a before→after pair. **In a research deck every chart
  claim gets real examples** on the same slide or the next: a crop that fits
  the claim and one that goes against it, from different units, each
  captioned with its number against the baseline; the foot says how they
  were picked. A format's crop counts as its "for" example. Another model (e.g. `agy`) may draw charts when the user asks:
  send aggregate numbers only and check every plotted number.
- **Patterns, not cases** (research decks). A finding is shown as a pattern:
  units it held in / units tested, plus the interval the research step
  computed. One case slide at most, only for a case the user named. A method
  slide shows how the sample was drawn; if it holds only hand-picked units,
  send it back to the research step (`content-analytics`) for a random draw.
- **No boxes.** Separate items with whitespace and a hairline rule. At most
  one tinted callout in the whole deck; never a row of cards or tiles.
- **A format gets a picture**: a real crop per format ("top post" if best);
  the foot gives n, accounts, labeller, check (or `inferred`), and bias.
- **One meaning for ×.** If × means lift against a baseline, show reach as
  counts ("901K views from 879 followers"), never as another ×.
- **No wall of text.** Labels ≤ six words; a body ≤ one line; no paragraphs.
- **Gloss every foreign word** with its English meaning beside it.
- **Highlight what is quoted.** Every figure the headline or a side note
  quotes gets a highlight box on the capture. Each box is its own fragment.
  The boxes appear in the order the speaker talks about them, and each box's
  caption shares its `data-fragment-index`.
- **Motion:** marks build in, staggered with `--i`; further points are click fragments.
- **Part dividers:** part number, title, one question, agenda strip.
- **The minimum font size is 24px** on the 1920×1080 canvas, labels included.

### 6. Headline and copy pass

Apply [consulting style](references/consulting-style.md). Read only the
headlines, in order. Together they must tell the story without
the slides. Reject any headline that:

- teases or labels instead of stating, for example "Four things left, all
  small.", "Round 2 at a glance" or "The results";
- uses internal jargon the reader never learned, such as process names,
  codenames, "gate", "scoreboard" or "round 2";
- claims more than the capture shows ("live" means live in the capture);
- has no number when the slide has one, or wraps to three lines.

Strip chatty asides, notes to the user, test jargon and undefined labels. Run
`scripts/deck-copy-lint.py <project dir>` (with a do / don't section: add
`--takeaways <its first slide id>`) and fix every line it prints.

### 7. Upload and render-check every slide

Use the Claude in Chrome tools.

1. **Layout.** Open each slide at `#slide-N`, `zoom` into it, fix overflow,
   overlap or clipped text, and check again.
2. **Click steps.** The editor and `#slide-N` jumps show every fragment at
   once. Start present mode (toolbar play), press `ArrowRight` once per step
   with a screenshot after each, and confirm one item per click, in order.
3. **Highlights.** Confirm each highlight box sits on the line it quotes.

Never show the user a slide you have not rendered.

### 8. Turn a correction into a rule

When the user corrects how decks are made (look, structure, evidence, copy),
the fix goes into this skill as well as the deck, in the same turn. A one-off
fact fix ("it's 24, not 23") only fixes the deck and the claim table. Product
facts never enter this skill.

1. Restate the correction as one rule: "Do X, never Y, because Z."
2. Add a case to [the regression cases](evals/report-deck-regression.md):
   the user's words as the prompt, plus a `Must have` and a `Must not have`.
3. Change the rule the case points at: a step, a gate row, a failure-mode
   row, or the reference that taught the wrong habit.
4. From the skills library root, run `scripts/lint-skills.sh` (failures in
   other skills are reported, not fixed) and hand the diff to
   `skill-reviewer`; then rebuild and re-render the deck.
5. Tell the user which rule changed, in one line. Commit only when asked.

## Gates

| Gate | Passes when | Known failing input |
| --- | --- | --- |
| Evidence | Every slide with a number shows a real capture, or a chart drawn from the data file with each number checked; in a research deck, every chart claim has example crops (one for, one against) on it or the next slide; in a research deck, findings state units held / tested, a method slide shows the sample draw, and in a `content-analytics` deck every result carries its Proven / Probable / Unproven tag, with a slide after the method stating each check in plain words; every format a result names is first shown on a real post with its defining part highlighted | A drawn phone mock labelled "App Store suggestions"; a table of post formats with no crops; a result slide with no strength tag; "Thread" or "maker story" named with no example post; a topics chart with no example posts; five slides each on one account |
| Scope | No to-do, ask, decision or product-gap slide; if the user asked for one, exactly one labelled closing slide | An unrequested slide titled "4 problems only an app change can fix" |
| Text | No body longer than one line; labels of six words or fewer; at most one tinted callout in the deck, no card or tile rows | Four cards, each with a three-line paragraph; a cover stat-card row |
| Headline | Every headline states what happened, in plain words | "Four things left, all small." |
| Standalone | Every content slide has a kick, a headline and a foot; foreign words are glossed | Chinese text with no English meaning |
| Consistency | The same quantity shows the same value on every slide | "1 → 23" on one slide and "2 → 24" on another |
| Style | The blocking checks in visual-style pass: weights 400/500, faces declared and rendered, white slides, no undefined `var(--…)` but `--i`, one accent data item (verdict-keyed charts exempt, see chart forms); each chart's form matches its named row in chart forms, or the speaker note names the question and form when no row fits | Space Grotesk on a cream slide; a 9-segment stacked bar for a group split |
| Copy | Every content title is an action title, with its number when the slide has one (cover and part dividers exempt); a summary slide follows the cover; a research deck has a divider per question in the summary's order, breakdown before analysis, and a closing practice menu; over 15 slides, the deck ends on a do / don't section covering every finding; × means one thing; an Unproven result is never a recommendation in a title, only a test; no invented labels left undefined, no test jargon (p, sign test), and no working notes on a slide or in its notes ("Backup", "If asked", "You asked"): the deck goes to the user's team; `scripts/deck-copy-lint.py` exits 0, with `--takeaways` when the deck has a do / don't section | A topic title such as "Market overview"; "1,000×" views per follower beside lift ×; findings with no question they answer; a kicker "Backup · If asked … Likely volume Hint spacing" |
| Render | No overflow at 1920×1080; in present mode, fragments reveal one per click | A highlight box on the wrong line; text running under the foot |
| Privacy | None of the deck owner's names or accounts and no shell prompt in any capture; private people's handles and children's faces and full names blurred, and the foot says what was blurred; brands and creators promoting their own work may stay | A capture ending in `name@Machine ~ %`; a parent's handle visible in a post crop |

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
| "I hate the font and color" | A look invented per deck | Restyle with [visual style](references/visual-style.md) (merge steps); keep the content |
| "Copywriting slop" | Topic titles, chatty asides, no answer up front | Apply [consulting style](references/consulting-style.md): summary slide, action titles, Source/Note feet |
| A slide disagrees with its source | It was written from memory | Re-query, then rebuild the slide from the capture |
| "Bad", "too boxy", "too deep per case", "biased" | Case slides and card grids stand in for analysis; one test behind each claim | Send the sample back to `content-analytics` for a random draw and its step 7 checks; rebuild each finding as a pattern chart with crops and its strength tag; drop card fills; run step 8 |
| "Needs examples, not plain claims"; "stop overusing bar charts" | Charts stand alone; one chart form used for every question | In a research deck add a for / against crop pair per chart claim; redraw each chart in the form [chart forms](references/chart-forms.md) names; run step 8 |
| "Too much info, people can't follow" | Findings, method and advice run in one long line, in analyst words | Close with the do / don't section (step 3) and leave the finding slides in their order; run the copy check with `--takeaways` |
| "We missed what formats people use" | Posts were sorted by topic only | Get the format analysis first (`content-analytics`): each post's picture format and hook, each format compared with the same account's other posts. Then give each format a slide with a crop |

## Hand-over

Return this block:

```text
DECK: <title> · <link> · updated (never "published" for a private artifact)
VERDICT: READY | READY_WITH_CONDITIONS | NOT_READY | UNKNOWN
SLIDES: <count> · removed: <ids and why>
EVIDENCE: <claims with capture>/<claims total> · unverified: <claims without capture, or none>
GATES: Evidence <v> · Scope <v> · Text <v> · Headline <v> · Standalone <v> · Consistency <v> · Style <v> · Copy <v> · Render <v> · Privacy <v>
PROOF: rendered (layout viewed: <slides>) · interactive (present-mode clicked: <slides>) · NOT_RUN: <slides>
LEFT FOR CHAT: <to-dos, asks, decisions kept out of the deck>
ROUTING GAP: <pitch or decision deck requested, or none>
```

Sharing the deck, or posting it anywhere, needs the user's explicit yes in the
current conversation.

## Changing this skill

Start from a real complaint about a deck and follow step 8.
