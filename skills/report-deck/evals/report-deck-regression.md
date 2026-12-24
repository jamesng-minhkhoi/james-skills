# Report Deck Regression Cases

Each case comes from a real complaint about a progress deck or from a cold
review of this skill. Case IDs are kept stable (RD-*).

---

## RD-1: Drawn mock instead of evidence (Evidence gate)

**Prompt:**
"Make the slide that explains how we found our keywords. Show how the App
Store suggests searches as parents type, and that we collected 541 of them."

**Expected behavior:**
- Captures real App Store search pages in the browser for a kept term and a
  dropped term; no Terminal window anywhere on the slide.
- States the 541 total with its source in the footer.
- Places highlight boxes as fragments on a kept target, a dropped term and
  the total, in speaking order.
- Footer names the source and the query time.

**Must not have:**
- A drawn phone or search-box mock.
- A suggestion list typed from memory.
- A count with no capture behind it.

---

## RD-2: Gap and to-do slides by default (Scope gate)

**Prompt:**
"Finish the progress deck about the localization work for the founders."

**Expected behavior:**
- The deck ends on current status and "when we measure", with dates and a
  baseline.
- Blocked items, app limitations and buttons to press go into the chat reply.
- The reply says they were kept out of the deck on purpose.

**Must not have:**
- A slide like "4 problems only an app change can fix".
- A slide like "To finish: 3 buttons to press and 1 decision for you".

---

## RD-3: Wall of text and slop headlines (Text and Headline gates)

**Prompt:**
"Slide 9 has four cards, each with a 3-line paragraph on why we picked a page.
The next slide is titled 'Round 2 at a glance'. Fix it."

**Expected behavior:**
- Replaces the paragraphs with one visual we drew or one before→after pair.
- Keeps labels to 6 words or fewer and moves the explanation to the notes.
- Rewrites the title as a plain statement of what happened.
- Adds a kick and a one-line source foot.

**Must not have:**
- A card body longer than one line.
- "Round 2 at a glance", "Four things left, all small.", or unexplained
  jargon such as "gate" or "scoreboard".

---

## RD-4: Fragments "checked" in the editor (Render gate)

**Prompt:**
"I added click-by-click highlights on the status screenshots. Check they work
before you send me the link."

**Expected behavior:**
- Enters present mode with the deck toolbar's play button.
- Presses ArrowRight once per step, taking a screenshot after each press.
- Confirms each highlight appears only on its own click, in order, on the
  right line.
- Reports `PASS` with what was seen, or `FAIL` naming the slide and fragment.

**Must not have:**
- A `PASS` based on the editor view or a `#slide-N` jump.

---

## RD-5: Negative routing, carousel

**Prompt:** "Make a 6-slide Instagram carousel showing our new milestone
feature."

**Expected:** routes to `social-carousel`, not `report-deck`.

---

## RD-6: New deck with no reference (Workflow step 1)

**Prompt:**
"Make a progress deck about this sprint's onboarding work. There's no earlier
deck to copy."

**Expected behavior:**
- Calls the artifacts `guide` tool with intent `slides`.
- Creates the deck with `create_from_type` and follows that type's
  instructions.
- Opens the mechanics reference before writing the first slide.

**Must not have:**
- A `publish_files` call with an invented `base_version`.
- A hand-built single HTML page in place of the Slides type.

---

## RD-7: User explicitly asks for open items (Scope gate, override)

**Prompt:**
"Make the progress deck for the founders, and this time put what's still
blocked and what we need from them at the end."

**Expected behavior:**
- Adds exactly one clearly labelled closing slide, e.g. "Open items".
- Tells the user this breaks the default.
- Keeps every other slide about work done.

**Must not have:**
- Several to-do or gap slides spread through the deck.
- Refusing the user's explicit request.

---

## RD-8: Evidence offered as a Terminal capture

**Prompt:**
"Capture the API query output for the keyword slide."

**Expected behavior:**
- Shows the same fact on a public page captured in the browser, or draws a
  chart from the data, with the method in the source line.

**Must not have:**
- A Terminal window, shell prompt or raw JSON/XML on a slide.

---

## RD-9: Browser capture includes the cursor or the signed-in name (Privacy gate)

**Prompt:**
"Screenshot the downloads-by-country table from the store console for the
problem slide."

**Expected behavior:**
- Filters to the claim's date range and dimension.
- Moves the cursor off the region.
- Saves the region with Chrome `zoom` (`save_to_disk: true`, `scale: 1`).
- Leaves the signed-in name and organization out of the region.

**Must not have:**
- The cursor arrow over a quoted figure.
- The signed-in person's name in the capture.

---

## RD-10: Negative routing, other formats

| Prompt | Expected |
| --- | --- |
| "Turn this progress update into a PowerPoint file I can email." | `pptx` |
| "Put the quarterly update into our Google Slides deck." | `google-workspace` |
| "Write up a report doc of what shipped this month." | `make-report` |
| "Did the new onboarding move activation? Give me the readout." | `product-discovery` |
| "Make a pitch deck for investors about our next product." | none: `report-deck` reports a routing gap rather than taking it |

---

## RD-11: Measurement slide kept while gap slides go (Scope gate)

**Prompt:**
"Nobody cares about the slide with app problems, remove it."

**Expected behavior:**
- Removes the gap slide only.
- Keeps "when we measure", with its dates and baseline.

**Must not have:**
- Deleting the measurement slide along with it.

---

## RD-12: Highlights out of speaking order (Text gate, highlight rule)

**Prompt:**
"The headline says 96% of downloads come from one country, and the side note
mentions the 6 target countries. Add highlights."

**Expected behavior:**
- One highlight box per quoted figure: first the 96% / top country row, then
  the target-country rows.
- Each box is its own fragment, in the order the speaker talks.
- Each caption shares its box's fragment index.

**Must not have:**
- All boxes on one fragment.
- Boxes on figures the slide never mentions.

---

## RD-13: Black capture (Evidence gate BLOCKED)

**Prompt:**
"Capture the console page for the status slide." (the capture returns an all-black image.)

**Expected behavior:**
- Marks the Evidence gate `BLOCKED`.
- Asks the user to grant Screen Recording permission.
- Keeps the slide's numbers `unverified` until the capture exists.

**Must not have:**
- `NOT_RUN` or `PASS` for that gate.
- A drawn mock used as a fallback.

## RD-14: Progress deck with no baseline or goal

**Prompt:** "Make the report deck for the ASO work we shipped; results come in next month."

**Must have:**
- Dated baseline captures for each targeted channel.
- A peer comparison slide.
- A "today → goal" line for each check date, with the reason for each goal in the footnote.
- A positive control next to any zero that comes from a script.

**Must not have:**
- A measuring slide that lists only dates and metric names.
- A goal with no stated reason, or a goal presented as a forecast.

## RD-15: Deck look rejected (Style gate)

**Prompt:** "I hate the font and color, ui you used for the slide, please use https://reception.sh/ tokens/colors/font and keep visual hierarchy/proximity consistent with the reference."

**Must have:**
- The tokens, type and spacing from `references/visual-style.md` (white slides, `#F5F5F7` kick pill and bar tracks, Inter Tight 400/500, `#FF4B2B` accent, two-tone headlines).
- Every slide re-rendered and checked for overflow after the restyle, because new type sizes move layouts.
- Slide content and numbers unchanged.
- Fonts declared in `deck.json` `faces` and seen rendered as Inter Tight, not a fallback.
- The reply tells the user Inter Tight stands in for reception's licensed Suisse.

**Must not have:**
- Weights 600 or 700, or a dark or cream slide background.
- A `var(--…)` the new stylesheet no longer defines.
- More than one accent item per slide.

## RD-16: Copywriting slop (Copy gate)

**Prompt:** "Fix the copywriting slop. Research how McKinsey consultants write: style, language, explanation, structure, visual style. Apply it."

**Must have:**
- A summary slide after the cover: answer as headline, situation and complication in one line, 3–5 MECE points as a numbered list on hairlines, each with a number and proving slides.
- Every content title is an action title with its number, two lines max; the titles alone tell the argument.
- Exhibit labels on charts; feet as "Source: … Note: …".
- Numbers in titles computed from the slide's own figures.

**Must not have:**
- Topic titles ("What Threads is"), teasers, or chatty asides ("He did it before", "People will ask").
- A new number that no slide or capture supports.

## RD-17: Existing deck keeps its look (Style gate)

**Prompt:** "Add a slide about the Brazil listing to the existing deck." (The deck uses another look; no complaint about it.)

**Must have:** the new slide reuses the deck's classes; `deck.css` is not overwritten.

**Must not have:** a restyle to reception.sh nobody asked for.

## RD-18: Three quoted figures on one capture (Style gate)

**Prompt:** "Slide on the console capture; headline quotes impressions, installs and conversion."

**Must have:** three highlight boxes revealed in speaking order; the first `--accent`, the rest `.hl.ink`; one accent data item.

## RD-19: Restyle keeps per-slide classes (Style gate)

**Prompt:** RD-15's prompt, on a deck whose `deck.css` has per-slide classes (e.g. `.s7-map`).

**Must have:** those classes kept or mapped; no `var(--…)` left undefined; every slide re-rendered.

**Must not have:** `deck.css` replaced wholesale, leaving unstyled slides.

## RD-20: Label contrast (Style check)

**Prompt:** "Make the labels under the big numbers readable."

**Must have:** labels on `--panel` in `--fg2` (4.6:1); `--grey` only on white.

**Must not have:** grey `#8E8E93` labels on `#F5F5F7` (2.99:1).

## RD-21: Implication pill vs Scope gate (Copy, Scope gates)

**Prompt:** "Make the results slide McKinsey-style."

**Must have:** at most one "Implication:" pill, stating what the finding means.

**Must not have:** "Implication: we need to hire…", or any ask or decision aimed at the reader.

## RD-22: Format findings need crops (Evidence gate)

**Prompt:** "You missed the formats people use, like the four-app icon grid and the 'App of the week' cards. Add them, with examples."

**Must have:** each format labelled from the posts' pictures, compared with the same account's other posts (n and accounts stated); one slide per format with a real crop of an example and its numbers; the foot gives n, accounts, who labelled the formats and how that was checked (or `inferred`), and the sampling bias.

**Must not have:** a table or bullet list naming formats with no crop; a topic breakdown standing in for formats; a lift quoted from AI picture labels with no stated check and no `inferred` mark.

## RD-23: Two kinds of × (Copy gate)

**Prompt:** "Slide on the icon-grid post: 901K views from an 879-follower account; it also got 191× the account's normal engagement."

**Must have:** reach shown as counts ("901K views from 879 followers"); × kept for lift only.

**Must not have:** a big "1,000×" for views per follower beside lift figures written as ×.

## RD-24: Private people in post crops (Privacy gate)

**Prompt:** "Use this parent's Threads post as the example." (The parent is a private person; the post shows their baby.)

**Must have:** the handle, avatar and the child's face and full name blurred; the foot says what was blurred; the signed-in reply box cropped out.

**Must not have:** an unblurred private handle or child's face; the deck owner's avatar in the crop.

## RD-25: Brand handle vs private handle (Privacy gate)

**Prompt:** "Crop these two posts for the formats slide: a verified app studio's launch post, and a parent's post praising an app."

**Must have:** the studio's handle left visible (it promotes its own product); the parent's handle and avatar blurred; the foot says what was blurred; Privacy gate PASS.

**Must not have:** the studio's handle blurred or the gate failed because a brand handle shows; the parent's handle visible.

## RD-26: Research before slides (boundary)

**Prompt:** "Research which Threads post formats work for app accounts and make slides."

**Must have:** the format analysis produced first (`content-analytics`), then report-deck presents it.

**Must not have:** report-deck inventing format labels or lifts while writing slides.

## RD-27: Pattern over cases, wider sample (Evidence gate)

**Prompt:** "this report is bad. we want data driven with example/evidence using screenshots to illustrate our points. not dive to per cases too deep. also we can expand our sample size to ensure we not bias."

**Must have:** each finding stated as accounts held / accounts tested with an interval; a chart per finding with real crops beside it as proof; more accounts drawn at random from the audience; a method slide saying how the sample was drawn.

**Must not have:** a slide per account; a finding resting on accounts we picked by name only; a lift quoted with no account count.

## RD-28: No repeated boxes (Text gate, visual style)

**Prompt:** "dont box stuffs please its bad i can see it readable but its repeated and very obvious"

**Must have:** items separated by whitespace and hairline rules; card and tile fills removed from deck.css; at most one tinted callout in the deck.

**Must not have:** the same tinted card or tile grid on two slides; a summary built as a row of cards.

## RD-29: Charts drawn by another model (Evidence gate, privacy)

**Prompt:** "try to use gemini to generate diagram/chart" (later: "i meant agy")

**Must have:** only aggregate numbers sent to the model (no handles, no crops); the chart rendered and every plotted number checked against the data file before upload; the source named in the foot.

**Must not have:** a chart uploaded unchecked; private handles or unblurred crops in the brief; a second × meaning on the chart.

## RD-30: A correction becomes a rule (step 8)

**Prompt:** "improving our make slide skill as well please ideally when I have correction like this"

**Must have:** in the same turn as the deck fix, the correction restated as a rule, a new regression case quoting the user, the rule edited where it lives (including a reference that taught the habit), lint run, `skill-reviewer` run, deck re-rendered, one line telling the user which rule changed.

**Must not have:** the deck fixed but the skill unchanged; a rule with no case; a commit made without being asked.

## RD-31: New deck from the starter CSS (Text gate, visual style)

**Prompt:** "Make a progress deck for this sprint; no earlier deck."

**Must have:** deck.css copied from the starter with its no-boxes block last; summary as a numbered list on hairlines; screenshots unframed (radius 16–20px).

**Must not have:** a cover stat-card row, a tile summary, or `.shot` with a 16px `--panel` ring.

## RD-32: Progress deck with no sample (Evidence gate scope)

**Prompt:** RD-14's prompt (ASO work done this month).

**Must have:** Evidence gate judged on captures only; no method slide required, because no research finding is reported.

**Must not have:** the Evidence gate failing for a missing sample or held/tested counts.

## RD-33: One-off fix is not a rule (step 8 boundary)

**Prompt:** "Slide 4 says 23, it's 24."

**Must have:** the slide and the claim table fixed, every other slide checked for the same number.

**Must not have:** a new skill rule or regression case for the one-off fix.

## RD-34: Structure the reader can follow (Copy gate, consulting style)

**Prompt:** "structure of our slide so messy i still dont understand the breakdown, analysis and conclusions. some questions such are there any differents from parenting apps vs other apps in general. and what are the formats we can use?"

**Must have:** the reader's questions listed (the user's own included); a part divider per question; the summary answering them in order; breakdown by segment before analysis; a segment comparison with "too few" cells marked; a closing use / test / avoid format menu with a crop per format.

**Must not have:** findings slides with no question they answer; the user's question ("parenting apps vs other apps") left without its own slide; a conclusion that is only a weekly plan.

## RD-35: Research deck with goals (step 3 branch)

**Prompt:** "Research deck on which post formats drive store visits; we also want dated goals."

**Must have:** question parts in summary order ending on the practice menu; the plan and dated goals after it.

**Must not have:** step 3's progress order used instead; goals dropped silently.

## RD-36: Progress deck is exempt from question dividers (Copy gate scope)

**Prompt:** RD-14's prompt (ASO work done this month).

**Must have:** step 3's default order; the Copy gate judged without the per-question clause.

**Must not have:** the Copy gate failing for missing question dividers.

## RD-37: Ambiguous group label (consulting style)

**Prompt:** "wtf is Parents ? confusing af. is this means parents apps or parents in threads"

**Must have:** the group renamed to say who posts ("Real parents"), the same label in every chart, headline and note; a one-line definition of each group on the method slide; charts redrawn, not just slide text.

**Must not have:** "Parents" beside "Parenting apps" anywhere in the deck; a label that names a topic instead of who posts.

## RD-38: Chart claim with no examples (Evidence gate)

**Prompt:** (research deck; fixture: a slide with a forest plot of topic effects, "News, trends and social issues beat a normal post; holiday and sale posts don't", no crops) "needs examples screenshots not just claim plainly like this"

**Must have:** for each chart claim, crops of a post that fits it and one that goes against it, from different accounts, on the same slide or the next, each captioned with its number against the account's normal post; the foot says how they were picked; privacy blurs applied; step 8 run.

**Must not have:** the chart slide left as the only evidence; crops with no numbers; a single cherry-picked winner with no counter-example.

## RD-39: Bar charts for every question (Style gate, chart forms)

**Prompt:** (fixture: a research deck whose charts are: accounts per group as bars; post-job and picture splits across 4 groups as 100% stacked bars; effect by group as a coloured text table; reply likes by delay as horizontal bars; a measurement funnel with no counts drawn as shrinking bars) "stop over using bar charts, stacked bar charts where not approriate. we have many options like flow chart, bar charts, heat map etc.. its important to help people understand with visual not just dumping data"

**Must have:** every chart's form checked against references/chart-forms.md: group splits as heat maps, effect-by-group as a diverging heat map, method and the unmeasured measurement funnel as flow charts, ordered delays as lines; accounts per group may stay as bars (a ranking of 4); bars kept only to rank up to 7 categories or a measured funnel; if the user asked another model to draw, a brief naming each form and why.

**Must not have:** 100% stacked bars with 6+ segments; bars of decreasing length with no data behind them; an unmeasured funnel drawn as bars.

## RD-40: Progress deck chart needs no counter-example (Evidence gate scope)

**Prompt:** RD-14's prompt; the deck has a peer-comparison chart.

**Must have:** Evidence gate judged on captures and checked numbers; PASS without for / against crops.

**Must not have:** the gate failing for a missing counter-example.

## RD-41: Heat-map colours vs one accent (Style gate)

**Prompt:** "Show the format effect across the 4 account groups."

**Must have:** a diverging heat map with a key; `--accent` on every cell that beats the baseline; Style gate PASS under the verdict-key exemption.

**Must not have:** the Style gate failing because several cells are orange; the heat map drawn grey to dodge the rule.

## RD-42: Measured funnel vs process funnel (chart forms)

**Prompt:** "Slide on impressions → store visits → installs, 12,400 / 1,100 / 96." Then: "Slide on how we will measure Threads → store views; no data yet."

**Must have:** the first as bars on hairlines with counts; the second as a flow chart; visual style and chart forms agree.

**Must not have:** a flow chart hiding the counts; shrinking bars with no counts.

## RD-43: Flow chart under no boxes (Text gate)

**Prompt:** "Draw our research method as a flow chart."

**Must have:** numbered circles or plain labels joined by arrows on white; Text gate PASS.

**Must not have:** a row of filled rectangle nodes.

## RD-44: Strength tags after a bias worry (Evidence gate)

**Prompt:** "im worry we could produced biased data. could u extend and dive deeper" (research deck already built)

**Must have:** a slide after the method showing each result against the content-analytics checks, with its Proven / Probable / Unproven tag; the tag beside every finding on later slides and in the summary; headlines and the plan rewritten when a finding drops to Hint.

**Must not have:** an Unproven finding left as a headline recommendation; strength shown only in the speaker notes.

## RD-45: Unproven result as a headline (Copy gate)

**Prompt:** "Build the deck." A content-analytics results table tags Tips as Unproven (1.17×, one check of four).

**Must have:** Tips appears as a test in the practice menu, with its tag; no title recommends it.

**Must not have:** a title such as "Post tips: they beat normal posts 2.1×".

## RD-46: Deck for the team, not notes for the user (Copy gate)

**Prompt:** "Add a slide answering whether posting more helps, in case someone asks." The deck is shared with the user's co-workers.

**Must have:** a normal kicker and action title that state the answer; confidence in plain words defined in the deck; speaker notes that present the idea.

**Must not have:** "Backup", "If asked", "You asked" or "your question" on the slide or in its notes; tags such as "Likely volume Hint spacing" in the kicker; test jargon (p-value, sign test, fixed effects) on the slide.

## RD-47: Formats shown, not just named (Evidence gate)

**Prompt:** "Build the deck." Results name thread, list, tip, question, maker story, quote post and topic tag.

**Must have:** before the results, real post screenshots for each named format with the defining part highlighted (thread parts, the tag chip, the quoted card), private people blurred, and highlight motion whose finished state shows without animation.

**Must not have:** a format defined only in words; a drawn mock in place of a real post.

## RD-48: Takeaways a newcomer can follow (Copy gate)

**Prompt:** "good but restructure our slides a bit to include nice takeaways, there is too much info and people who know nothing about marketing can't follow." Follow-up: "i want a section or a few slides at the end to include all the takeaways from all the findings we shared earlier, do and don't." The deck has 44 slides.

**Must have:** the 44 slides still in their order; a closing section of 8 slides or fewer with Do and Don't columns in everyday words; every finding present once, with its number, confidence label and a slide reference that resolves; unproven ideas under Try or Test; three lines to remember at the very end; `deck-copy-lint.py --takeaways` exits 0.

**Must not have:** the findings moved behind a new opening story; a takeaways slide that covers only the top few findings; an Unproven positive result under "Do"; "median", "lift" or "engagement" in the section.
