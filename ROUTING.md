## James skills: routing

Skills load on demand from their descriptions; this is the order and the
boundaries between them. Pick the smallest skill that covers the request.

**Product work runs decide → design → build → audit: what to build gets decided
before what it looks like.**

| Phase | Web | Mobile |
|---|---|---|
| Design (specs, flows, handoff; no product code) | `design-uiux` | `design-uiux` |
| Build (code, tests, runtime proof; no design decisions) | `frontend-web-engineering` | `frontend-mobile-engineering` |
| Audit (evidence and findings; no fixes unless asked) | `audit-uiux-web`, `code2flow` | `audit-uiux-mobile`, `audit-mobile-store-submission`, `code2flow` |

- Skip design when the request is a bug fix or the design already exists.
- Implementing mobile UI from an approved design (images, prototype, Figma) so it matches exactly, with the transitions the design defines and a side-by-side proof loop, routes to `design-fidelity-build`; `animate-expo` builds motion the owner then specifies, `frontend-mobile-engineering` owns data and native work. Proving a whole flow works (every path, step, back and swipe-back on a running build; dead ends, stale screens) routes to `flow-walk-verify`.
- Low disk during Xcode, simulator, Maestro or agent-worktree loops routes to `dev-disk-hygiene`: it auto-removes orphaned or regenerable artifacts and asks before anything else.
- Route-graph extraction, Mermaid user flows, PRD-vs-code drift checks, and 11-heuristic structural UX gap scans route to `code2flow`.
- Problem briefs, specs, PRD writing, prioritization, and post-launch metric readouts route to `product-discovery`; it produces no screens or code.
- UI built/changed in this session, pre-release, or user-requested reviews audit via the `auditor` agent; interface copy routes to `content-design`; a new or restructured skill routes to `skill-authoring`, and a finished change is reviewed by `skill-reviewer` before commit. Globally installed book skills (`refactoring-ui`, `web-typography`, `design-everyday-things`, `ux-heuristics`, `microinteractions`, `ios-hig-design`, `top-design`, `lean-ux`) are not routes: requests matching their triggers ("HIG compliance", "font pairing", "Awwwards quality") go to `design-uiux` to design, the `auditor` to review, or the `frontend-*` skill to build, and design-uiux's gates own the rules; their 0–10 scores never stand in for a verdict.
- Audit findings come back as a list keyed by `F-*` ID; fixing them is build work and returns a fix report.

**Motion and UI craft** (emilkowalski/skills imports, MIT — see NOTICE; they
keep upstream vocabularies, map HIGH/MEDIUM/LOW → ontology P1/P2/P3 at handoff).

- Building motion routes to `animate` (web) or `animate-expo` (Expo; owns feel/motion — data, routing, state plumbing stays in `frontend-mobile-engineering`). Dropped frames on web route to `animation-performance`; phone-web platform tells (safe areas, hover, tap lag) route to `mobile-native`.
- **transitions.dev** (third-party, installed globally with `npx skills add Jakubantalik/transitions.dev -g -s transitions-dev -s transitions-polish`, and never vendored here: its license forbids republishing the collection). Routing:
  - Adding a catalogued web transition to a component (dropdown, modal, toast, tooltip, tabs, accordion, toggle, checkbox, success, error shake, skeleton, AI-thinking text, label swaps, or a number the *data* changes) routes to `transitions-dev`, which pastes the snippet verbatim. `transitions-polish` gets only explicit token/duration consistency scans ("tokenize my animations", "align to the motion tokens"); "feels off" tuning stays in `animate`, a codebase motion audit in `improve-animations`, and a diff review in `review-animations`, even where upstream's triggers overlap. Design names the slug from design-uiux `references/transitions-catalog.md` and never pastes code. Expo ports the behavior through `animate-expo`, because upstream is CSS-only.
  - A number the *user* changes (a total, price, or filtered stat) is built by `frontend-web-engineering` from design-uiux `references/library/signature-motion/06-digit-pop-in.md`, never from upstream `02-number-pop-in.md`, whose drivers draw ghost digits and snap on shrinking values.
  - Never run upstream's Refine tool (`npx transitions-refine live`, from its README; `--llm` installs the Cursor CLI) unless asked. `transitions-ui-generation` is deliberately not installed.
- Motion passes: `improve-animations` (codebase audit with plans), `find-animation-opportunities` (where motion helps). User-invoked only: `review-animations`, `emil-design-eng` (polish review), `break-ui` (worst-case data), `pick-ui-library`, `prototype`. General UI audits still go to `audit-uiux-web`/`auditor`; smallest skill wins. `apple-design` informs gesture UI; `animation-vocabulary` names effects; `ask-sonner` covers Sonner; `write-swift` covers Swift 6. Design-phase motion contracts stay in `design-uiux`.

**Security and growth.**

- `offensive-*` web attack skills (SQLi, XSS, SSRF, SSTI, XXE, IDOR, upload, RCE, deserialization, races, smuggling, redirects, pollution, GraphQL, WAF, logic) fire only for targets the user is authorized to test; confirm the scope before the first probe. Reviewing/fixing one's own code is build work, not offensive testing.
- Social engagement routes to `x-engagement` (X); multi-slide visual photo carousels route to `social-carousel`; social post copy on other platforms (LinkedIn, Instagram, TikTok captions, Threads, Facebook, Bluesky, YouTube) routes to `social-copy`, which owns the deterministic anti-slop lint; campaign syndication routes to `viral-distribution` (phone farms, bots, and AI-avatar slop refused). Buffer queue, drafts, channel settings and Insights route to `buffer`; the copy still routes to the platform skill.
- Product promo videos, UI walkthroughs, social reels, and reference-video recreations route to `product-video`; playful animated icon stickers (isometric, Lottie-style) route to `fun-isometric`; static store screenshot sets per display size route to `app-store-screenshots`.
- Research that must survive trust review routes to `knowledge-builder`; cross-account studies of which post formats, topics or timing beat an account's normal post route to `content-analytics`; editorial diagrams and `.drawio`/Mermaid redraws route to `diagram-design`; SEO/AEO/GEO, `llms.txt`, 12-section READMEs, and launch pages route to `seo-aeo-geo`; 3D modeling, CAD, and Blender turntables route to `blender-3d-studio`; CV/resume tailoring, job evaluation, and offer walks route to `cv-and-career-ops`; progress/report slide decks about work already done (evidence screenshots, before→after, standalone slides) route to `report-deck`; written evidence reports (test, incident, release, audit write-up; Confluence look, PDF) route to `make-report`.
- Nothing is published, scheduled, or sent without explicit approval in the
  current conversation.

**Vocabulary.** Proof: `declared < rendered < interactive < connected <
failure-tested < device < production`. Gates: `PASS | FAIL | BLOCKED | NOT_RUN`.
Deliverables: `READY | READY_WITH_CONDITIONS | NOT_READY | UNKNOWN`. Unobserved
is `NOT_RUN`/`UNKNOWN`, never pass; an unmarked claim is `unverified`. Full
ontology: `skills/_shared/ontology.md`.
