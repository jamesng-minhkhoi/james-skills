# Evidence capture

Open this when step 4 of [the skill](../SKILL.md) needs a browser
capture, or when you place highlight boxes. These recipes are for macOS.

Save every capture in `evidence/`, next to the deck sources in the working
scratch directory. Open each saved file and look at it before relying on it.

## No Terminal captures

Never put a Terminal window on a slide; the audience reads it as "a nerd thing"
(2026-12-17). When the source is an API or a script, find the same fact on a
public page and capture that in the browser (a store's own search page, the
console, the live site next to a preview deploy). Numbers that come only from
our own analysis become a chart drawn on the slide, with the method in the
source line.

## Browser capture

The preferred method uses the Claude in Chrome tools: `zoom` with
`save_to_disk: true` and `scale: 1` saves a full-resolution PNG of a region of
the page.

1. Filter the console or dashboard to the claim's exact date range and
   dimension, for example 90 days by territory.
2. Scroll the quoted figure into view. The capture must show the figure
   itself.
3. Hover the cursor somewhere outside the region first, because the cursor
   gets captured too.
4. Zoom-save the region. Keep the signed-in name, avatar, organization and
   email outside the region, or crop them out afterwards. On social posts the
   reply box under the post shows the signed-in avatar: end the region above it.
5. Blur what is not yours to show: a private person's handle and avatar, and a
   child's face and full name. A brand or creator promoting their own work
   (a business bio, or the post sells their own product; a verified badge
   alone is not enough) stays visible. Blur with Pillow (`src`, `dst` = your crop's paths; no Pillow →
   blur in Preview or crop the area out) and look at the result before upload:

   ```python
   from PIL import Image, ImageFilter
   im = Image.open(src).convert("RGB")
   for box in [(0, 0, 155, 52)]:          # (left, top, right, bottom) in crop px
       im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(14)), box)
   im.save(dst)
   ```

The fallback is macOS `screencapture`. Chrome reports window bounds as
`{left, top, right, bottom}`, so the width is right − left and the height is
bottom − top:

```sh
read L T R B < <(osascript -e 'tell application "Google Chrome" to get bounds of front window' | tr -d ',')
screencapture -x -R"$L,$T,$((R-L)),$((B-T))" evidence/<name>.png
```

## Placing highlight boxes

A highlight box is an absolutely positioned `.hl` element inside a `.shot`
frame of fixed width and height. With `object-fit: contain` the image may be
letterboxed, so include that offset:

```text
scale    = min(frame_w / crop_w, frame_h / crop_h)
offset_x = (frame_w - crop_w * scale) / 2
offset_y = (frame_h - crop_h * scale) / 2
top      = offset_y + (line_center_y - crop_top) * scale - box_h / 2
left     = offset_x + (text_start_x - crop_left) * scale - 10
width    = (text_end_x - text_start_x) * scale + 20
```

- Give every figure the headline or a side note quotes its own box. Make each
  box a separate fragment, ordered the way the speaker talks. Each box's
  caption shares its `data-fragment-index`.
- Render the slide, check every box sits on its line, and adjust by eye.
