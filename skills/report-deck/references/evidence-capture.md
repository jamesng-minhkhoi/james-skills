# Evidence capture

Open this when step 4 of [the skill](../SKILL.md) needs a Terminal or browser
capture, or when you place highlight boxes. These recipes are for macOS.

Save every capture in `evidence/`, next to the deck sources in the working
scratch directory. Open each saved file and look at it before relying on it.

## Terminal capture of a live query

Use this for numbers that come from an API, a script or a saved data file.

1. Write a short script whose **first line is `clear`**. That wipes the "Last
   login" line and the first prompt from the new window. If you want a window
   title, set it next, for example `printf '\e]0;Title\a'`. The script then:
   - prints a dated comment line;
   - prints the real command;
   - runs that command and prints its output;
   - prints counts from the saved files.

   Its **last line is `sleep 60`**, so no prompt appears after the output.
2. Run the script in a new Terminal window and capture that window by its id:

   ```sh
   osascript <<'EOF'
   tell application "Terminal"
     set w to do script "bash /abs/path/show.sh"
     delay 1
     set font size of current settings of w to 17
     set number of rows of w to 34
     set number of columns of w to 92
     activate
   end tell
   EOF
   sleep 6
   WID=$(osascript -e 'tell application "Terminal" to id of front window')
   screencapture -x -o -l "$WID" evidence/<name>.png
   osascript -e 'tell application "Terminal" to close front window'
   ```

3. Crop off the title bar, which shows the account name, and any blank rows
   above the output. On a Retina screen the title bar is about the top 64px.
4. Open the cropped PNG and check two things:
   - No `user@host` line, "Last login" line or account name is visible.
   - Every line the slide quotes is visible.

   If either check fails, fix the script or the crop and capture again.

If `screencapture` writes a black image, Terminal does not have Screen
Recording permission. The Evidence gate is then `BLOCKED`. Ask the user to
grant the permission, and never substitute a mock.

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
   email outside the region, or crop them out afterwards.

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

- On terminal text, keep `box_h` under about 1.4 × the scaled line spacing so
  each box covers only its own line.
- Give every figure the headline or a side note quotes its own box. Make each
  box a separate fragment, ordered the way the speaker talks. Each box's
  caption shares its `data-fragment-index`.
- Render the slide, check every box sits on its line, and adjust by eye.
