# Human feed: plan a week that reads as a person

Use this when the request is a week of posts, or "make the account feel like a
real person, not only promo". The artifact is a week plan (JSON) that passes
`scripts/feed_check.py`. A request for one post or one reply stays in the main
workflow and does not open this file.

Shared vocabulary: [ontology](../../_shared/ontology.md).

## Evidence

Measured on 5 indie app accounts on Threads, 2026-11-27, with 102–156 posts and
80–136 replies each. Posts were hand-labelled, 20 per account. Status:
`inferred`: two accounts read as a person, three read as a brand, a template
or a billboard. Raw data and handles live in the project's research folder,
not here.

| | Person-like (2 accounts) | The other 3 | Threshold set between them |
| --- | --- | --- | --- |
| Texture-type posts | 65%, 55% | 15%, 0%, 45% (mostly duplicated) | ≥ 50% |
| Pitch posts | 5%, 35% | 55%, 75%, 100% | ≤ 40% |
| Replies per post (same window) | 9.7, 4.7 | 1.2, 1.7, 3.0 | ≥ 4 |
| Duplicate post text | 0%, 1% | 0%, 18%, 50% | none ≥ 80% similar (40+ characters) |
| Uninvited stranger replies naming the product | 0%, 53% | 83%, 30%, 16% | not measured; house rule ≤ ⅓ |
| Content gates red in a back-test (20 posts + all scraped replies each) | 0; 3 (plug, engage-first, and one scrape artifact) | 4, 5, 5 | — |

Rhythm did not separate them: every account posted irregularly and skipped
about half the days. The difference is **what the posts are about** and **how
much the account talks with other people**. Product mentions in replies did
not separate them either: one person-like account plugs in half its replies
to strangers. The reply-plug rules below are therefore house rules taken from
SKILL.md step 5 ("useful contribution before any brand mention"), not measured
values. The thresholds are starting
values, not platform rules. Move one only with ledger evidence
(`learning-ledger.md`), and change this table and `feed_check.py` together.

## Post types

Every post has exactly one `type`.

| Group | Type | What it is |
| --- | --- | --- |
| texture | `life` | a small moment with no product in it |
| texture | `struggle` | something in progress and unresolved: a review rejection, a bug, waiting on approval |
| texture | `opinion` | a take on the craft or the industry, or a reaction to someone else's post |
| texture | `community` | thanking one specific user, resharing someone's work, a user's story, asking people to share |
| texture | `origin` | who is behind it and why, with a real stake |
| work | `proof` | own work with a small real number or screenshot |
| work | `craft` | how something was made; a decision and its reason |
| pitch | `pitch` | explains, lists, launches, links or asks for a download |

`life` posts never name the product (`HF-TEXTURE-CLEAN`). The other texture
types may: on the person-like accounts, origin, community and struggle posts
usually do. What makes them texture is that they tell a moment, not that the
name is missing. Fix a failing mix
by writing different posts, never by relabelling a pitch as texture: a label
that lies passes the script and still reads as an ad.

## Ask posts

An ask post is the owner's own question with no moment behind it ("how do you keep a habit going
on weekends?"). Its source is the owner's, like any other: material kind `ask`, logged by the owner
(`writer.py material add --kind ask`, one question with one `?`), so the source reads `ask 2026-11-30: <the question>`. The
agent never writes one.
- It is a `community` post, at most one a week (`HF-ASK-CAP`), so questions never stand in for the week's real moments.
- It claims no moment (`HF-ASK-NOCLAIM`, `PC-ASK-NOCLAIM`):
  - exactly one question;
  - no quote;
  - no number the question doesn't have;
  - no event marker ("yesterday", "a user told me", "hôm qua", "có bạn kể"). The lists are in `post_types.json` `ask.event_markers`; words already in the owner's question are allowed.
- Its image is optional.

## Workflow

1. **Collect the owner's material.** Ask for this week's notes, photos,
   screenshots, user messages, numbers, rejections and decisions. Every post,
   whatever its type, gets a `source` naming one of those and its date, e.g.
   `"owner screenshot 2026-11-30: 12 paid subscriptions"`. Only the owner can
   supply a source. The agent never writes one: a made-up moment, user, rejection
   or number is a fake persona with better grammar, and texture works only
   because it is true.
2. **Write the shape pass.** In a writer project (`threads.json` present), run
   `writer.py plan` instead of steps 2–3 ([writer.md](writer.md)). Otherwise fill `type`, `day`, `time`, `topic` and
   `source` for each post, and leave `"text": []`. When the composer has no
   Topic field, drop `topic` and set top-level `"native_topic": "unavailable"`
   instead. Plan at least 4 replies per post (`target`, `parent`, empty
   `text`). Shape rules: at least half the posts are texture, at most 40% are
   pitch, no two pitch posts in a row, at least one day off, hours vary, and
   no more than 2 posts per Topic. Chains (1/2 → 2/2) count as one post.
3. **Run the shape pass.** Run `python3 scripts/feed_check.py plan.json`.
   - **BLOCKED on HF-SOURCE** (no inputs, or a weak source): stop. Return the
     shape with every source empty and the list of moments to collect. Draft
     nothing.
   - **FAIL on a shape gate:** change the plan and rerun.
   - **NOT_RUN** on the text gates is expected at this point. Continue.
4. **Draft** each post with SKILL.md steps 4–4b in the account's voice. In a
   writer project, write each slot through [writer.md](writer.md) instead; this
   step's reply rules still apply. Keep
   texture posts short, and unresolved where that's true. On strangers'
   posts, react to what they made or said first. Name the product in at most
   a third of those replies, only after 25 characters of engaging, and never
   with a link: a plugged reply on a stranger's post reads as an ad slot.
   The exception is a parent that asked for apps ("drop your app", "which app
   for…?"). Mark that reply `"invited": true`. It may name the product and
   link it, but it still can't be pasted twice. On
   your own threads, answer the person and vary repeated answers.
5. **Run the full pass and the per-post gates.** Rerun `feed_check.py` until it
   returns `PASS`. Then run each draft through SKILL.md 4a (AI-tone) and the
   step-5 preflight. If the project has its own lint (for example a
   `threads_lint.py`), run that too. If it has none, record
   `project lint: NOT_RUN`.
6. **Hand over** the plan file, the `FEED:` verdict line, each draft's
   AI-tone and preflight result, and the sources the owner still has to
   confirm.
   Give each post an `image:` line (a file you opened) or a `capture:`
   checklist, by the rules in [media.md](media.md#the-media-step-writerpy-media).
   Without a `threads.json`, add `formats: NOT_RUN (no writer project)`.

## Gates (feed_check.py)

Exit codes: 0 `PASS`, 1 `FAIL`, 2 `BLOCKED` or `NOT_RUN`. A gate the run never
reached prints `NOT_RUN`, never `PASS`.

| ID | Pass | Red when |
| --- | --- | --- |
| HF-INPUT | input | unknown `type` or `target`, `text` not a list, unreadable `time` → `BLOCKED` |
| HF-SOURCE | shape | a source is empty, a placeholder, "none", "n/a", says it was invented or made up, or lacks a material word and a YYYY-MM-DD date → `BLOCKED`. Whole words only, so "inventory" passes |
| HF-MIX-TEXTURE | shape | texture-type posts under 50% |
| HF-MIX-PITCH | shape | pitch posts over 40% |
| HF-PITCH-RUN | shape | two pitch posts in a row |
| HF-REST | shape | posts on all 7 days |
| HF-CLOCK | shape | over 60% of posts in the same hour ("9:00" and "09:05" count as the same hour) |
| HF-TOPIC | shape | more than 2 posts in one Topic; `NOT_RUN` if any post lacks a `topic` and the plan has no top-level `native_topic: unavailable` |
| HF-REPLIES | shape | fewer than 4 planned replies per post |
| HF-ASK-CAP | shape | more than one ask post (source `ask <date>: ...`) in the week |
| HF-TEXTURE-CLEAN | full | a `life` post names the product (house rule) |
| HF-ASK-NOCLAIM | full | an ask post with more or fewer than one `?`, a quote, a number not in its source, or an event marker not in its source |
| HF-REPLY-PLUG | full | over a third of uninvited stranger replies name the product (house rule) |
| HF-REPLY-ENGAGE-FIRST | full | an uninvited stranger reply names the product in its first 25 characters (house rule) |
| HF-REPLY-LINK | full | a URL or bare domain (`bit.ly/x`, `example.org`) in an uninvited stranger reply |
| HF-DUP | full | two posts, or two stranger replies (invited or not), both 40+ characters, are ≥ 80% similar |

`HF-DUP-OWN` is a check, not a gate. It reports the same answer given on your
own thread and doesn't block, because answering one FAQ the same way is
support.

`HF-SOURCE` catches empty and obviously fake sources. It can't prove a moment
happened, so step 1's rule stands: only the owner supplies sources.

## Never

- **Seeding**, i.e. posting as an "unaffiliated user who found the app". It
  works only while the affiliation stays hidden. Once it's found, every real
  post on the account loses credibility. Meta's Community Standards also have
  an "Inauthentic Behavior" section (`unverified`: not re-checked 2026-11-27).
- Pasting the same reply under strangers' unrelated posts.
- Reposting a struggle post. A duplicated vulnerable post reads as a tactic.
  The script sees one week only, so check last week's plan by hand.
