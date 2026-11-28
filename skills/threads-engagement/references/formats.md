# Formats: templated posts and their images

Use this when a writer project ([writer.md](writer.md)) lists `formats` for a
product, or when the request is one of these:
- "render this format brief";
- "make the icon-row image for this post";
- "why did FMT-* fail".

The artifacts are:
- a post manifest whose text was rendered from slot values;
- for F1, a PNG drawn from the same brief.

**Not here:**
- **Free-text posts.** Use [writer.md](writer.md); a slot with no `format` is a plain post.
- **Editing text the user wrote.** Use SKILL.md steps 4–5.
- **A format the project has no template for.** It is `BLOCKED`. The owner writes the template; the agent never does.

Shared vocabulary: [ontology](../../_shared/ontology.md).

## What is code and what is the writer

| Step | Decided by | Same input → same output |
| --- | --- | --- |
| Which format a slot gets | `writer.py plan` or `slot`: a format the product lists that fits the slot's type, tone, language and material | yes (seeded by product and day) |
| The words around the slot values | the project's `templates.json`; the variant is picked by `sha256(id\|format\|tone\|lang)` | yes |
| The slot values (audience, app names, one-line descriptions) | the writer, from the brief's material only | **no** |
| Pass or fail | `FMT-*` in `post_check.py`, plus every other gate | yes |
| The F1 image | `render_image.py`: layout fixed, "handmade" knobs seeded by the brief id | yes, on the same Pillow and fonts |

## The formats (`scripts/formats.json`)

These are mechanics only: how many posts, what shape, what media. Which post
types may carry a format is set in `post_types.json` under `formats`. That one
table also drives the `PC-TYPE-FORMAT` gate.

| Format | Shape | Media | Types | Planned automatically |
| --- | --- | --- | --- | --- |
| F1 curation list | post 1 `N apps for <audience> <self-marker>`. Post 2 numbers 3–4 other apps, then ours, last, with the item marker | image, rendered (F1.icon-row) | pitch | yes |
| F2 receipt one-liner | one line with a real number. Optional post 2 asks a question | the owner's raw screenshot, plus `media.proof` from its sidecar | proof, craft | yes, if the material is that screenshot |
| F3 screen demo | hook, 2–4 feature lines, closer. Post 2 carries the link | the owner's phone-filmed screen (video or photos) | pitch | **never**: only `slot --format F3` |
| F4 peer question | problem, what was tried, exactly one `?` | optional screenshot | struggle, opinion | yes |
| F5 converter | subtype origin, pov, tour, milestone or call. A tour states its price terms in post 2 | per subtype | per subtype | yes |

F3 is a disclosed screen demo: it needs a real recording and a deliberate
choice, so the planner never picks it.

`PC-DISCLOSE` is a gate (in `lexicon.json`) that applies to every account. It
fails a post where the owner's account claims someone else found its own
product.

## Project files (only placeholders in this skill)

`examples/starter-vi/` holds a placeholder `threads.example.json` and `templates.example.json` to copy
and rewrite ([media.md](media.md#set-up-a-new-project)). A project's real files never live here.


- **`templates.json`**: the wording.
  - Shape: `{"F1": {"<tone>": {"<lang>": {"post1": [variants], "item", "handle", "self"}}}}`.
  - F3 has `post1` and `post2` lists. F5 has one list per subtype, plus `tour_post2`. F2 has `post1`, plus an optional `post2` (the ask line; its first entry is used, not a hashed variant). F4 has `post1` only.
  - `{slot}` marks a value. A line whose slots are all empty is dropped.
- **`threads.json`**, added keys:
  - `products.<key>.formats`, for example `["F1", "F2", "F5/origin"]`. A bare `"F5"` means every subtype.
  - `tones.<tone>.self_marker`: `{"<lang>": "+ one I made", "item": {"<lang>": "mine"}}`. F1 needs it.
  - `tones.<tone>.feature_bullet`: F3 only; the default is `"+ "`.
  - `products.<key>.default_voice`, `language`, `account_role`: used only when `render_copy.py` runs without a writer slot.
- **`kit/<product>/icon-1024.png`** (ours), and **`kit/_others/<slug>.png`** for other apps. The slug is the app name lowercased, accents stripped, and every other character a `-` (`Glass Full` → `glass-full`); a `BLOCKED` message prints the exact path.
  - Each other app also needs a line in `kit/_others/sources.json`: `{"<slug>": {"source": "<its App Store or Play page>"}}`.
  - The owner saves those icons from the store page. `kit/_placeholder/` is for drafts only.
- **`plates/*.jpg|png`** (optional): the owner's own photos for the blurred background. Without any, a seeded colour plate is used.

## Slots per format

| Format | Slot values the writer returns |
| --- | --- |
| F1 | `audience`, `emoji`, `items` (3–4 × `{name, does, emoji?, handle?}`, in the material's order), `mine` `{name, does}` |
| F2 | `line`, `emoji`, `ask` (optional; adds post 2) |
| F3 | `hook`, `features` (2–4 short lines), `closer`, `emoji`, `link` |
| F4 | `problem`, `tried`, `question`, `emoji`. `problem`, `tried` and `question` are never empty (`filled_slots` in `formats.json`); an empty one fails `SLOTS:` |
| F5 | the names in that subtype's template, for example `origin`: `product`, `problem`, `detail`, `name`, `emoji`. An optional `post2` (not for `tour`) is the one free-text value: it is written in full, passes through, and is gated like any post |

Code fills `{count}`, `{n}`, `{self_marker}` and `{item_marker}`. The brief
prints the exact template lines the slot renders with and the slot-values line
with every key. Give every key: `""` drops a line on purpose, a missing key
fails `SLOTS: missing`.

## How a format slot runs

1. **Plan.** `writer.py plan` (or `slot`) gives the slot a format when all of these hold:
   - the product lists the format;
   - `post_types.json` allows it for the slot's type;
   - the tone is in the format's `voices`;
   - `templates.json` has the format for that tone and language;
   - a format with captured media (F2, F3, every F5 subtype but `call`) has the owner's image or video as its material;
   - a format that requires a native Topic (F2, F3, F4) has product `topics` in `threads.json`.

   The plan line then ends in `[F1]`.
   - A slot's type comes from `--type`, else the type the owner logged the material with, else the week's mix. An F1 needs a `pitch` slot: if the owner logged the note without `--type pitch`, pin it with `slot --format F1` (or `--type pitch`) rather than reporting a `life` plan as F1.
   - `slot --format F1` or `--format F5/origin` pins a format. Every format may be pinned; F3 only this way. A pin is still checked against all the conditions above, the product's list included, and a `BLOCKED` line names every unmet one.
   - A Topic format gets one of the product's `topics`, seeded by product and day.
2. **Brief.** The brief asks for 5 sets of slot values, not 5 posts.
3. **Write.** Save `{"brief_sha", "model", "candidates": [{slot values}, ...]}` to `drafts/<id>.candidates.json`.
4. **Pick.** `writer.py pick` renders each set through the template, then gates it.
   - A set that cannot render, or lacks a key the brief names, fails with `SLOTS:`.
   - Post text where slot values belong also fails with `SLOTS:`.
   - The best `PASS` is kept, with its `slots` and `template` id.
5. **Image (F1).** `python3 $W/render_image.py --from-copy drafts/<id>.json` writes `images/briefs/img-<id>.json` and `images/out/img-<id>.png`.
   - Open the PNG and look at it before handing it over. A file that exists is not a checked image.
   - `check` prints `PASS` for the copy with `FMT-MEDIA-FILE F1: NOT_RUN`: the copy can pass while the image is `BLOCKED`. Then the hand-over line is `image: BLOCKED <what is missing>`, and the slot is not ready until the image renders and is looked at.
6. **Other formats.** The media is the owner's own file, never generated.
   - When the material is already that file (F2, F3, F5 but `call`), name it on the `image:` line and check it against the format's `media.spec` in `formats.json` (F2, F3) or its media kinds (F5).
   - When the format's media is optional and absent (F4, F5 `call`), the line is `image: none`, or a capture ask naming the kind (`screenshot`) if the owner wants one.
   - Not built: rendering an F2 receipt, an F3 screen video or carousel, an F5 pov or tour.
7. **Plain posts with a screenshot.** A post with no format can carry the owner's screenshot on a
   4:5 plate with a short caption (`screenshot-plate`, [media.md](media.md#screenshot-plate)).
   A format post never does: its own media rule stands.

`render_copy.py brief.json` renders a brief outside the writer, for example a
brief the owner wrote. It is more lenient than `pick`: an absent key alone on
its line drops that line instead of failing. Gate the result with `post_check.py --project . post <manifest>`.

## Gates

| Rule | Checks |
| --- | --- |
| `FMT-TONE` | the tone is in the format's `voices` |
| `FMT-POSTS`, `FMT-SHAPE` | post count, characters and lines for post 1 and post 2, per language |
| `FMT-STRUCT` | post 1 pattern, the self-marker, feature lines, numbering 1..n, list size (F1: 3–4 other apps, `list_size_options`), ours last with the item marker, post 1's count matching the list, the link in post 2, exactly one `?` (F4, F5 call), price terms (F5 tour) |
| `FMT-MEDIA` | the media kind matches the format, and an F2 has `media.proof` |
| `FMT-TOPIC` | a format that requires a native Topic has one |
| `FMT-INPUT` | unknown format or subtype, or a tone with no self-marker for the language (`BLOCKED`) |
| `FMT-MEDIA-FILE` | `NOT_RUN` whenever a format needs media: `render_image.py` checks F1's image, and other media is judged |

`lexicon.json` adds generic bans to every post:
- `AI-TONE-VI` and `AI-TONE-JA`: marketing slop;
- `THREADS-HYPE`: punctuation tells such as `!!` or `?!`;
- `PC-DISCLOSE`: the owner's account claiming someone else found its product.

Creator phrases and product claim bans are project-specific. They go in
`threads.json`, never here: `banned_patterns` for every product, or a named
set in `banned_sets` that a product lists in `products.<key>.banned_sets`. A
row is `[regex, why]` or `[regex, why, rule ID]`; matching is case-insensitive
and word-bounded, like `lexicon.json`: an alternation or `(group)` is bounded as a whole, and a
side whose own character is Japanese or Chinese gets no edge (those scripts have no spaces), so
`最強` still fires in `iOS最強アプリ`. A pattern starting with `^`, `\b`, `(?` or a symbol keeps its own edges.

## The F1 image (`render_image.py`)

- **Hard rules.**
  - It draws only the owner's real files.
  - It never edits a screenshot or a number, and never generates hands, rooms or people.
  - It never draws another app's icon from memory.
- **Refused inputs (`BLOCKED`, naming what is missing):**
  - an icon without a store-page source;
  - ours not last;
  - icons out of the copy's order;
  - a knob outside its bounds.
- **Deterministic.** The same brief gives the same bytes on the same Pillow version and fonts. On another machine, re-record expected hashes after looking at the image.
- **Without Pillow.** The image step is `BLOCKED` and its self-test `NOT_RUN`. The copy pipeline never imports Pillow.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| `BLOCKED ... no templates.json` | the product lists formats, but the project has no wording | the owner writes `templates.json` or drops `formats`; the agent writes neither |
| A slot plans with no `[F…]` | the slot's type takes no format the product lists (a note logged untyped is not `pitch`), tone not in the format's voices, no template for that tone and language, no captured media, or no product `topics` for F2–F4 (`slot --format` prints every reason) | pin `--format`; or the owner maps the type to a tone the format supports (`by_type`), lists `topics`, or adds the template |
| `FMT-INPUT ... no self_marker` | the tone has no marker for the language | the owner sets `tones.<tone>.self_marker` in `threads.json` |
| Every candidate `SLOTS: ...` | the writer returned post text, left out a key, or used the wrong slot names | rewrite to the slot-values line in the brief |
| `FMT-STRUCT ... other apps before the owner's` | the material names fewer than 3 (or more than 4) other apps | collect more material, or plan a plain pitch: the owner removes F1 from that product's formats, the agent deletes its unapproved `drafts/<id>.json` and `.candidates.json` (the draft holds the material), then runs `slot --file <that material> --type pitch` (a bare `slot` may pick newer material) |
| `render_image` names a missing icon or source | the icon isn't saved from its store page | the owner saves it to `kit/_others/<slug>.png` and logs the source |
| F2 fails `FMT-MEDIA ... media.proof` | the screenshot has no sidecar | the owner re-adds it with `--sidecar` stating the number |

## Never

- Write or edit `templates.json`, `formats.json`, `lexicon.json`, kit icons or plates so that a post passes.
- Paste post text into a format slot (F5's optional `post2` is the one exception), or edit rendered text by hand. Change the slot values and re-pick.
- Plan F3 without the owner asking for it with `slot --format F3`.
- Hand over a PNG you haven't opened, or one built from placeholder icons as final.
