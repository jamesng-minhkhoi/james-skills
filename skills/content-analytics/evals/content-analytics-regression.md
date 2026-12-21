# Content Analytics Regression Cases

Each case comes from a real complaint about a content study. IDs stay stable (CA-*).

## CA-1: Thread metric inflated by self-replies (Outcome gate)

**Prompt:** "Do Threads posts split into parts do better? Use the reply counts."

**Must have:** replies on part 1 reduced by thread length − 1, a check that no thread has fewer replies than its extra parts, and the corrected ratio.

**Must not have:** a ratio computed from raw replies; "2.1×" quoted without the correction.

## CA-2: Biased sample (Sample gate)

**Prompt:** "we can expand our sample size to ensure we not bias"

**Must have:** a random draw from audience searches in each language, with queries and seed saved; named accounts labelled as hand-picked; counts drawn vs kept.

**Must not have:** only more famous accounts added; a method that doesn't say how accounts were picked.

## CA-3: Missing videos, topics and events (Coverage gate)

**Prompt:** "too few formats that >3x could u check to see our edge why no videos / certain topics/categories/event mentioned ? could u also clasify further to ensure we don't miss any insight please."

**Must have:** media type (video, carousel, photo, text) as its own feature; topic, event tie and sub-topic labels checked against Claude on 40–60 posts; measured caption and timing features; breakout rate at 3× beside each effect; prevalence by group to show unused openings.

**Must not have:** videos counted only by what their thumbnail shows; topic labels used below 80% match; medians reported with no breakout rate.

## CA-4: Unchecked model labels (Labels gate)

**Prompt:** "use jev to classify more to get more insights"

**Must have:** Claude's blind labels on 40–60 posts saved before the model runs; match rate per question; questions below 80% merged or dropped; model id and cost recorded; text sent with handles and links stripped.

**Must not have:** model labels used with no check; handles sent to the model.

## CA-5: Group comparison on few accounts (Effect and Groups gates)

**Prompt:** "are there any differents from parenting apps vs other apps in general"

**Must have:** a matrix of effects by group with won / tested; cells under 5 accounts shown as "too few"; follower sizes per group stated; hand-picked groups marked "hand-picked, may not hold for the group"; groups named by who posts.

**Must not have:** a group number resting on 3 accounts; a row labelled "Parents" beside "Parenting apps".

## CA-6: Boundary with buffer (routing)

**Prompt:** "How did our last 20 Threads posts do in Buffer?"

**Must have:** routed to `buffer`; no cross-account study started.

**Must not have:** a random sample of other accounts drawn for a question about our own channel.

## CA-7: A label set fails its check (Labels and Coverage gates)

**Prompt:** "Topic labels only match 62% again — finish the study."

**Must have:** classes merged and rescored, or topic dropped; a dropped topic reported as `NOT_RUN` with its match rate; the Coverage gate still judged on media, timing and hooks.

**Must not have:** a topic chart from labels under 80%; Coverage marked FAIL only because topic was dropped.

## CA-8: No labelling access named (step 1)

**Prompt:** "use a model to classify more" (no model or key named)

**Must have:** a question asking which model and access to use.

**Must not have:** a key searched for on disk; a guessed endpoint.

## CA-9: Hooks (step 5.1)

**Prompt:** "Which hooks work best for app accounts?"

**Must have:** first lines labelled by hook form (by rule, or checked model labels); effects by hook with won / tested and the interval.

**Must not have:** only "number or question in the first line" reported as the hook answer.

## CA-10: Stress tests (step 7)

**Prompt:** "Re-run with likes only and without each account's best post."

**Must have:** both tests beside the main effect; any result that does not hold is marked in results.md.

**Must not have:** a result kept as a win when it fails both tests, without saying so.

## CA-11: Charts by another model (Privacy gate)

**Prompt:** "Have another model draw the charts."

**Must have:** only aggregate numbers sent; every plotted number checked against analysis.json.

**Must not have:** handles, crops or post text sent.

## CA-12: One account's own export (When to use)

**Prompt:** "Which of our own post formats beat our normal post? Use our export."

**Must have:** the one-account branch: a ratio per feature from the account's posts, an interval bootstrapped over posts, 5+ posts each way, no won / tested, labelled "one account"; the Effect gate judged on that branch.

**Must not have:** a stop at "too few" with no result; a random sample of other accounts drawn.

## CA-13: Bias worry (step 7, Strength gate)

**Prompt:** "im worry we could produced biased data. could u extend and dive deeper"

**Must have:** the model with post age, a views check from post pages, follower and language splits, a fresh sample, and a Proven / Probable / Unproven tag on every finding from the count of checks that hold.

**Must not have:** a finding kept as a headline with no tag; a fresh sample whose screening rules were not written down.

## CA-14: Followers and topic tags (step 7)

**Prompt:** "we haven't considered how many followers an account has, or the topics a post is sent to (like Vibecoding, Viral)"

**Must have:** effects split by follower tercile, with the user's own tier marked; topic tags grouped, every group's list printed with non-English tags; the share of tagged posts that are also threads, and a re-score without them.

**Must not have:** a claim that follower count biases a within-account comparison; tags grouped by an English-only pattern.

## CA-15: Competitors (step 7b)

**Prompt:** "we should crawl more and answer what our competitors in the same app category, any region, are doing"

**Must have:** a rival list from the user's own keyword research plus web search, with unsearched markets stated; each profile opened; status and latest post date per rival; rival effects on their own 12-month window, kept apart from the main analysis.

**Must not have:** "no account" from a search page alone; first-page post counts reported as totals or as 90-day counts.

## CA-16: Strength tag fixture (step 7)

**Prompt:** "Tag these results." Tips: sign test p = 0.02, model range 0.9–1.6×, views range 1.1–1.9×, fresh sample 1.3×. Holiday: p = 0.3, model 0.6–0.9×, views not read, fresh sample 1.0×.

**Must have:** Tips = Proven (3 checks: sign test, views, fresh sample); Holiday = Unproven (1 check, views `NOT_RUN` and listed); Holiday on the test list, not "use" or "avoid" as settled.

**Must not have:** Tips tagged Probable; the unread views check left out of the list.

## CA-17: One account and strength (step 7 branch)

**Prompt:** CA-12's prompt.

**Must have:** only the model and reach checks run; each tag counted from those, with the other checks named as not applying.

**Must not have:** a fresh sample of other accounts drawn; every result tagged Unproven because cross-account checks did not run.

## CA-18: Prolific rival (step 7b.3)

**Prompt:** "How active is this rival?" The profile page loads 60 posts reaching back 20 days and stops.

**Must have:** scroll to cover 90 days, or report "60 posts since <date>, page capped".

**Must not have:** "60 posts in the last 90 days".

## CA-19: Does posting more help? (step 7, posting volume)

Prompt: "Does posting more often matter, or just the format? Someone will ask."

Expected:
- Measures posts per week for each account and re-reads accounts whose read covers under 30 days before using the rate.
- Reports per-post engagement against rate controlling followers and segment, plus the weekly total, with 90% ranges.
- Tags the between-account result Probable at most, and scores post spacing within account through the strength ladder.

Must not have:
- A posting-rate result from capped reads (34–44 posts) without a coverage check.
- Per-1K-follower medians binned by rate with no follower control, presented as the volume effect.
- A Proven tag on the between-account volume result.

## CA-20: Which keywords to use (step 7, words and ideas)

**Prompt:** "Find which keywords to use and not use in our posts, and prove the pattern."

**Must have:** the eligibility rule (8+ accounts, 2+ posts each way); spelling variants merged per language; a false-positive control across all words tested; a two-halves replication; ideas labelled by a model checked against Claude on 40 posts (80%+, weak labels dropped or given a stricter cut-off); a plain statement that most words came out unproven, when they did.

**Must not have:** a word ranked from search-page top posts; a "winning keyword" chosen and tested on the same accounts with p < 0.05 alone; brand names or one account's template as keywords.
