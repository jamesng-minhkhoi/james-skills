# Slides artifact mechanics

Open this at step 1 of [the skill](../SKILL.md) when a reference deck exists.
Otherwise open it before writing the first slide. Open it again when CSS or a
fragment does not behave.

The artifact server's `guide` tool and the slides type's own instructions win
over this file if they disagree.

To read a deck, call `list_files`, then call `read_file` on
`project/deck.json`, `project/deck.css` and the slide files you need.
## Files

- `project/deck.json` holds `order`, the list of slide ids, and `sections`,
  each a `{description, start}` pair. Removing an id from `order` hides that
  slide. Also list its file in `remove` so no stale file is left behind.
- `project/deck.css` is shared by all slides. Append to it, but `grep` for a
  class name before adding it: an old rule with the same name, such as
  `.phone`, `.st`, `.ph` or `.fn`, silently restyles your new slide.
- `project/slides/<id>.html` holds exactly one `<section id="<id>">`. The
  speaker notes go in an `<aside>`, which must be the section's last child.

## Canvas rules

- The canvas is a fixed 1920×1080 with 128px padding. The `.foot` line sits in
  one row pinned near the bottom.
- The minimum font size is 24px.
- Keep each slide under about 200 elements, and under 24 absolutely
  positioned children in any one container.
- Inside SVG charts, use positioned HTML labels rather than SVG `<text>`, so
  the labels scale and stay at 24px or larger.

## Motion

- `@keyframes` animations play when a slide arrives. Stagger them with a
  `--i` custom property, e.g. `animation-delay: calc(var(--i) * 120ms + 200ms)`.
- Click steps use `class="fragment" data-fragment-index="N"`, and
  `.fragment.visible` is the revealed state. Each click restyles only its own
  fragments, so give a highlight box and its caption the same index.
- The editor, and jumping to a slide with `#slide-N`, show every fragment at
  once. To test click steps, use present mode and the arrow keys.

## Images

- Upload captures with `upload_asset` and reference each one as
  `/_blob/<id>` in an `<img>`.
- A CSS `background: url(/_blob/…)` may not load, so use an `<img>`, with
  `object-fit` and a mask if needed.

## Uploading

- To create a deck, use `create_from_type` with the type that `guide`
  (intent `slides`) names.
- To republish an existing deck, call `publish_files` with `mode: "patch"`.
  Pass `base_version` (the live version), and list deleted slide paths in
  `remove`.
- The page can save versions of its own. If a conflict names a newer live
  version, retry on that version and tell the user their own page edits may
  need re-applying.
- When telling the user about a private artifact, say "updated", not
  "published". Sharing it is the user's call.
