---
name: flow-walk-verify
description: Prove a multi-screen mobile flow works end to end by walking every path, every step, forward and back, on a running build, before calling it done or merging. Use after building or changing onboarding, a wizard, checkout or any flow with branches, and when users report "can't go back", dead ends or a broken screen. Not for pixel match to a design (→ design-fidelity-build), writing the app code (→ frontend-mobile-engineering), or independent review (→ auditor).
---

# Flow walk verify

A screen that looks right and a flow that works are different claims. This skill
produces a walk matrix: every path x every step x forward, back, swipe-back and
interruption, each cell observed on a running build. Unit tests, per-screen
screenshots and one happy-path e2e never stand in for it.

Shared vocabulary: [ontology](../_shared/ontology.md). A cell is `NOT_RUN` until a
build was driven through it; a flow is at most `interactive` until every cell is
observed.

## When NOT to use

- Matching pixels and motion to a design → `design-fidelity-build`.
- Writing or fixing the code → `frontend-mobile-engineering`.
- Independent review of the result → `auditor`.

## Workflow

1. **Path inventory.** From the route/step registry and the code that calls
   `next`, `back`, `replace`, `push`, list every entry point, every branch (each
   persona, option, "not sure", "skip", "I already have an account") and every
   exit. Output: a table of path -> ordered steps with route names and testIDs.
   A step you cannot reach is a finding, not a skip.
2. **Back contract per step.** For each step write what back must do (previous
   step, state kept) or why none is allowed (entry, a side effect already
   committed). Check the navigator for `gestureEnabled: false`, a `null` back
   handler, `replace` calls and `router.canGoBack()` guards; each is a suspect.
   A step with no back and no written reason is a finding.
3. **Write the walk as a script.** One Maestro (or equivalent) flow per path that
   at every step: asserts the step's testID, taps the back control, asserts the
   previous step's testID, swipes from the left edge, asserts again, then goes
   forward and asserts state was kept. Add testIDs where missing. Commit it with
   the change.
4. **Run on a fresh install.** Clear state, a release-like build, the owner's
   simulator device. Confirm the installed bundle is yours (another worktree can
   overwrite a shared simulator). Capture a screenshot at every step; build a
   contact sheet per path and look at it, since an assertion can pass on a
   broken layout.
5. **Interruptions.** At least once per path: kill and relaunch mid-flow, rotate
   nothing, background and return, deny a permission, go offline, double-tap the
   primary action. Resume lands on a valid step, never a blank screen or a
   repeated side effect.
6. **Matrix and hand-over.** Fill the matrix below from observation only.

| Path | Step | Forward | Chevron back | Swipe back | Lands on | State kept | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Gates

| Gate | PASS | Known failing input |
| --- | --- | --- |
| W1 coverage | every path in step 1 has a walk script and a matrix row per step | a persona path never walked |
| W2 back | every step has a working back or a written reason | route with `gestureEnabled: false` and no chevron |
| W3 no dead end | from any step the user can continue, go back or skip | scan screen with neither back nor skip |
| W4 no stale screen | no screen outside the approved flow is reachable | old generic form still routed |
| W5 layout | contact sheet of each step looked at, no overlap or empty void | button jammed under a bubble |
| W6 resume | relaunch mid-flow lands on a valid step | blank screen after kill |

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| "Tested" but owner finds dead ends | only forward happy path run | run the matrix; back is half the flow |
| Chevron shown, tap does nothing | `router.back()` with no previous route (replaced or reset stack) | assert the landing step; fix stack, not the icon |
| Swipe back skips a step | native gesture leaves a route that holds in-screen steps | disable it and route back through the screen's own handler |
| Passes locally, wrong on device | shared simulator holds another build | check the bundle before every run |
| Merged with unverified items | green CI read as proof | CI is not the matrix; unobserved cells stay `NOT_RUN` |

## Hand-over

```text
PATHS: <n walked of n listed>
MATRIX: <table above, or its location>
SCRIPTS: <files>
FINDINGS: <F-* with step and evidence>
NOT_RUN: <cells not observed, with why>
```

## Changing this skill

Start from a flow bug that shipped. Add the eval case first, then the gate it
would have tripped.
