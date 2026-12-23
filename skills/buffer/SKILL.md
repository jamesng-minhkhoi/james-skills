---
name: buffer
description: Operate Buffer for a social channel, through the web app (publish.buffer.com) or its GraphQL API (api.buffer.com): save drafts, check the queue and sent posts, read Insights and post metrics, and report what worked. Use for Buffer queue, drafts, calendar, channel settings, or performance. Not for writing copy (→ social-copy, x-engagement), engagement or auto-reply automation (refused), or publishing without approval.
---

# Buffer

Own the Buffer workspace. Put approved posts into it as drafts, check the
queue and channel state, and turn sent posts and metrics into a readout. The
artifact is a draft in Buffer and a metrics table. Copy and the decision to
publish belong to someone else.

Shared vocabulary: [ontology](../_shared/ontology.md). Gates are `PASS | FAIL |
BLOCKED | NOT_RUN`. Unobserved is `NOT_RUN` or `UNKNOWN`, never `PASS`.

## When to use / when NOT

- **Use** for saving approved drafts, reading the queue, drafts, approvals or
  sent posts, checking channel settings, and reading Insights or post metrics.
- **Not** for writing the copy: `x-engagement` (X), `social-copy` (other platforms).
- **Refuse** auto-replies, keyword-triggered engagement, bought or inflated
  engagement, or anything that evades a platform's limits.
- **Not** for scheduling or publishing without a yes in the current
  conversation (see Gates).

## Choose the surface

| Need | Surface | Why |
| --- | --- | --- |
| Look at the queue, Insights, channel settings | Web app, read-only | Quickest for a one-off check |
| Save approved drafts or read sent posts in bulk | API (`createPost`, `posts`) | Repeatable; the UI is slower and easier to misclick |
| Per-post metrics (views, reactions, reach) | API, personal key only | `Post.metrics` is not available to app clients |

Default to the web app for reads and the API for writes that were approved in
a file. Say which surface you used in the hand-over.

## Workflow: web app

1. **Check the browser and account.** If more than one browser is connected,
   list them and select the one logged into the Buffer organization that owns
   the channel. Open the channel and confirm its name in the header (for
   example `petio.petapp`) before any read or write. On a mismatch, stop.
2. **Read the state.** Note the plan line ("N/5 posts sent this week" on Free),
   the counts on Queue, Drafts, Approvals and Sent, and the channel timezone.
3. **Analyze.** In Insights, set the date range to cover the posts. The default
   is the last 30 days, which can show zero posts while Sent has older ones.
   Record per-post metrics from the screen. Do not compute a rate Buffer does
   not show.
4. **Save drafts only when asked.** Pass the claim gate first. Use **Save Draft**. Paste only text the
   human approved in this conversation, and attach only the media they named.
   Never click **Schedule Post** or add to the queue here.
5. **Verify.** Reopen Drafts and check text, channel, media and status against
   the approved text, character by character for any claim, price or link.

## Workflow: API

1. **Credential.** The key comes from the user's environment (for example
   `BUFFER_API_KEY`), created at `publish.buffer.com/settings/api`. Never ask
   for it in chat, print it, write it to a file, or put it in a URL. If it is
   missing, stop and ask the user to set it.
2. **Confirm the channel.** Query the channels for the organization and match
   the target channel ID by name before any write. A mismatch is `FAIL`.
3. **Draft.** Pass the claim gate first. Send `createPost` with `saveToDraft: true`, `channelId`, `text`,
   `schedulingType` (`automatic` for most channels), and `mode: addToQueue`.
   The docs say a draft is not published until it is scheduled. Verify the
   returned post has status `draft`. The docs also list `assets` and
   `needsApproval` as required, but their examples omit both, so test a single
   draft first and record what the API accepts.
4. **Schedule only with approval.** Pass the claim gate on the stored text
   first. A time-based post uses `mode:
   customScheduled` with `dueAt` in ISO 8601 UTC. `scheduledAt` is not a
   documented field.
5. **Read sent posts and metrics.** Use `posts(first:, input: { organizationId,
   filter: { status: [sent], channelIds: [...] } })`, paginating with
   `pageInfo.endCursor`. Use `Post.metrics` for per-post numbers. The metrics
   need the `insightsRead` scope and a personal key. The aggregate query
   (`aggregatedPostMetrics`) is capped at 365 days.
6. **Respect limits.** On the Free plan a channel gets 150 requests per 15
   minutes, 600 per 24 hours and 1,000 per 30 days, with one API key. A 429
   returns `RATE_LIMIT_EXCEEDED` with `Retry-After`. Back off, do not retry in a loop.
7. **Hand over.**

## Gates

- **Channel gate.** The channel name, or the channel ID matched by name, equals
  the target before any write. A mismatch is `FAIL`, and nothing is written.
- **Approval gate.** Saving a draft needs approval of the exact text in this
  conversation. Scheduling or queueing needs a separate yes naming the post and
  its time. Earlier permission does not carry over.
- **Claim gate.** Before a post is saved, scheduled or queued, including a draft
  already in Buffer, its text and media pass every check in
  [claim gates](references/claim-gates.md). Otherwise nothing is written, even
  when the text is approved.
- **Threads limits.** Each message is at most 500 UTF-8 bytes, a post has at
  most 5 links, a thread at most 25 posts, and the account at most 250 posts per
  24 hours. Check these before a draft is saved. Polls, alt text and GIFs are
  not supported on Threads.
- **No invented numbers.** Every metric comes from a read screen or API
  response. A missing metric is `UNKNOWN`, not zero.

## Known facts

Source of record: Buffer's own docs (linked in the hand-over). Re-check before
relying on any of it. Dates matter.

- **Web app (observed 2026-11-28, Free plan, `petio.petapp`):** tabs Queue,
  Drafts, Approvals, Sent; List and Calendar views; channel settings at
  `/channels/<id>/settings`; Insights at `/insights/<id>`. The composer has Thread
  and Ghost Post types, Templates, AI Assistant, Preview, Tags, Link shortening,
  Save Draft, Schedule Post. The Queue shows suggested time slots, not saved
  posts. The channel timezone is Asia/Ho Chi Minh.
- **Insights:** the default range is the last 30 days; the data covers the last
  two years. Engagement Rate is interactions divided by views on Threads, and
  Buffer computes it once across the period, not as an average of post rates.
  Export (CSV, Markdown, PDF) is on paid plans; Download Snapshots is on all plans.
- **Threads (support article 857):** publishing and analytics are supported.
  Scheduling Threads requires a new plan; legacy plans must contact Buffer. The
  account must be public and linked to Instagram. A private-channel token expires
  after 90 days. Plan status (Free) needs confirming for scheduling.
- **API (developers.buffer.com):** GraphQL at `https://api.buffer.com`, Bearer
  token. `createPost`, `posts`, `post`, ideas and channel queries. The docs also
  describe `createContentItemDraft` and `promoteContentItemDraftToPosts` (marked
  Experimental; one-way promotion). Unknown: the full `ShareMode`,
  `SchedulingType` and `PostStatus` enum values beyond those named.
- **Metrics deprecation:** the docs list some metric types (for example
  `favorites`, `retweets`, `replies`) to be removed on 2026-07-31. Use the
  current names only, and check the changelog before relying on any metric name.

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| Data belongs to another organization or channel | Wrong browser profile or org, or the wrong channel ID | Stop, select the right browser or ID, and confirm the name before reading |
| Insights shows zero posts | Default 30-day range | Widen the range and re-read |
| The queue shows dates but nothing is saved | Suggested time slots | Count only posts with content |
| A composer is left open after a read | Opened New Post to look | Press Escape, then check Drafts |
| The API returns 429 | Free-plan request limit hit | Read `Retry-After`, back off, and report the wait |
| The API returns 401 | Missing or invalid key | Stop and ask the user to check the key; never try a different one |
| `scheduledAt` fails | Not a documented field | Use `dueAt` with `mode: customScheduled` |
| A draft is saved without `status: draft` | Missing `saveToDraft` | Re-check the mutation; do not schedule to fix it |
| Approved text fails the claim gate | Approval covers the wording, not the evidence | Write nothing, quote the words, and offer a rewrite for approval |
| Task is to automate replies or engagement | Out of scope and against platform rules | Refuse, and offer a manual reply draft for approval |

## Hand-over

```text
SURFACE: web app | API (key: set in environment, never shown)
CHANNEL: <name in header, or ID matched by name>
PLAN: <line as shown, or UNKNOWN>
READ: <what was read, with counts or ranges>
WROTE: <drafts saved with status, or NONE>
NOT_WRITTEN: <items held for approval, or stopped by a gate with the failing words quoted>
EVIDENCE: <each factual claim and its source with date, or none>
METRICS: <per post, from the screen or response, or UNKNOWN>
GATES: channel=<PASS|FAIL> approval=<PASS|BLOCKED> claims=<PASS|FAIL|BLOCKED|NOT_RUN> limits=<PASS|NOT_RUN>
SOURCES: developers.buffer.com (posts-and-scheduling, api-limits, post-metrics); support.buffer.com (857 Threads, 950 Insights)
NOT_VERIFIED: <anything not run or read, e.g. needsApproval/assets requirement, ShareMode values, Ghost Post, engagement formula>
```
