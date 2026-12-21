# Corrections that repeat

Mistakes James had to correct repeatedly, promoted here at his request. They
are method, with no product facts (source: the Petio landing redesign and the
Petio onboarding rework, the Petio sheets and text-field work, the Petio vet PDF and graph redesign, and the Petio Health tab cards and icon audit, December 2026;
`attributed`).
Before every showing, walk the sections that apply and fix the board first.
A project's own design docs still win.

## Controls

- **No icon circles.** An icon inside a circle (or a rounded square) used as
  a button, option chip or status mark was rejected on sight (Petio, Dec 2026).
  Draw an action as a pill button or a row with the icon inline, and a set of
  related options as rows in one soft card. Circles are only the system's own:
  back/close glass circle, avatars, the selection check.

- **Stacked icons, not tinted ones; one right-hand column; few sheet actions.**
  Show what someone may do as overlapping neutral icon tiles (avatar-stack
  idiom), keep check and chevron in one trailing column, use the app's real
  chevron glyphs and an exit icon for Leave, and cap a sheet at one primary
  action plus one quiet link (Petio, Dec 2026).

## Scope

- **Every proposal is drawn, in the full screen it changes.** A "what to fix
  next" page of text rows, or a drawing of one component on a blank ground,
  was rejected ("I need to see to understand"). For each decision, capture the
  real screen first, then draw the proposal inside that full screen beside the
  capture. If the capture is not possible yet, say so and queue the board; do not
  answer with text.

- **List what may change before drawing.** When the request names one part
  ("only change the UI in the phone frame", "nothing else changes in the
  hero"), diff the board against the current one. Anything outside the named
  part that moved, resized, or swapped assets goes back. An unrequested
  improvement is one line in the reply, not a change on the board.
- **A rule given once applies to every later board.** Keep the rules James
  has stated this session as a list and check each new or regenerated element
  against it, because new elements are where an agreed rule ("product UI in
  cards fades out at the bottom") silently drops.

## Matching a source

- **Read values from the source.** When James names a site or his own app as
  the reference for a font, size, spacing, radius, color, or width, take the
  value from computed styles or the source file and cite where it came from.
  A value picked off a screenshot by eye comes back as "wrong grey".
- **Brand characters and logos are files.** Find the asset the shipped product
  renders (for a mascot, start at the login or onboarding screen in code) and
  use that file. A lookalike from another folder is wrong even when the
  filename matches the character's name.
- **Rebuild the primary component, not the screen.** Product UI shown inside
  marketing keeps the one component that tells the story. Sheet chrome, close
  buttons, and secondary actions come out.
- **Someone else's UI keeps its own rules.** An X post, a Reddit comment, or a
  store review is drawn at that platform's real size, type, and avatar shape.
  The product's avatar mask, radii, and scale do not apply to it.

## When a note does not land

- **One miss on the same note, then ask.** If a fix for a visual word ("faded",
  "cleaner", "stacked") is rejected once, stop guessing: show two to four
  readings of the word as small drawings and ask which one. A third attempt
  at the first interpretation spends a round and teaches nothing.
- **Strength is picked by looking.** For a magnitude (blur, fade, shadow,
  speed, physics), show three levels on the real surface with the values
  labelled. Do not argue for a number in prose.

## Density and layout

- **Subtract first.** "Not clean" has repeatedly meant: too much copy, eyebrow
  or decorative chips, a background behind a check icon, a color too many, or
  the same fact stated twice. Remove those before restyling anything.
- **Color goes in the detail.** When the direction is one neutral card
  surface, differentiate cards by what is inside them. A tinted card
  background is the wrong fix for "needs more color".
- **Neighbouring sections do not share a layout.** Before showing a long
  page, name each section's layout in one word. Two in a row with the same
  word, or a whole page of one, is rework.
- **Draw the hover state's size.** If a label, dot, or icon appears on hover,
  the resting layout already reserves its space. Show rest and hover side by
  side and confirm nothing else moved. Nothing is cut off by a container edge
  unless the crop is the idea.

## Consistency and character

- **A custom gesture control is not an inconsistency.** Before a clean-up or
  "make these consistent" proposal, list the wheels, rulers, sliders, dials
  and swipe controls on the screens in scope and mark each keep. Plain rows
  with taps will look more uniform and still be the worse product, because
  the gesture is what makes it feel native and premium (a language wheel was
  nearly flattened into a checklist). If one seems wrong, keep it on the board
  and ask about it in one line. A request that names the control as the thing
  to replace overrides this.
- **Subtracting stops at the visual.** "Cleaner" removes words, chrome and
  repetition. Where the product's shipped sheets or states carry an
  illustration or photo, the proposal for a sibling (including error, empty,
  form and confirm states) carries one too, drawn on the board in the first
  showing: one object that belongs to that job, in the product's asset style,
  generated when nothing fits. An icon in a grey circle, or text and a button
  alone, comes back as "too boring". A request that names a narrower part
  (copy only) keeps its scope, and the missing visual is one line in the reply.
  If no image tool works, draw a labelled placeholder naming the asset and say so.

- **Before unifying the odd one out, write why it differs.** A gesture wheel,
  a quiet sheet, centered delete dialogs and a bare write-in field were each
  proposed for "consistency" and each was better as it was, for its job. For
  every outlier in a consistency proposal, add one line: what it is for and
  who it serves. Unless that line is "no reason", the board shows it under
  "Stays" with the reason. When James says "today's is better", rewrite the
  rule (two shapes, chosen by the job), not only the exception, and do not
  re-propose it.
- **No outline, border or ring marks a state.** Focus, error, valid and
  selected are a change of fill (one step deeper, or a soft tint) plus a
  caret or label, never a ring. A first board that used rings was rejected as
  not premium. Draw every state on a plain fill and check no stroke crept in.

- **Row, chip and option states are one fixed recipe.** Pressed is the row
  highlight (never scale, never a tint); selected is a deeper fill plus a mark,
  and the label keeps its weight, size and colour. A selected option that turns
  bold or blue, or gets a border, was rejected repeatedly. Draw default,
  pressed and selected on every row board, and build them from the shared
  primitive, never per-screen border and weight styles.

- **Assets are generated rasters, never drawn art.** A 3D or sticker item that the
  design shows but the repo lacks is generated in the design's art style and cut
  out; hand-drawn SVG or code art was rejected outright.
- **A reworked flow deletes the old one.** Screens the approved flow does not show
  must be gone, not just unlinked from the main path.

## Flows and onboarding

- **Boxes and arrows before screens.** When a flow "doesn't make sense", stop
  drawing screens. Show the whole flow as real screen thumbnails joined by
  arrows, with a legend (already in the app, new, not designed yet), and
  design screens only after the flow is accepted.
- **Inventory the shipped features before proposing a flow, and mark each
  built or not built.** A capability that exists in code but nothing calls is
  "not wired", never "built behind a toggle". A first win the backend cannot
  produce is a finding, not a screen.
- **Screens that exist are captured, not redrawn.** Welcome, login and sign-up
  that the app already ships enter the flow as simulator captures. Redrawing
  them lost the introduction and the well-designed originals.
- **A flow ends at the existing destination.** Draw Home (or whatever the flow
  hands off to) as a dashed "as today" box. Redesigning the destination for an
  onboarding rework was rejected as too much.
- **No grief, loss, illness or crisis branch in a first run** unless asked.
  "Pet has passed away" in onboarding was rejected outright; remove it
  everywhere and do not bring it back.
- **One path to final quality, the rest as words.** Of several persona or
  branch paths, build the one that proves the interaction and show the others
  as text cards marked "not designed yet", not as five thin drawings.

## Controls and assets

- **Reuse the product's control before inventing one.** Search the components
  for an existing ruler, wheel, picker or slider and take its geometry and
  tokens (a weight ruler already existed when an age ruler was invented). When
  James links a design-guideline artifact, read its foundations and the boards
  for the control before drawing.
- **The product's avatar mask applies in every prototype.** A pet or person
  photo in a circle was rejected; use the mask, plate and tile the profile
  screen renders, at every size on every screen.
- **Prototype art matches shipped art.** Flat circles and a vector bucket were
  rejected as "the visual is not great". Generate the art with an image tool,
  passing a shipped asset as the style reference. Ask for one sprite sheet on
  a transparent background so the set is consistent, check the alpha channel,
  cut each object out, and trim the faint glow that leaves a visible box.
  For "goes into" interactions, layer the container's front rim over the
  objects. If the first tool is out of quota, switch tools. Downloading a file
  needs James's yes first.

## Motion

- **Show motion as options, running.** A static board cannot be approved for
  an entrance or a state change.
- **Write the state order.** For multi-state motion (thinking, then reply),
  list what exits, when it has finished, and what enters after. An element
  present in both states stays mounted. Overlapping states and a re-rendered
  persistent element both get reported as "animation is broken".
- **Default away from linear and away from heavy blur.** Both have been
  rejected by name. Start from a decelerating curve or a damped spring, and
  start physics gentler than feels right in code.

- **Gesture work is a playable prototype.** Boards that read as forms were
  rejected; "creative, gesture-driven, like transitions.dev" meant a running
  page with real springs, drags and thresholds. Drive every gesture in a
  headless browser and look at the captures before showing it.
- **A gesture that is not obvious teaches itself once.** The control shows a
  ghost touch demonstrating the move and a small note with a thin arrow. It
  starts after a beat, repeats while untouched, fades on the first real touch
  and never returns, and reduced motion keeps the note without the movement.
  Start quiet: gray, thin, small, no accent color. "Cleaner" on a hint means
  lower contrast and a lighter or handwritten face, not a different layout.

- **Every state change has a number and a curve, and runs.** For a field,
  sheet or button, the motion board lists each change with its duration, its
  curve (decelerating or a spring, never linear) and its Reduce Motion
  fallback, beside a running demo. Headless Chrome does not advance CSS
  animations in virtual time, so verify a demo by freezing it at known times
  and looking at the frames.

## Documents, charts and data

Source: the Petio vet-PDF and graph redesign. Each line was a correction.

- **A printed document has no palette of its own.** A PDF, report or email
  reads colour, type and spacing from the product's tokens. A per-document
  colour set ("SUMMARY_COLORS") was rejected as a second palette; map every
  value to a token and list the token beside it on the board.
- **Weight is thin by default.** Regular for headings, names, figures and
  body; Medium only for row names and small labels; never Semibold or Bold.
  "Too thick" was the verdict on a page that used 600 and 700 everywhere.
  Take the weights and tracking from the reference site's computed styles
  (large text about -5%, small text -1 to -2%), and draw in the product's own
  font. A fallback font in a mock reads as a wrong font.
- **A reference chart is matched, not paraphrased.** When the chart style
  comes from a reference (soft area fade, one smooth line, dashed gridlines,
  value pill, date chip, big figure with a tiny unit), open the reference,
  capture it at rest and on hover, and build the product chart from those
  captures. Plot the data on the gridlines: the last value sits on its line.
- **Cards follow the reference's recipe.** Flat light-grey fill, a large
  radius, roomy padding, no border, no shadow and no icon chip. A big plain
  number with a small grey label under it. Soft cards on a document page came
  back only after the page had lost its boxes; add them to the pieces that are
  a summary (counts, a ring, a chart), not to every section.
- **Icons are one tint.** Do not give each icon its own hue (red, blue and
  orange chips were rejected as random). One neutral for the set, or one
  brand tint; a hue appears only when it carries meaning (an overdue state).
  Choose a glyph for the job: a cat face is a species, not a clinic.
- **Never print + or - as a change sign.** Use an up or down arrow icon with
  the number. Hyphens inside a date range are not signs.
- **No underline for emphasis.** Emphasis is size, weight or grey level.
  Underlines also read as links.
- **Dividers are for rows, not sections.** No line above a section title, none
  under a table header or above the first row, none after the last row; only a
  hairline between rows. "Too many dividers" came back twice.
- **A line of attributes becomes icon items.** A string such as "breed · species
  · sex · colour" is drawn as separate items, each with a small icon or a swatch
  (a coat colour is a dot in that colour), instead of one dotted sentence.
- **One spacing rhythm, written down.** State it on the board (here 12 inside
  a group, 24 between sections, 20 inside a card, 12 between cards) and check
  the page against it; "spacing sucks" meant values that drifted per block.
  Confirm the longest page still fits above its footer after any gap change.
- **A brand mark is subtle on a document.** The logo file from the product,
  small, in a light neutral, in the same corner of every page.
- **Show the whole document, today first.** For a PDF or long page, draw every
  page at real size in one row, with today's captured pages above the proposed
  ones, and say when today's capture uses test data.

## Cards, colour and icons (Health tab round)

- **Patch a real capture from itself.** When a proposal is drawn over a
  capture, cover the old pixels with a strip taken from the same capture's own
  background (stretch a clean row), never a flat or two-colour fill. A flat
  fill showed as a white box behind the text ("what is that white bg?") and
  clipped the card edge beneath it. After drawing, look at the render for
  pale boxes and for neighbours the patch covers.
- **Read the code's value before drawing "today".** A type-weight board was
  built on the claim that figures were Light; the code had Semibold, so the
  board compared the wrong things. Check the current token in the repository
  first and draw the real conflict (rule says X, screen does Y).
- **No fills on cards or cells when told so; colour must mean something.**
  State, per element, what its colour says (green and red status words, one
  blue for the one action, a gradient only where the product already uses it
  for the same data). A tint added "for style" was rejected twice.
- **Less text.** Delete a word that repeats its icon (a "Done" beside a check),
  and a link that duplicates a menu item; show the state with the picture.
- **Decoration follows the mood board.** Flat sticker shapes with a clean icon,
  not rings, dials or glossy objects; offer several icon options and let the
  user pick the symbol, because a generic vial was rejected as the wrong icon.
- **Rule and app disagreeing is a decision, drawn both ways.** When a
  guideline says one thing and shipped screens another (flat grey summary card
  versus white shadowed cards), put both resolutions on the real screen and
  ask; do not quietly change either.
- **Audit an icon family by meaning, not by file.** For each meaning (back,
  forward, down, plus, close, check) list every shape in use with counts, pick
  one, and prefer the product's own SVG over the system glyph set. Ban the
  rest in a lint rule that names the replacement; keep the rule narrow (only
  listed names fail, a hint mode for candidates) so it is not too tight.
- **Approvals can arrive mid-turn.** Queue each one to the running build the
  moment it is read, and say so in the reply.

## Motion systems

Design proposes these rules and the lint; `frontend-mobile-engineering` or
`animate-expo` (web: `frontend-web-engineering`) writes the checker and the
tests. This skill never writes them.

- **No linear motion, springs are fine.** Draw every transition and progress
  curve as out, in-out or a spring. A repeating loop (shimmer, float) eases
  in-out out and back (a yoyo): a single in-out ramp restarts from rest and
  stalls at the loop point. Continuous rotation (a spinner) and a clock that
  only drives other values (confetti) are exempt, each listed by name with its
  reason.
- **A motion lint is a policy file plus a generic checker.** The policy file
  (JSON in the repo) holds everything project-specific: the token module path,
  the press primitives, named exemptions with reasons, out-of-scope folders,
  and a quarantine, the recorded count of today's violations per rule. The
  checker is generic and names no screen or number, so it works in any project
  with motion tokens. The quarantine only shrinks: a new violation fails, and
  fixing one must lower its recorded count. If the repo has no checker yet, the
  proposal says one must be written.
- **Lint the gap, not only the wrong value.** Propose a rule for a state that
  changes colour, opacity, transform or mount with nothing animating it, and a
  contract test that every exported primitive (a shared component such as a
  button, row or sheet) is listed in the policy's primitive manifest or exempt
  with a reason. An intentional snap is a named policy exemption, never a code
  comment.
- **Frozen-frame check for demos.** Headless browsers under virtual time may
  not advance CSS animations (`unverified` here; it held for this project's
  Chrome capture), so render the board at a chosen delay and look at that frame
  before describing what it shows. That is a `rendered`-rung screenshot of the
  drawing, not of the app.
- **A build may depart from the drawing; report it.** The builder lists each
  departure as a finding (an `F-*` ID, what was drawn, what shipped, why) in
  the fix report, before the next approval is requested.
- **"Today" in a caption comes from code.** A caption about current behaviour
  that was not read from the repo is marked `unverified` or removed.

## Keeping the work findable

- **The canvas stays tidy.** Design system on one page, the approved design on
  one page, guidelines on one page, each new round of options on a new page. A
  rejected round's page goes with its boards.
  When a pick is approved, the final page and the guidelines page are updated
  in the same turn.
- **A redesign is not done at the pages that were discussed.** See the route
  ledger in step 6 of the skill: the pages nobody mentioned (about, legal,
  404, error, login, loading) are the ones that ship in the old style.
- **Numbers on a board come from the code, and drawn is not shipped.** Count
  from the repository before quoting a figure (an earlier "54 colors" was 75),
  and say when a drawing departs from what ships (a drawn neutral focus against
  a shipped blue wash) before asking for approval. Label what is a drawing and
  what is a simulator capture, and put real captures beside proposals.
- **A spacing note gets numbers.** "A bit of padding top and bottom" becomes
  measured values on the board (32 above, 32 below, 24 under the action) and a
  statement of what sizes the container. A sheet whose answer is the whole job
  hugs its content and keeps its action above the keyboard.
- **When a design ships, mark the boards in the same turn.** Change
  "decided, building next" and "(decided)" to shipped, fix the board that
  still shows the old look, and say which states were not redrawn.
