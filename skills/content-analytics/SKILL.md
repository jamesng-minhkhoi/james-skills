---
name: content-analytics
description: Find which social post formats, hooks, topics, media and timing beat an account's normal post, from a sample of public or exported posts across accounts, or one account's own export. Use for "which post formats go viral on Threads", "do parenting apps differ", "what are competitors posting", or "classify posts to find insights". Not for distribution campaigns (→ viral-distribution), Buffer Insights (→ buffer), competitor features or store listings (→ product-discovery), source packs (→ knowledge-builder), or slides (→ report-deck).
---

# Content Analytics

This skill turns a sample of social posts into a results table: which post
features beat the same account's normal post, how often they produce a
breakout, and whether that differs by group. The artifact is a dataset, an
analysis file, a results table and example posts that `report-deck` can
present.

Shared vocabulary: [ontology](../_shared/ontology.md). Every result from one
study is `inferred`, maturity anecdote, until a second study repeats it; a
result whose range touches 1× is still `inferred`, with that limit written
beside it. Terms used with report-deck (which says "units held in / units tested"): **won / tested** (accounts where the
feature beat the account's normal post / accounts with enough posts to test)
and **the interval** (90% bootstrap range over accounts). Rules for reading an
interval are in [method details](references/method.md#reading-a-result);
open them at steps 6 and 8.

## When to use / when NOT

Use it when the question is "what works" across accounts: formats, hooks,
pictures, video, topics, events, timing, or group differences such as
parenting apps against other apps.

One account's own export ("which of our formats beat our normal post?")
also lands here, on the **one-account branch**: the effect is median lift
with the feature ÷ median lift without, from that account's posts; the
interval is bootstrapped over posts, not accounts; features need 5+ posts
each way; no won / tested is shown; every result is labelled "one account".
The Sample gate and the account counts in the Effect gate do not apply.

| Request | Owner |
| --- | --- |
| Planning a clipping, UGC or slideshow campaign | `viral-distribution` |
| Our own channel's queue, drafts or Insights screen | `buffer` |
| Did a shipped product feature move a metric | `product-discovery` |
| A research pack with frozen sources and quoted claims, or a trust review of one | `knowledge-builder` |
| Slides presenting the results | `report-deck` |
| Writing the posts | `social-copy`, `x-engagement` |

## Workflow

### 1. Write the questions, the measure and the access

Write `questions.md` before collecting anything:

- The reader's questions, the user's own included ("do parenting apps differ
  from other apps?", "why no videos?").
- **Unit:** one post opener (part 1; no replies or reposts), 3–90 days old.
- **Outcome:** engagement = likes + replies + reposts + quotes, after the
  cleaning in step 4. Views per follower is a different measure; never mix
  it with engagement ratios under one ×.
- **Groups:** name each by who posts, so no two can be misread (a group of
  people posting about their own kids is "Real parents", not "Parents",
  beside "Parenting apps").
- **Languages** to search and label.
- **Access:** how posts will be collected (the user's logged-in browser, an
  export, an API) and which labelling model and key the user approved. If the
  user named none, ask; never search the machine for keys or guess an
  endpoint.

### 2. Draw the sample

1. Named accounts: the anchors the user cares about, labelled as hand-picked.
2. A random draw: search the platform with 10+ audience queries in each
   language, pool the authors, and draw with a fixed seed. Save
   `sample.json` with the queries, the seed and who was drawn.
3. Keep accounts with at least 8 openers in the window. Record how many were
   drawn and how many kept.

A sample of only named accounts is biased toward winners; the method slide
must say how the sample was drawn.

### 3. Collect

Use the collection method approved in step 1. Save raw JSON per account with the fetch time, under
`raw/`. Keys stay in the system keychain, never in a file. Collect what the
features need: text, media type (video, carousel, photo, text), carousel
size, thread position and length, link, topic tag, poll, quote, timestamp,
counts, thumbnail URL and alt text.

### 4. Clean the outcome

- **Self-replies:** some platforms count the author's own follow-up parts as
  replies to part 1. Open three threads and compare the reply count with the
  replies from other people you can see; if the count is higher by the number
  of extra parts, subtract them. Subtract thread length − 1 from replies,
  and check: no thread has fewer replies than its own extra parts.
- Per account, take the median engagement of its openers; each post's lift =
  (engagement + 1) ÷ (median + 1).

Output: `posts.csv`, one row per opener, with account, group, followers and
lift.

### 5. Label every feature

Label in this order, cheapest and most reliable first:

1. **Measured features** from the raw fields and text: media type (video is
   its own feature, separate from what its thumbnail shows), carousel,
   thread, link, tag, poll, quote post, caption length, number or question
   in the first line, list lines, emoji, hashtags, language, weekday.
   **Hooks** are the first line's form: number, question, "POV", "how
   to", list promise, confession, or plain statement. Label them by rule
   where a pattern fits, and with step 5.3 where it does not.
2. **Pictures:** Claude sorts thumbnails by eye from shuffled contact sheets,
   then re-labels 60 at random blind. Use the picture labels only if they
   match at 85%+; report it as consistency of one labeller, not accuracy.
3. **Model labels** (post job, hook, topic, event tie, sub-topic): first,
   Claude labels 40–60 posts, spread across groups and classes, blind, and
   saves them. Then run the labelling model from step 1 on the same posts.
   Use a question only if it matches on 80%+; otherwise merge the classes it
   confuses and rescore, or drop it. A dropped question is reported as
   `NOT_RUN` with its match rate, and no chart is drawn from it. Send the
   model text only, with handles and links stripped. Record the model id,
   the match rate and the cost.

Open [method details](references/method.md) for the label sets that worked
and the check script shape.

### 6. Measure each feature within accounts

For every feature, and for every group:

- **Effect:** for each account with 2+ posts with the feature and 2+ without,
  median lift with ÷ median lift without. Report the median over accounts,
  accounts where it won / accounts tested, and a 90% bootstrap range over
  accounts (2,000 draws, fixed seed).
- **Breakout rate:** share of the feature's posts at 3× or more, beside the
  same accounts' other posts.
- **Too few:** under 5 tested accounts → "too few", never a number.
- **Prevalence:** share of posts per group, so a strong but unused feature
  shows up as an opening.
- **Combinations** (job × picture) only with 15+ posts.

Output: `analysis.json` and `features.json`, written by a script. Read each
interval with the rules in [method details](references/method.md#reading-a-result).

### 7. Stress-test before writing results

- Likes only instead of engagement: does the result hold?
- Drop each account's best post: does it hold?
- Size: do groups differ in followers? Say so beside any group comparison.
- Hand-picked groups: write "hand-picked, may not hold for the group" beside
  their cells.
- Every number in the results traces to a file and a line of the script.
Cross-account studies run every check below. The one-account branch runs
only the model and reach checks, and tags from those.

- **Model:** log(engagement + 1), demeaned within account, with every
  feature plus post age; exponentiate each coefficient and its 90% range
  (cluster bootstrap over accounts) into ×.
- **Reach:** read view counts from the rendered post pages for 300–400
  posts across 30+ accounts, drawn with a fixed seed. Score views as step 6
  scores engagement, and report engagement for the same posts beside them,
  because a non-random view sample can flatter one.
- **Who it applies to:** split each effect by follower tercile and by
  language; mark the tier the user's own account sits in. Follower count
  cannot bias a within-account comparison; it changes which results apply.
- **Topic tags:** group tags into the audience's niche (for example
  parenting), the poster's own field (for example tech), and broad feeds
  (viral, food, memes). Print every list, non-English tags included, before
  scoring. Check how often tagged posts are also threads, and re-score with
  all threads left out.
- **Posting volume:** posts per week = openers ÷ days between the newest
  and oldest in the read. First re-read, scrolling, any account whose read
  covers under 30 days; a capped read inflates busy accounts. Model
  per-post engagement on log rate, log followers and segment across
  accounts, and report the week total beside it. That is an association:
  tag it Probable at most. Score spacing (2nd post within 24 hours) within
  account like any feature.
- **Words and ideas:** score words from the opener (plus first-line-only
  words) per language, after merging spelling variants. Keep a word only if
  8+ accounts have 2+ posts with it and 2+ without. Group words into ideas
  with model labels that agree with Claude on 80%+ of 40 posts. Hundreds of
  words means chance wins: control them (Benjamini–Hochberg, q < 0.10), and
  the replication check becomes "same direction in both random halves of the
  accounts". Search pages only suggest words, never measure them.
- **Fresh sample:** draw 20–40 new accounts the same way. Write down why
  each skipped candidate was skipped, then re-run the effects.
- **Strength tag:** count the checks that hold in the finding's direction:
  within-account sign test p < 0.05, model range clear of 1×, views range
  clear of 1×, fresh sample beyond 1× (ties do not count). A check that
  could not run is `NOT_RUN`, listed, and counts as not holding. 3–4 checks
  = Proven, 2 = Probable, 0–1 = Unproven. Write the tag into `strength.json` and
  beside every result. An Unproven result goes to the "test" list in step 8,
  never "use".

### 7b. Scan rivals, when the user asks about competitors

1. Build the rival list from the user's own market or keyword research, then
   web search, in every language studied.
   With "any region", also search the largest markets outside the study's
   languages, or state which ones were not searched.
2. Open each candidate's profile. Record "no account" (page not found),
   "0 posts", or the latest post date. A search page is not proof of absence.
3. Scroll each profile until 90 days are covered. If the page stops sooner,
   report "n posts since <oldest date read>", never a 90-day count or total.
4. Rival effects use their own window, an exception to the step 1 unit: posts
   from the last 12 months, kept apart from the main analysis. Leave out any
   account whose reach comes from something else, such as TV characters,
   and name it.
5. Report status (active = posted in the last 30 days, slowed = 31–120,
   stopped = over 120), share of posts per format and job, and effects pooled
   across rivals by the step 6 rule. Label with the same checked labeller.

### 8. Write the results table and pick example posts

`results.md`: one row per question, with the answer, the number, won /
tested, the interval, the status (`inferred`), the limit, and whether the
step 7 tests held. Then a use / test / avoid list of practices. For every
format named, list 1–3 example posts (code and lift) from the random
accounts where possible, for `report-deck` to crop. Charts are drawn from aggregate numbers
only; another model may draw them when the user asks, and every plotted
number is checked against `analysis.json`. Hand slides to `report-deck`.

## Gates

| Gate | Passes when | Known failing input |
| --- | --- | --- |
| Sample | At least half the accounts were drawn at random from the audience, with the queries and seed saved (own-account studies skip this gate) | 55 accounts all chosen by name |
| Outcome | Self-replies removed and checked; one meaning for × | Threads "2.1×" with the author's own parts counted as replies |
| Labels | Every model label used matched Claude on 80%+ of a 40–60 post check; pictures self-matched 85%+; all recorded | Topic labels at 60% used in a chart |
| Coverage | Media type, timing and hooks are measured; topic and event are measured or reported `NOT_RUN` with their match rate | "Why no videos?" after videos were sorted by thumbnail |
| Effect | Every effect shows won / tested and the interval (one-account branch: interval over posts, 5+ posts each way); under 5 accounts is "too few"; step 7 tests reported | "Tips 2.1×" with no account count |
| Groups | Group names say who posts; size differences stated beside comparisons | A chart row "Parents" beside "Parenting apps" |
| Strength | Every result carries Proven, Probable or Unproven from the step 7 count, with its checks listed and unrun ones `NOT_RUN` | A result with no tag; "Proven" on a result where 2 checks hold |
| Rivals | Each rival's presence was read from its profile page; capped reads are reported as "n posts since <date>" (studies with no competitor question skip this gate) | "No Threads account" after one search-page miss |
| Privacy | Other models got text with handles and links stripped, or aggregates only | Handles and crops sent to a chart model |

A gate not checked is `NOT_RUN`, never `PASS`.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| Threads look far better than they are | Author's own parts counted as replies | Step 4 subtraction and check |
| "Your sample is biased" | Only famous or named accounts | Step 2 random draw; say how it was drawn |
| "Why no videos / topics / events?" | Only picture content was labelled | Step 5 measured features plus topic and event labels |
| "What does Parents mean?" | Group named by topic | Name by who posts; define each group |
| "Too few formats above 3×" | Only medians reported | Add the breakout rate and combinations (step 6) |
| Labels look wrong when spot-checked | Model labels used without a check | Step 5.3; merge or drop below 80% |
| Slides can't show a format | No example posts handed over | Step 8 example posts per format |
| A group result rests on 3 accounts | No minimum | "Too few" under 5 accounts |
| "We may have produced biased data" | One test behind each finding | Step 7 checks and the strength tag on every finding |
| "What about followers and topic tags?" | Effects pooled over sizes and tags | Step 7 follower and language splits; topic-tag groups with lists printed |
| "What are competitors doing?" | Only the random sample was studied | Step 7b rival scan |
| Findings read as case studies | One account per finding | Report won / tested across accounts; crops only as proof |

## Hand-over

```text
STUDY: <questions> · <platform> · <dates> · <cross-account | one account>
SAMPLE: <accounts kept> (<random> random, <named> named) · <posts>
LABELS: <label set → model id, match n/N, cost; dropped ones NOT_RUN> · pictures: <self-match n/60>
RESULTS: <file> · rows: <n> · status: inferred · examples: <n formats with posts>
STRENGTH: <Proven n · Probable n · Unproven n> · rivals: <n checked, n active | NOT_RUN>
GATES: Sample <v> · Outcome <v> · Labels <v> · Coverage <v> · Effect <v> · Groups <v> · Strength <v> · Rivals <v> · Privacy <v>
FILES: <posts.csv, analysis.json, features.json, sheets>
NOT_VERIFIED: <checks not run, groups too few, anything unread>
```

## Changing this skill

Start from a real complaint about a content study. Add it as a case in
[the regression cases](evals/content-analytics-regression.md), then change
the rule the case points at. Platform facts and product names belong in the
study's own files, not here.
