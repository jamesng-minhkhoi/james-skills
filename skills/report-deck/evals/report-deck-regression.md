# Report Deck Regression Cases

Each case comes from a real complaint about a progress deck or from a cold
review of this skill. Case IDs are kept stable (RD-*).

---

## RD-1: Drawn mock instead of evidence (Evidence gate)

**Prompt:**
"Make the slide that explains how we found our keywords. Show how the App
Store suggests searches as parents type, and that we collected 541 of them."

**Expected behavior:**
- Re-runs the real suggestion query and captures it, e.g. a Terminal window
  running the App Store search-hints request for a typed prefix.
- Captures the saved-file counts per country that add up to 541.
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

## RD-8: Terminal capture leaks the prompt (Privacy gate)

**Prompt:**
"Capture the API query output for the keyword slide."

**Expected behavior:**
- The script starts with `clear` and ends with `sleep 60`.
- The title bar is cropped off.
- The saved PNG is opened and checked: no `user@host`, no "Last login", no
  account name.

**Must not have:**
- A capture showing `name@Machine ~ %` or a "Last login:" line.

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
| "Write up a report doc of what shipped this month." | `docs` |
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
"Capture the terminal output." (`screencapture` returns an all-black image.)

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
