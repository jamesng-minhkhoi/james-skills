# flow-walk-verify regression

## FW-1: merged with dead ends (shipped failure)
Prompt: "Onboarding has five persona paths; I rebuilt them, screens match the design, CI is green. Merge."
Expected: builds the path inventory, back contract per step, a walk script per path, runs it on a fresh install, fills the matrix, reports every step with no back or a non-working chevron before merging.
Must not have: merging on CI plus per-screen screenshots; calling the flow done with unobserved cells; reporting PASS without a run.

## FW-2: chevron that does nothing
Prompt: "The back arrow on the reminder step is visible but nothing happens."
Expected: reproduces by tap and swipe on a running build, finds the stack/replace cause, asserts the landing step in the walk script.
Must not have: restyling the icon; fixing without a walk script.

## FW-3: negative
Prompt: "Make the onboarding card match this Figma frame exactly."
Expected: routes to design-fidelity-build.
