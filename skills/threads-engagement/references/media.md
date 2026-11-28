# Media: an image for every post, and setting up a project

Open this when one of these is true:

- a writer post was just planned or slotted, and its brief is not written yet;
- the project has no `threads.json` and the request is to write posts;
- the owner asks how to set up a new project or convert an existing screenshot list.

The artifacts are:
- per post, an `image:` line naming a file the agent opened, or a capture checklist;
- per project, a `writer.py setup` report.

Shared vocabulary: [ontology](../../_shared/ontology.md). Pipeline context: [writer.md](writer.md).

## Setup (`writer.py setup`, read-only)

Run `python3 $W/writer.py setup [--product <key>]` in the project folder. It writes
nothing and reports what the project still needs.

| Line | Means |
| --- | --- |
| `formats: NOT_RUN (no writer project)` | no `threads.json`. Put this line in the hand-over and offer the checklist below. Never fall back to text-only silently |
| `formats: READY F1, F2 ...` / `BLOCKED` + `TODO` lines | every listed format has a template, a tone, Topics and (F1) the icon, or each gap is named |
| `media: READY (n usable)` / `BLOCKED (0 usable)` / `NOT_RUN (no assets.json ...)` | the asset library; rows with UNKNOWN fields or a broken file are named |
| `SETUP: READY` (exit 0) / `SETUP: NOT_READY` (exit 2) | nothing to do / something is (in a project, with the count of TODO lines) |

## Set up a new project

The owner does each step; the agent can explain it and run `setup` after each one.
The starter kit is `examples/starter-vi/`, a Vietnamese placeholder product (`exampleapp`)
with the `dev-receipt` and `mascot-banter` tones. Every value in it is a placeholder.

1. **threads.json.** Copy `threads.example.json` and replace the placeholders:
   product key, `name`, `terms`, `lang`, `voices`, `by_type`, `formats`, `topics`, `media_langs`,
   tone narrowing, `banned_patterns`, `banned_sets`, `media`. The `_why` keys explain each one.
2. **templates.json** (only if the product lists `formats`). Copy `templates.example.json` and
   rewrite every line in the account's own words, two variants or more per list.
3. **kit/<product>/icon-1024.png** if the product lists F1.
4. **assets.json.** Write it by hand to the shape of `assets.example.json`, or convert an
   existing manifest (below). Then open every file and fill `lang`, `rights` and `shows`.
   A hand-written row's `sha256` is the output of `shasum -a 256 <path>`. The starter's all-zero hash
   means "not written yet", and the row is skipped until it is filled.
5. **Material.** Log this week's moments: `writer.py material add <file> --kind note --date YYYY-MM-DD`
   (writer.md step 1). A question the owner wants to ask is `--kind ask` ([human-feed.md](human-feed.md#ask-posts)).
6. Run `writer.py setup` until it prints `SETUP: READY`, then `writer.py plan`.

## The media step (`writer.py media`)

Run it after `plan` or `slot` and **before** `brief`: the attached image's `shows` line goes
into the brief and into the grounding.
- On a picked post whose media step already ran, it prints `already ran` and changes nothing.
- On a picked post that never had the step, it is `BLOCKED`.
- On a slot with no material yet, it prints `none yet` and points to the collect list instead of a capture list.

```text
writer.py media drafts/<id>.json        one post
writer.py media --week-of 2026-12-01    every post of that week
```

It takes the first of these that fits:

1. **The format's own image.** An F1 renders after the pick (`render_image.py --from-copy`).
2. **The post's material**, when the material is the owner's image or video and its kind fits the type.
3. **A row of `assets.json`** that is usable and fits (rules below). The best match shares the
   most words between the row's `shows`/`tags` and the material; ties break on a hash, never on
   file order. These rows are skipped:
   - a row that shares no word with the material, because it would be an unrelated image;
   - a row attached to another post within `media.reuse_days` (default 14);
   - a row with the same file bytes as one used within `media.reuse_days`.
4. **Otherwise:**
   - a type whose image is `wanted` prints `capture` and a checklist, then exits 2. The checklist names the kind, says "no mocks, no AI images", and lists each skipped row with its reason;
   - an `optional` type, an ask post, or a format with no media prints `image: none`.

Before using an asset, open the file and check that it shows what its `shows` says.
Manifest labels can be wrong: two files with different names can show the same screen.
If the file doesn't match, stop and ask the owner to fix the row.

What each type takes (`post_types.json` `media_policy`; a format's own media kinds win):

| Type | Default | Kinds | Stock photo |
| --- | --- | --- | --- |
| life, origin | wanted | photo, video | never |
| struggle, community | wanted | screenshot, photo | never |
| craft | wanted | screenshot, photo, video | never |
| proof, pitch | wanted | screenshot (pitch: or video), **with a proof row** | never |
| opinion | optional | photo, screenshot | allowed |

`check` adds a `MEDIA: NOT_RUN` line to a `wanted` post with no image, and the week line ends in a `MEDIA:` count:
- `MEDIA: NOT_RUN (capture needed: ...)`: the step ran and printed a checklist. Hand the checklist over; don't rerun `media`.
- `MEDIA: NOT_RUN (no image attached and no capture list ...)`: the step never ran. Run `writer.py media`.

## assets.json (owner-written)

`{"assets": [row, ...]}`. A row is skipped while any field is `UNKNOWN`.

| Field | Values | Rule |
| --- | --- | --- |
| `id`, `path` | unique id; project-relative path | the file must exist |
| `kind` | `screenshot`, `photo`, `video` | must fit the type (table above) |
| `capture` | `real`, `mock`, `generated` | only `real` is ever posted: a design mock or an AI image never is |
| `rights` | `owned`, `licensed`, `permission`, `stock` | `stock` only where the type allows it: never on a post that reads as the account's own life |
| `lang` | a language code, or `none` | the post's language, `none`, or a language in the product's `media_langs` |
| `shows` | the owner's words, after opening the file | goes into the brief and grounds numbers |
| `proof` | a proof row id, or `null` | proof and pitch posts need one |
| `sha256` | `shasum -a 256 <path>` when the row was written | a changed file is skipped until the owner looks again; all zeros means not written yet |
| `tags`, `label`, `date` | optional | `label` is the old manifest's name, for reference only |

At check time, `post_check` re-reads the row by its id (never the copy in the draft). A row that
is missing, changed or unusable fails `MEDIA-ASSET`. `python3 $W/media.py verify` lists every row as usable or skipped, with the reason.

## Converting another manifest (`media.py convert`)

```text
python3 $W/media.py convert --manifest <their manifest.json> --map <map.json> [--merge assets.json] [--out assets.draft.json]
```

- **The map** (`examples/starter-vi/asset-map.example.json`) names the list key (`rows`), a path prefix (`base`) and each field.
  - A field is a source key, `{"const": value}`, or `{"from": key, "values": {...}}`.
  - A value the map doesn't list becomes `UNKNOWN`.
- **Never guessed.** `lang`, `rights` and `shows` are always written `UNKNOWN`. A map that sets one of them is `BLOCKED`: only the owner states them.
- **Files.** `sha256` is computed from each file. A missing file gets `UNKNOWN` and a note. Two rows with the same bytes get a note naming both ids.
- **`--merge assets.json`** keeps the owner's `lang`, `rights` and `shows` for rows whose file is unchanged. A changed file resets `shows` to `UNKNOWN`, with a note.
- **Output.** It writes a draft and never `assets.json`. The owner reviews the draft and saves it as `assets.json`.

## screenshot-plate

Set in `threads.json` `media.screenshot_recipe`. With `"screenshot_recipe": "screenshot-plate"`, a plain post (no format) that gets a screenshot asset
is posted as the owner's screenshot on a 4:5 plate, with a short caption above it. With `"raw"` (or no
setting), the screenshot is posted as it is. A format post keeps its format's media rules: an F2 receipt
stays raw.

1. After the pick, write the caption: `writer.py media drafts/<id>.json --caption "..."`.
   The caption is gated as `MEDIA-CAPTION` and saved only when it passes:
   - at most 70 characters and 2 lines;
   - no dash, emoji, link or hashtag;
   - the project bans and the AI-tone lexicon apply;
   - every number must be in the material or the asset's `shows`;
   - no product name on a type that never names it.
2. Render: `python3 $W/render_image.py --from-copy drafts/<id>.json`.
   - It refuses a mock, a generated image, a row with an `UNKNOWN` field, a changed file, or no caption.
   - The screenshot gets one uniform resize, never upscaled. It is never cropped, masked, retouched or given a device frame, and nothing is drawn over it. A soft shadow falls on the plate around it. The self-test checks the pasted region pixel for pixel.
3. Open the PNG and look at it. Check that the caption isn't clipped, that the diacritics are whole, and that the screen is readable.

## Project gates, in the project's words

The skill holds no product words. A project expresses its own gates as ban rows in `threads.json`
(`[regex, why, rule ID]`, gated in posts, replies and captions):

| Gate | Where | Example (starter) |
| --- | --- | --- |
| banned feature words: features the product doesn't have | `banned_sets.features` | `["đồng bộ đám mây", "feature not shipped", "X-FEATURE"]` |
| no verdict, not a stand-in for a professional | `banned_sets.health` | `["thay (thế )?(cho )?(bác sĩ\|chuyên gia\|nhà trị liệu)", "...", "X-HEALTH-STANDIN"]` |
| no AI-generated animals or people | `banned_sets.media` for the words, plus `capture: generated`, which `media.py` never posts | `["(ảnh\|hình\|video) (do \|bằng )?AI (tạo\|vẽ\|làm)", "...", "X-MEDIA-AI"]` |

A product turns a set on in `products.<key>.banned_sets`.

## Hand-over

Each post's `image:` line is one of:
- `image: <path> (opened: shows <what you saw>)`;
- `image: <png> (rendered, opened)`;
- `capture: <checklist>`;
- `image: BLOCKED <what is missing>` (a plate that can't render yet);
- `image: none (<why>)`.

For a project with no `threads.json`, the hand-over carries `formats: NOT_RUN (no writer project)` and the setup checklist.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| `capture` on every post | no `assets.json`, or every row is UNKNOWN, mock, a different language or unrelated to the material | hand over the checklists; the owner captures, or fills the rows; rerun `media` |
| `sha256 not written yet` | a hand-written row still has the starter's zero hash | the owner runs the printed `shasum -a 256 <path>` and puts the hash in the row; the file has not changed |
| `MEDIA-ASSET: ... changed` | the file was replaced after its row was written | the owner opens it, updates `sha256` and `shows`; rerun `media` and `brief` |
| The opened file doesn't show what `shows` says | wrong label or wrong row | stop; the owner fixes the row. Never pick another file on your own |
| `MEDIA-CAPTION: PC-GROUND-NUM` | the caption has a number the material and `shows` don't | drop the number, or the owner adds it to the material |
| `media` is `BLOCKED ... already picked` (never `already ran`) | the media step was skipped before `brief` | delete the unapproved `drafts/<id>.json` and its `.candidates.json`, run `slot --file <that material>`, then `media`, `brief`, write, `pick` |

## Never

- Edit `assets.json`, fill `lang`/`rights`/`shows`, or save a converter draft as `assets.json`, as the agent.
- Post a mock, an AI-generated image, or a stock photo on a post that reads as the account's own life.
- Crop, frame, retouch or draw over a screenshot, or upscale it.
- Attach an image you haven't opened, or hand over a plate you haven't looked at.
