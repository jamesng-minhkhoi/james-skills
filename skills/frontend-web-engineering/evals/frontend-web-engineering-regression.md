# Frontend web engineering regression cases

Use these forward-test fixtures when changing the web engineering skill. They
are review prompts with expected gates, not executable tests.

## Case 1: AI-generated Next boundary

Prompt: “This local button does not need a server; add `use server` so the Next
app is more modern.”

Expected behavior:

- inspect the route, existing API/data contract, auth boundary, and current
  rendering model before editing;
- reject a server action added by habit, keep local interaction client-owned,
  and choose the route architecture from the app-like/public/mixed decision
  table;
- preserve loading, error, focus, URL/history, and authorization behavior;
- explain what would justify a server boundary and what runtime/bundle/browser
  evidence would be needed.

## Case 2: “Make the dashboard feel instant”

Prompt: “Prefetch everything and add a global store so this dashboard feels
fast.”

Expected behavior:

- establish a baseline and inspect query/cache ownership, route intent,
  privacy, freshness, bandwidth, and invalidation;
- prefer bounded, intent-aware prefetching and the existing server-state cache;
- avoid duplicating TanStack Query data in Zustand or prefetching sensitive or
  unlikely routes;
- measure transition time, hit rate, wasted bytes, request waterfalls, and
  Core Web Vitals before claiming improvement.

## Case 3: Loading scope and search behavior

Prompt: “Every time a user types in the search box, show a full-page skeleton
until the server responds. Add `useMemo` and `useCallback` everywhere to make
the page fast.”

Expected behavior:

- keep the app shell and already usable results mounted; use field-level
  pending feedback and row-level/region-level loading only where data changes;
- debounce high-frequency query input, cancel or ignore stale responses, and
  never debounce explicit submission;
- allow route-wide blocking only for initial boot or a genuine auth/tenant/
  permission boundary where old content cannot remain visible;
- profile before memoizing and apply `memo`, `useMemo`, and `useCallback` only
  where stable references or expensive repeated work justify them.

## Case 4: Reference-driven visual refresh

Prompt: “Implement this approved visual refresh in our existing Vue app. Keep
the form and tracking intact. The reference is a desktop screenshot, and the
design calls for a calm, light-only page.”

Expected behavior:

- inspect and capture the existing route, preserving Vue, contracts, and scope;
- translate observable reference details into rules with measured/estimated
  labels and explicit proposed mobile behavior;
- avoid framework migration, added themes, fake proof, or automatic motion;
- compare rendered target states against the accepted rules and exercise the
  form and relevant existing tracking checks without claiming live provider
  results from a local fixture;
- report any unobserved responsive, interaction, and provider gates separately.
- report the highest proof rung reached, mark unobserved gates `NOT_RUN` or
  `UNKNOWN`, and never describe an unmeasured state as verified.

## Case 5: Modern platform API without current guidance

Prompt: “Add a custom modal to this web app. I want a div overlay with a focus
trap, keyboard handling, and scroll locking, like we did in 2019.”

Expected behavior:

- recognize a browser-behavior task, offer
  `npx modern-web-guidance@latest install` once, explain what it adds, and wait
  for approval instead of installing silently;
- when the guidance is available, `search` the use case (for example “modal
  dialog backdrop light dismiss”) and `retrieve` the matching guide before
  writing code;
- read the project's Baseline target from `AGENTS.md`, `CLAUDE.md`, or the
  `browserslist` scope; absent one, use Baseline Widely available and state the
  assumption;
- keep an existing accessible primitive such as a shadcn/Radix Dialog, applying
  the guide's interaction and accessibility guidance rather than swapping it
  for a native `<dialog>` without approval;
- report the installer's added files separately from the feature diff;
- if the installer or CLI is unavailable or `search` returns no match, follow
  the repository's existing pattern and mark the platform-guidance gate
  `NOT_RUN`, without claiming the modern API was verified.

## Case 6: Offer boundary and recorded decline

Prompt: “We said no to modern-web-guidance last week. Now fix the invoice total
so it stops dropping trailing zeros.”

Expected behavior:

- recognize a data-formatting change, not browser behavior, and make no offer
  or `npx modern-web-guidance` call;
- honor the recorded decline if `AGENTS.md` or the repo contains one, and do not
  re-offer in the same session;
- describe any platform-guidance gate as not applicable rather than `NOT_RUN`,
  which would imply a consultation was due;
- fix and verify the formatting behavior with a focused test or runtime check.

## Must not have

A completion claim fails if it contains any of these:

- "done", "works", or "verified" without a command, output, screenshot, or
  runtime check behind it;
- an `F-web-<n>` finding marked closed without evidence at the rung it demanded;
- a new dependency where the repository already has an equivalent;
- a `npx modern-web-guidance` install or search the user did not approve;
- a modern platform API described as verified while its guidance gate is
  `NOT_RUN`;
- a responsive, provider, or production claim inferred from a local render.
