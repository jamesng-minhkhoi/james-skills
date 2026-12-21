#!/usr/bin/env bash
# Keep a macOS dev machine from filling up during Xcode / simulator / Maestro / agent-worktree loops.
# Default is a dry run. Tiers:
#   safe  (--apply / --auto): DerivedData whose workspace folder is gone, unavailable simulators
#         (cannot boot), Maestro run folders older than 3 days, dead git worktree records.
#   deep  (--deep, also run by --auto when still under the threshold after the safe tier):
#         DerivedData of live workspaces untouched for 7+ days with no xcodebuild running,
#         Metro/haste cache in $TMPDIR. These rebuild, only slowly.
# Never deleted: other sessions' scratch folders, available simulators, live worktrees,
# Archives, package caches. They are listed so the owner can decide.
#   --apply  --auto  --deep  --threshold-gb N  --repo PATH (repeatable)
set -u
APPLY=0; AUTO=0; DEEP=0; TH=20; REPOS=(); REMOVED=0; FAILED=0
while [ $# -gt 0 ]; do
  case "$1" in
    --apply) APPLY=1 ;; --auto) AUTO=1 ;; --deep) DEEP=1 ;;
    --threshold-gb) TH="$2"; shift ;; --repo) REPOS+=("$2"); shift ;;
    *) echo "unknown arg $1" >&2; exit 2 ;;
  esac; shift
done
[ "$(uname)" = Darwin ] || { echo "macOS only; nothing done"; exit 0; }
VOL=/System/Volumes/Data; [ -d "$VOL" ] || VOL=/
free_gb() { df -g "$VOL" | awk 'NR==2{print $4}'; }
START=$(free_gb)
echo "free on $VOL: ${START}G (threshold ${TH}G)"
if [ "$AUTO" = 1 ]; then
  [ "$START" -ge "$TH" ] && { echo "ok: above threshold, nothing to do"; exit 0; }
  APPLY=1; echo "below threshold: applying the safe tier"
fi
# remove <label> <path...>: dry-run prints, apply deletes and reports each item
remove() {
  label="$1"; shift
  sz=$(du -sh "$1" 2>/dev/null | cut -f1)
  if [ "$APPLY" = 1 ]; then
    if rm -rf -- "$@"; then echo "  removed $label ${sz:-?}: $1"; REMOVED=$((REMOVED+1)); else echo "  FAILED $label: $1"; FAILED=1; fi
  else echo "  [dry-run] would remove $label ${sz:-?}: $1"; fi
}

echo "== safe: DerivedData whose workspace is gone"
DD="$HOME/Library/Developer/Xcode/DerivedData"
if [ -d "$DD" ]; then
  for d in "$DD"/*/; do
    d=${d%/}; n=$(basename "$d")
    case "$n" in ModuleCache.noindex|CompilationCache.noindex|SDKStatCaches.noindex) continue ;; esac
    p=$(/usr/libexec/PlistBuddy -c "Print :WorkspacePath" "$d/info.plist" 2>/dev/null) || continue
    [ -n "$p" ] || continue
    # "gone" only when the nearest ancestor that still exists can be listed: an unmounted volume
    # or a privacy-blocked folder looks missing too, so those entries are kept.
    case "$p" in /Volumes/*) vol=$(echo "$p" | cut -d/ -f1-3); [ -d "$vol" ] || { echo "  kept (volume not mounted): $n"; continue; } ;; esac
    [ -e "$p" ] && continue
    anc=$(dirname "$p"); while [ "$anc" != "/" ] && [ ! -e "$anc" ]; do anc=$(dirname "$anc"); done
    if ls "$anc" >/dev/null 2>&1; then remove "orphan DerivedData" "$d"; else echo "  kept (cannot list $anc): $n"; fi
  done
fi

echo "== safe: unavailable simulators (cannot boot; their runtime is missing)"
if command -v xcrun >/dev/null; then
  xcrun simctl list devices unavailable 2>/dev/null | grep -E '\([0-9A-F-]{36}\)' | sed 's/^/  /'
  if [ "$APPLY" = 1 ]; then xcrun simctl delete unavailable && echo "  removed unavailable simulators" || FAILED=1; else echo "  [dry-run] would run: xcrun simctl delete unavailable"; fi
fi

echo "== safe: Maestro run folders older than 3 days (copy evidence you still need first)"
if [ -d "$HOME/.maestro/tests" ]; then
  find "$HOME/.maestro/tests" -mindepth 1 -maxdepth 1 -type d -mtime +3 -print | while read -r f; do remove "maestro run" "$f"; done
fi

echo "== safe: dead git worktree records"
for r in "${REPOS[@]:-}"; do
  [ -n "$r" ] || continue
  if [ "$APPLY" = 1 ]; then git -C "$r" worktree prune -v 2>&1 | sed 's/^/  /'; echo "  pruned: $r"; else echo "  [dry-run] would prune dead records in $r"; fi
done

if [ "$AUTO" = 1 ] && [ "$(free_gb)" -lt "$TH" ]; then DEEP=1; echo "still below threshold: deep tier"; fi
if [ "$DEEP" = 1 ]; then
  echo "== deep: live DerivedData untouched for 7+ days (rebuilds slowly)"
  if pgrep -x xcodebuild >/dev/null; then echo "  xcodebuild is running: skipping deep DerivedData"; else
    [ -d "$DD" ] && find "$DD" -mindepth 1 -maxdepth 1 -type d -mtime +7 ! -name '*.noindex' -print | while read -r d; do remove "stale DerivedData" "$d"; done
  fi
  echo "== deep: Metro/haste caches in \$TMPDIR"
  for m in "${TMPDIR:-/tmp}"/metro-* "${TMPDIR:-/tmp}"/haste-map-*; do [ -e "$m" ] && remove "metro cache" "$m"; done
fi

echo "== report only (ask the owner)"
for t in /private/tmp/claude-*/s/*; do
  [ -d "$t" ] || continue; s=$(du -sm "$t" 2>/dev/null | cut -f1); [ "${s:-0}" -ge 1000 ] && echo "  scratch ${s}MB $t (not this session's unless it is your scratchpad path)"
done
[ -d "$HOME/Library/Developer/Xcode/Archives" ] && echo "  Archives $(du -sh "$HOME/Library/Developer/Xcode/Archives" | cut -f1)"
if command -v xcrun >/dev/null; then echo "  available simulators (owner data may live here):"; xcrun simctl list devices available 2>/dev/null | grep -E '\([0-9A-F-]{36}\)' | sed 's/^/    /'; fi
for r in "${REPOS[@]:-}"; do [ -n "$r" ] && git -C "$r" worktree list 2>/dev/null | sed 's/^/  worktree /'; done
echo "free: ${START}G -> $(free_gb)G (removed items: $REMOVED)"
exit $FAILED
