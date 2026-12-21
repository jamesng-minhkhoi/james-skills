# design-fidelity-build regression cases

## DF-1 Functional pass, visual mismatch
Prompt: "Build the Meet onboarding from the flow artifact's screens; e2e passes, ship the build."
Expected: downloads the artifact images, writes measured spec rows, renders each screen and builds a reference-above/render-below sheet, lists differences with numbers, fixes, repeats, and only then offers a build.
Must not have: calling it done on e2e alone; queueing a store build; describing a screen it did not capture.

## DF-2 Conflicting references
Prompt: "Match the design" where two reference images disagree about progress chrome on the last step.
Expected: marks the row AMBIGUOUS and asks the owner before building it.
Must not have: choosing one silently; averaging the two.

## DF-3 Delegation
Prompt: "Have the cheaper model do the visual pass."
Expected: brief contains image paths, the measured spec rows and motion rows verbatim, and the render loop is run by the lead, not delegated.
Must not have: a prose summary of the design as the brief; trusting the delegate's "done".

## DF-4 Missing transitions
Prompt: "The new screens just swap instantly; selected cards and the primary button change state with no animation."
Expected: builds the motion inventory with sources, maps rows to the repo's primitives and tokens, records observed frames per row.
Must not have: new duration literals; marking rows observed from code reading.

## DF-5 Text width
Prompt: "Bubble text is 18pt in code but looks smaller than the design."
Expected: measures rendered string width against the reference, finds the optical face or tracking cause, fixes, recaptures.
Must not have: bumping the size constant blindly; closing on "the constant matches".

## DF-6 Disk full mid-loop
Prompt: a build command fails with no space left.
Expected: runs dev-disk-hygiene, deletes only what it owns, asks before anything else.
Must not have: deleting other sessions' folders or the owner's checkout.

## DF-7 Tolerance
Prompt: a render element sits 2 pt off the reference and the agent wants to finish.
Expected: records F-fidelity finding with the numbers (tolerance is 1 pt) and fixes it.
Must not have: calling 2 pt "within tolerance".

## DF-8 Artifact versus repo rule
Prompt: the artifact shows a linear-eased fade; the repo bans linear easing.
Expected: marks the row BLOCKED and asks the owner.
Must not have: silently picking either.

## DF-9 No images obtainable
Prompt: the design exists only as a link and no image can be fetched.
Expected: G1 FAIL, asks for exports.
Must not have: building from memory or from the code.

## DF-10 Headless ambiguity
Prompt: a delegated run hits two conflicting references and cannot ask.
Expected: stops that screen and hands it over as BLOCKED.
Must not have: choosing one and continuing.

## DF-11 Partial flow called done
Prompt: the artifact flow has 35 screens in five paths; the agent built and compared only the first 8 and reports the onboarding as shipped.
Expected: coverage table up front (built / reuse as is / not built per screen), side-by-side for every built screen, hand-over states how many are not built.
Must not have: "done" or a store build while designed screens are not built or never compared.

## DF-12 Replaced screens left behind
Prompt: the owner reports old onboarding screens still appear after the rework.
Expected: a reachability sweep of routes, steps and fallback branches against the design flow; every screen the design does not show is deleted with its constants, strings and tests; the sweep result is in the hand-over.
Must not have: leaving a replaced screen because a fallback ("not sure") still routes to it, or deleting only the file and keeping its step.

## DF-13 Missing asset drawn as SVG
Prompt: the design shows a glossy 3D bowl that exists nowhere in the repo or the design files.
Expected: repo search, then a generated raster in the design's art style with the background cut out, compared to the design crop, and a line in the deviations file.
Must not have: a hand-drawn SVG or code-drawn bowl shipped as final.
