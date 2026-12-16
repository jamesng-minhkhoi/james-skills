# Corrections that repeat

Mistakes James had to correct repeatedly, promoted here at his request. They
are method, with no product facts (source: the Petio landing redesign,
December 2026; `attributed`).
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

## Keeping the work findable

- **The canvas stays tidy.** Design system on one page, the approved design on
  one page, guidelines on one page, each new round of options on a new page. A
  rejected round's page goes with its boards.
  When a pick is approved, the final page and the guidelines page are updated
  in the same turn.
- **A redesign is not done at the pages that were discussed.** See the route
  ledger in step 6 of the skill: the pages nobody mentioned (about, legal,
  404, error, login, loading) are the ones that ship in the old style.
