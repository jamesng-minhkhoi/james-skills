---
name: dev-disk-hygiene
description: Keep a macOS dev machine from running out of disk during Xcode, simulator, Maestro and agent-worktree loops: measure free space, then remove only regenerable caches and artifacts this session owns. Use when free space is low, a command fails with "no space left", or when asked to clean caches, worktrees or simulators. Not for deleting user files, another session's folders or app data (→ ask first).
---

# Dev disk hygiene

Stop disk exhaustion from interrupting build and verification loops, without
the owner having to ask. The artifact is a before/after free-space reading and
a list of exactly what was removed and why it was safe.

Shared vocabulary: [ontology](../_shared/ontology.md).

## When NOT to use

- Deleting source, checkouts, uncommitted work, photos or documents → never
  automatically; ask the owner.
- Anything inside another session's scratch folder, another person's worktree,
  or a simulator holding data the owner created → report it, do not delete it.
- Production data or remote resources → out of scope.

## Ownership rule

macOS only (the script exits on other systems). A path is deletable only if it
is regenerable and orphaned or this session created it. Tiers:

- **Safe** (automatic): DerivedData whose workspace folder is gone (kept when
  the parent folder is unreadable or its volume unmounted), simulators marked
  unavailable (they cannot boot), Maestro run folders older than 3 days (copy
  evidence you still need first), dead worktree records, and this session's own
  worktrees, branches and scratch files once their work is merged.
- **Deep** (automatic, only when still below the threshold after the safe tier):
  DerivedData of live workspaces untouched for 7+ days while no `xcodebuild`
  runs, and Metro caches. They rebuild, slowly; the owner asked for this tier
  to run without prompting.
- **Report only** (ask): available simulators, other sessions' scratch folders,
  Archives, package caches, live worktrees. Unsure means report-only.

Tell this session's scratch folder apart from another session's by the
scratchpad path in your environment; everything else under the temp root is
someone else's.

## Workflow

1. **Remove my own leftovers first.** Remove the worktrees and local branches
   this session created once their PRs are merged (`git worktree remove`,
   `git branch -d`) and this session's scratch copies you no longer need, so the
   script can then see their DerivedData as orphaned.
2. **Measure.** Run `scripts/dev-disk-hygiene.sh --repo <repo>` (dry run). It
   prints free space, each candidate with its size, and report-only items.
3. **Auto trigger.** At the start and end of any build, simulator or agent loop
   run `scripts/dev-disk-hygiene.sh --auto --repo <repo>`. Above the threshold
   (default 20 GB) it does nothing; below it applies the safe tier, then the
   deep tier if still low, and prints a line per removed item. Also run it at
   once when a command fails with no space left; if no command can start, tell
   the owner and list what you would delete.
4. **Escalate the rest.** If still under the threshold, name the report-only
   items with sizes and ask which to delete, saying what each costs to get back.
   Never conceal missing coverage behind "cleaned up".
5. **Prove it.** The script prints free space before and after; report both.

## Gates

| Gate | Passes when | Known failing input |
| --- | --- | --- |
| H1 Ownership | Every deleted path is in the ownership rule | Deleting another session's scratch folder |
| H2 Dry first | A dry run listed candidates before `--apply`, or `--auto` ran below the threshold and printed what it removed | `--apply` with no listing and no receipt |
| H3 Reading | Free space reported before and after | "Cleaned up" with no numbers |

## Failure modes

| Symptom | Cause | Correction |
| --- | --- | --- |
| Tool calls fail to start, "no space left" | Temp folder volume full | Run the script; if the shell cannot start, tell the owner and list what you would delete |
| Rebuild takes much longer | Deleted a live workspace's DerivedData | Only orphans by default; say so before removing live ones |
| Owner's simulator data lost | Uninstalled an app or erased an available simulator | Never uninstall or erase available simulators; relaunch, or clear state in automation |
| Live project's DerivedData deleted by mistake | Workspace on an unmounted volume looked missing | The script keeps entries whose parent folder is unreadable or volume unmounted; do not override |
| Loop dies mid-build | Cleanup only ran after failure | Run `--auto` at loop start |

## Hand-over

```text
FREE: <before>G -> <after>G
REMOVED: <path, size, why it was owned/orphaned>
REPORT_ONLY: <paths and sizes asked about>
NOT_VERIFIED: <categories not scanned>
```

## Changing this skill

Start from a disk-full incident, add it to
[the regression set](evals/dev-disk-hygiene-regression.md), then change the rule.
