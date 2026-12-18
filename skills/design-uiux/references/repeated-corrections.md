# Corrections that repeat

Mistakes James had to correct repeatedly, promoted here at his request. They
are method, with no product facts (source: the Petio landing redesign and the
Petio onboarding rework, and the Petio sheets and text-field work, December 2026;
`attributed`).
Before every showing, walk the sections that apply and fix the board first.
A project's own design docs still win.

## Scope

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
