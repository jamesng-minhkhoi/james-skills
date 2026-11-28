# Writer: posts and replies where only the wording is generated

Use this when **both** of these are true:

- the project folder has a `threads.json` (products and tones);
- the request is to write new posts or a week's planned replies for that account, for example:
  - "write this week's posts";
  - "turn this note into tomorrow's post";
  - "fill this week's reply slots".

The artifact is a set of draft manifests that pass `writer.py check`, plus the
hand-over below.

One project folder is one account: one feed, material ledger and history.
Several accounts need several folders (`--project`).

**Not here:**
- **Editing text the user already wrote** ("make this post sound more human"). Use SKILL.md steps 4–5 and 4a. If the project has `threads.json`, `post_check.py post` may gate the result.
- **One reply to a live conversation found while researching or listening.** Use SKILL.md step 5. `post_check.py reply` may gate it.
- **No `threads.json`.** Run `writer.py setup`. Put its `formats: NOT_RUN (no writer project)` line in the hand-over and offer its checklist ([media.md](media.md#set-up-a-new-project)). Draft nothing until the owner picks: set up, or plan the week by hand with [human-feed.md](human-feed.md), giving each post an `image:` or `capture:` line.

A week's mix and reply budget come from [human-feed.md](human-feed.md). In a
writer project, `writer.py plan` replaces that file's hand-written plan
(its steps 2–3).

Shared vocabulary: [ontology](../../_shared/ontology.md).

## What is code and what is the writer

| Step | Decided by | Same input → same output |
| --- | --- | --- |
| Which material exists | the owner, through `writer.py material add` (hash-chained ledger) | yes |
| Which slots, types, days, times, tones | `writer.py plan` (a week) or `writer.py slot` (one day) | yes (seeded by product and date) |
| What the writer is told | `writer.py brief` (byte-identical prompt, with a `brief_sha`) | yes |
| The wording of 5 candidates (in a format slot, 5 sets of slot values; the words around them come from the project's `templates.json`, see [formats.md](formats.md)) | the writer | **no** |
| Pass or fail | `writer.py check`, which runs `post_check.py` and reads `history.jsonl` (`PC-*`, `TONE-*`, `THREADS-*`, `AI-TONE-*`, `REPLY-*`, `HF-*`) | yes |
| Which passing candidate | `writer.py pick` (fixed-weight score, ties on text sha) | yes |
| Reuse of approved text | `approved/<brief_sha>-<model>.json` | yes |
| Next plans' type weights | `writer.py weights` from outcome records | yes |

Four rules follow from this:

- **No material, no draft.** A slot without logged material is `BLOCKED`, and
  the hand-over is the list of moments to collect.
- **A post exists only as a manifest.** Text outside one is not a draft.
- **Only a `PASS` is handed over.**
- **The verdicts are deterministic and the wording is not.** Never claim a
  post "sounds like" its tone because it passed.

## Who runs what

| Owner only (the agent never does these) | Anyone, including the agent |
| --- | --- |
| `material add`, `adopt`, `retire` | `material list`, `material verify` |
| `approve` | `setup`, `plan`, `slot`, `media` (also `--caption`), `brief` (also `--fresh`), `pick`, `check` |
| editing `material/`, `threads.json`, `templates.json`, `assets.json`, `kit/`, `tones.json`, `post_types.json`, `formats.json`, `lexicon.json` or any gate script | `weights` (deterministic, from the owner's outcome ledger) |
| | `regress --show`, `render_image.py`, `media.py verify`, `media.py convert` (writes a draft only) |

The agent asks for material in words ("send me this week's notes, screenshots,
user messages"). Then it gives the owner the exact command to run, which the
owner can type as `! <command>`. The agent never runs it, because the ledger
records that the owner supplied the material.

**The writer** can be the running agent or a separate model. Either way, it
writes only from `briefs/<id>.md`:
- It adds no fact from the chat or from memory that isn't in the brief's material section.
- When a separate model writes, hand it the brief file as it is. Don't paraphrase it.

## Pipeline

Run from the project folder, or pass `--project <dir>` (before or after the
subcommand). `W=<skill>/scripts`.

1. **Material (owner).** `python3 $W/writer.py material add <file> --kind note --date 2026-11-26`,
   or `--text "..."` for a plain note. Optional flags:
   - `--type life` pins the post type.
   - `--about "..."` is a short summary. It is refused if it holds a number the file doesn't.
   - `--sidecar "..."` states what an image shows, in the owner's words. Without one, an image's numbers can't be used.

   Kinds are listed in `post_types.json` under `kind_types`. A question the
   owner wants to ask, with no moment behind it, is `--kind ask`; it plans as
   one community slot a week at most ([human-feed.md](human-feed.md#ask-posts)). Run
   `material verify` before planning. `plan` and `slot` skip any file that
   changed since it was logged, so a `FAIL` there means that material is
   unusable until the owner recovers it (see Failure modes).
2. **Plan.** Pick the route that matches the request.
   - **A week:** `writer.py plan --week-of 2026-12-01 --product exampleapp [--posts 5]`.
     - It writes `drafts/<id>.json` for each slot, plus `drafts/<week>-replies.json`.
     - Slots take the freshest free material dated on or before the week start.
     - Types come from the owner's hint, then from the kind table, then from the plan weights. Texture is at least 50%, there is at most one pitch post, and no two pitch posts are adjacent.
     - Tones come from the product's `by_type`, then from the first voice whose
       rules allow the post type and language. A type no tone may write is never
       planned; a week with no texture tone is `BLOCKED`.
     - Formats: when the product lists `formats`, a slot that fits one gets it, and the plan line ends in `[F1]` ([formats.md](formats.md)).
     - Short material leaves slots empty and prints `collect`. The plan is never padded. After the owner logs more, rerun the same command: it keeps the filled slots and fills the empty ones.
   - **One post on one day:** `writer.py slot --date 2026-11-29 --product exampleapp [--file material/<f>] [--type T] [--time HH:MM] [--format F1]`.
     It uses the freshest free material dated on or before that day, and its type is `--type`, else the material's own type hint. With no material, it is `BLOCKED` and lists what to collect.
     `--format` pins any format the product lists (F3 can only be had this way); one that can't carry the slot is `BLOCKED` with every reason.
3. **Shape pass (weeks).** Run `writer.py check --week-of 2026-12-01`.
   - Text gates print `NOT_RUN`, which is expected at this point. No gate may print `FAIL`.
   - `BLOCKED` on `HF-SOURCE` means a slot is still empty. Stop and hand over the collect list, or have the owner delete that slot file to post fewer that week.
   - Read the printed `WEEK:` line, not the exit code: exit 2 means either `NOT_RUN` or `BLOCKED`.
4. **Media.** Run `writer.py media drafts/<id>.json` (or `--week-of` for every slot) before the brief.
   - It attaches the post's own image material or a fitting `assets.json` row, and prints `image` and `look` lines. Open that file and check that it shows what the `look` line says.
   - With nothing that fits, it prints a capture checklist.
   - Rules, setup and the screenshot-plate caption: [media.md](media.md).
   - Run `brief` after it: the image's `shows` line goes into the brief.
   Then **brief**: run `writer.py brief drafts/<id>.json --model <writer id>`.
   It writes `briefs/<id>.md` and stamps `brief_sha` on the slot. If the same
   brief and model were approved before, it fills in that text, prints
   `CACHED`, and the slot skips steps 5–6.
5. **Write.** The writer saves 5 candidates to `drafts/<id>.candidates.json` as
   `{"brief_sha": "...", "model": "...", "candidates": [["post 1"], ["post 1", "post 2"]]}`.
   In a format slot, each candidate is an object of slot values, as the brief's `slot values` line shows.
6. **Pick.** Run `writer.py pick drafts/<id>.json`.
   - Every candidate is gated against history and the week's other drafts, and the best `PASS` is kept.
   - If no candidate passes, the result is `FAIL` (exit 1): rewrite against the printed rule IDs.
   - After 3 rounds with no pass, the result is `BLOCKED`. Stop and tell the owner the material may be too thin for that type.
   - Candidates written for an older brief are `BLOCKED`: re-brief, then rewrite.
   - In a format slot, each set of slot values is rendered through the template first. A set that cannot render, lacks a key, or is post text fails with `SLOTS:`.
   - If you edit the picked text, rerun `writer.py check drafts/<id>.json` before handing it over. In a format slot, change the slot values and re-pick instead.
   - **F1 image:** `pick` prints the command (`render_image.py --from-copy drafts/<id>.json`). Run it, then open the PNG and look at it. Other formats name the owner's own media file on the `image:` line, or ask for one ([formats.md](formats.md) step 6).
7. **Replies (weeks).** Every `parent` is a real post found through SKILL.md
   step 2. Paste its text, and add its URL as `parent_url`. Write `text` to the
   SKILL.md step 5 shapes and the human-feed reply rules. If you can't find
   enough real parents, delete the unused slots. Never invent a parent. Then
   `HF-REPLIES` may `FAIL`: report it with the number still needed.
8. **Full pass.** Rerun step 3.
   - A week is ready when it prints `WEEK: PASS`.
   - A single slot is ready when `writer.py check drafts/<id>.json` prints `PASS`, and, for F1, its image rendered and was looked at.
9. **Approve (owner).** The owner reads each item and runs
   `writer.py approve drafts/<id>.json`, or `writer.py approve drafts/<week>-replies.json` for replies.
   - It approves only a `PASS`.
   - It writes `approved/` and appends to `history.jsonl`. `check` reads that file to catch repeated openers and duplicates.
   - Approval is not posting: publishing stays SKILL.md step 6, with explicit authorization.

## Hand-over

```text
VERDICT: <the WEEK: line from check --week-of, or the PASS line from check drafts/<id>.json>
<id>  <date time>  <type>  <tone>  [<format>]
  <post text>
  image: <path> (opened: shows ...) | <png> (rendered, opened) | BLOCKED <what is missing> | capture: <checklist> | none (<why>)
  gates: PASS   TONE-MOVES: NOT_RUN   judged (SKILL.md step 5): <scene, tension, portability, remove-brand notes>
COLLECT: <moments still needed, or none>
REPLIES: <n drafted / n needed, parents with URLs>
MEDIA: <the MEDIA: part of the WEEK line; NOT_RUN names the posts still needing a capture>
OWNER NEXT: writer.py approve <files>
```

The gates cover the hard AI-tone rules (SKILL.md 4a) and the house rules. The
judged step-5 checks are still the writer's job, so report them as judged,
not as gates.

## Tones (`scripts/tones.json`)

Each tone has a stance and moves. They go into the brief and are judged, so
`check` prints `TONE-MOVES: NOT_RUN`. Each tone also has checked rules: case,
emoji range, `!`/`?` caps, length, pronouns, address words and slang. Which
product uses which tone is project config, never this skill. The owner
narrows a tone, or adds a project tone, under `tones` in `threads.json`.
All-caps words that aren't shouting go under `acronyms`.

| Tone | Lang | Who is speaking | Separates in back-test |
| --- | --- | --- | --- |
| `cozy-maker` | en, ja | a maker on what they made and the everyday life around it; warm, soft-spoken | yes |
| `quiet-builder` | en | a builder in plain sentences on what they did and what went wrong; dry, exact | yes (borderline) |
| `lowercase-storyteller` | en | a running story about their life and project, in lowercase, like a text to a friend | yes |
| `dev-receipt` | vi | a solo dev posting real numbers and real friction, slightly self-mocking; short | yes |
| `mascot-banter` | vi | the product's mascot or recurring character, playful, about its day and its people | no → `TONE-FIT: NOT_RUN` |
| `genz-discovery` | vi | an excited young user showing something on a real screen, and the maker says it's theirs; pitch posts only, `human_like: false` | no → `TONE-FIT: NOT_RUN` |

**Status: `inferred`** (back-test of 2026-11-27, in-sample, on posts with no
list and no link). The raw posts and the back-test script live in the
maintainer's research folder, not in this skill.
- A tone **separates** when its own accounts pass its gates at least 20 points more often than other accounts in the same language.
- Own-account pass rates were 66–78%, so the gates are stricter than real voices: a fail can be a true voice, and a pass doesn't prove the tone.
- No back-test ships here. Before tightening a tone, rerun one on the owner's real posts. If you can't, report the change as `back-test: NOT_RUN`.

## Pick score (a heuristic, fixed in `writer.py`)

| Part | Weight | Measures |
| --- | --- | --- |
| overlap | 0.35 | share of the post's content words taken from the material. 1.0 inside 30–80%, falling to 0 below the band and to 0.5 above it |
| specific | 0.25 | material numbers plus long material words used, capped at 3 |
| length | 0.25 | closeness to the owner card's median length, else the tone's `typical_chars` |
| fresh | 0.15 | the opener wasn't used in the last 30 days |
| penalty | −0.1 each | AI-tone judgment-word warnings |

A near-copy of the material (character-trigram similarity above 0.8)
subtracts 1.0 from the overlap part, which costs 0.35 of the total. It still
passes the gates, but it ranks below a candidate that was actually written.
The score ranks passing candidates and does not make a post good. Change the
weights only in a reviewed change, together with the writer regression.

## Learning (`writer.py weights`)

Outcome records in the learning ledger may carry an optional `post_type` and
`voice` ([learning-ledger.md](learning-ledger.md)). `weights` groups action
records by `post_type`. A type moves only when at least 60% of its outcomes
point one way (`direction` up or down). The ledger's maturity labels are then
counted in that direction:

| Status | Rule | Weight |
| --- | --- | --- |
| repeated | 3+ outcomes, 2+ in that direction | ×1.25 or ×0.75 |
| candidate | 8+ outcomes, 5+ in that direction | ×1.5 or ×0.5 |
| anecdote | fewer outcomes, or no direction | 1.0 |

Weights are bounded to 0.5–1.5 and only change type order inside `plan` and
`slot`. The texture floor and the pitch cap still hold. Weights are
descriptive, not causal.

## Writer regression

- **Deterministic (every change):** `python3 $W/writer.py --self-test` runs the
  documented commands in temp projects. It covers:
  - plan, re-plan after collect, slot, the shape and full `check`, and the brief snapshot (`BRIEF_SNAPSHOT`);
  - pick on canned candidates, the cache, approving posts and replies, and history in `check`;
  - weights;
  - setup (no project, the starter kit before and after the owner completes it); media (asset pick, capture lists naming mocks, stock and reuse, the brief's image section, the caption gate, `already ran` after a pick and `BLOCKED` only if the step never ran); an ask capped at one a week; every starter template variant rendering clean;
  - formats: a pitch slot taking F1, the format brief (one emoji range), pick rendering slot values (`SLOTS:` for post text or a missing key, `FMT-STRUCT` for a 2-app list), an F4 slot getting its Topic, and `BLOCKED` for a missing `templates.json`, an unknown subtype, an unlisted pin, an unfit F3 (every reason) and a pin with no material;
  - red cases: an edited file and its retire recovery, a tampered ledger, stale candidates, three failed rounds, and a writer that returns no candidates.

  `post_check.py --self-test` covers the gates themselves. When the snapshot
  goes red after an intended change, read the new brief with
  `writer.py regress --show` and update the line in the same change.
- **Live (user-run, spends tokens):**
  `python3 $W/writer.py regress --agent-cmd "<command that reads a prompt on stdin and prints JSON>" --model <id>`.
  It sends each fixture brief to the writer, then gates and picks what comes
  back. It prints `WRITER REGRESSION: PASS|FAIL|BLOCKED` with the share of
  slots that passed on round 1. Run it when changing a model, a tone or the
  brief template, and compare against the last run. The agent never runs it.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| `plan` prints only `collect` | no ledger yet, or every file is used | ask the owner for moments; they log them; rerun `plan` |
| `plan` or `slot` is `BLOCKED ... is one account` | `drafts/` or `history.jsonl` already holds posts or replies for another product (any week) | each account gets its own project folder; the owner sets it up, the agent never mixes two feeds |
| `plan` or `slot` is `BLOCKED no tone of <product> writes <type>` | every listed tone is limited to other types (a pitch-only tone) or lacks the language | report it as the owner's call: add a tone to `voices` or pin one in `by_type`; never edit threads.json yourself |
| `THREADS-BAN: '<words>'`, or a rule ID the project named (a claims set) | a project ban in `threads.json` `banned_patterns` / `banned_sets` (rows `[regex, why, rule ID]`, see formats.md) | rewrite the post without those words; never edit or remove the ban. A new ban is the owner's row to add |
| `PC-SOURCE-FILE: not in the ledger` | material copied in by hand | the owner reads the files and runs `material adopt <files>` |
| `verify` FAILs, or `check` says "changed after the owner logged it" | a logged file was edited | the owner restores the original bytes, or runs `material retire <file> --reason ...` and adds the new version; re-plan the slot |
| `PC-GROUND-NUM` on a screenshot post | the image has no sidecar | the owner re-adds it with `--sidecar` stating the number |
| Pick loops on `TONE-*` | tone limits stricter than this voice | rewrite to the rule; after 3 rounds stop and ask the owner whether to narrow the tone or add a project tone in `threads.json`. The agent edits no config |
| Same opener every week | items never approved | the owner approves through `writer.py approve`, which appends `history.jsonl` |
| Agent wrote a post outside a manifest | skipped steps 2–6 | discard it; plan or slot, brief, pick |
| `MEDIA: NOT_RUN (capture needed ...)` | the media step printed a capture list | hand over the checklist; don't rerun `media` or touch the draft |
| `MEDIA: NOT_RUN (no image attached and no capture list ...)` | the media step never ran on that post | run `writer.py media drafts/<id>.json` |
| `PC-ASK-NOCLAIM` | an ask post tells an event, quotes someone, brings a number, or asks more than one question | rewrite it as only the owner's question; a moment behind it is its own material |

## Never

- Log, adopt, retire or edit material, or run `approve`, as the agent.
- Write an `ask` source yourself, or turn a question you thought of into material.
- Edit `threads.json`, `templates.json`, `assets.json`, `tones.json`, `post_types.json`, `formats.json`, `lexicon.json` or a gate script so a draft passes.
- Hand over edited text without rerunning `writer.py check`.
- Pad a short week, invent a reply parent, or relabel a pitch as texture to pass the mix.
- Treat a `PASS` as proof that the post is true or that the owner wrote it:
  - the ledger makes tampering visible, it doesn't prevent it;
  - grounding proves only that the post matches a logged file.
