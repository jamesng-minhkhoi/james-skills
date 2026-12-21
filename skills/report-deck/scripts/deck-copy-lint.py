#!/usr/bin/env python3
"""Copy lint for a Slides deck: catches working notes, test jargon, undefined labels and
broken slide references before the deck goes to the user's team.

Usage: deck-copy-lint.py <project dir holding deck.json and slides/> [--labels Proven,Probable,Unproven]
                         [--takeaways <slide id>]
--takeaways names the first slide of the closing do / don't section. From it to the end of the deck:
8 slides or fewer, everyday words only (notes included), and at least one slide reference per list slide.
Slide references are written <span data-ref="id1 id2">slides 4, 13</span>, so a reorder that moves
the target is caught, not only a number past the end of the deck.
Exit 0 = clean, 1 = findings (printed one per line as slide: rule: text)."""
import json, re, sys
from pathlib import Path

NOTES = [r"\bBackup\b", r"\bIf asked\b", r"\b[Yy]ou asked\b", r"\byour question\b", r"\bwhich you asked\b",
         r"\bAs (?:you|we) discussed\b", r"\bper your (?:request|note)\b"]
JARGON = [r"\bsign test\b", r"\bp ?[<=]\s?0?\.\d", r"\bp under\b", r"\bfixed[- ]effects?\b", r"\bbootstrap\b",
          r"\bconfidence interval\b", r"\brange clear of\b", r"\bregression\b", r"\bstatistically significant\b"]
# Words a reader outside marketing and statistics does not know; not allowed in the closing takeaways.
LAY = [r"\bmedian\b", r"\bengagements?\b", r"\blift\b", r"\bhooks?\b", r"\bbreak ?outs?\b", r"\bcarousels?\b", r"\borganic\b",
       r"\bconversions?\b", r"\bimpressions?\b", r"\bfunnels?\b", r"\bCTAs?\b", r"\bin the model\b", r"\b90% range\b",
       r"\bpost age\b", r"\bpass marks?\b", r"\bcampaigns?\b"]
TAKE_MAX = 8

def visible(html):
    html = re.sub(r"<aside>.*?</aside>", " ", html, flags=re.S)        # notes checked separately
    html = re.sub(r'\s(?:alt|aria-label|src|href|style|class)="[^"]*"', " ", html)
    return re.sub(r"<[^>]+>", " ", html)

def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    root = Path(args[0]); labels = {"Proven", "Probable", "Unproven"}
    if "--labels" in args: labels = set(args[args.index("--labels") + 1].split(","))
    start = args[args.index("--takeaways") + 1] if "--takeaways" in args else None
    order = json.loads((root / "deck.json").read_text())["order"]; n = len(order); out = []
    pos = {s: i for i, s in enumerate(order, 1)}
    if start and start not in pos: sys.exit(f"--takeaways {start}: no such slide")
    if start and n - pos[start] + 1 > TAKE_MAX: out.append(f"{start}: closing takeaways run {n - pos[start] + 1} slides, over {TAKE_MAX}")
    for sid in order:
        p = root / "slides" / f"{sid}.html"
        if not p.exists(): continue
        html = p.read_text(); vis = visible(html)
        notes = " ".join(re.findall(r"<aside>(.*?)</aside>", html, flags=re.S))
        for pat in NOTES:
            for m in re.finditer(pat, vis + " " + notes): out.append(f"{sid}: working note: {m.group(0)}")
        for pat in JARGON:
            for m in re.finditer(pat, vis, flags=re.I): out.append(f"{sid}: test jargon on slide: {m.group(0)}")
        if start and pos[sid] >= pos[start]:
            if 'class="dd"' in html and "data-ref" not in html: out.append(f"{sid}: takeaways with no link back to a finding slide")
            for pat in LAY:
                for m in re.finditer(pat, vis + " " + notes, flags=re.I): out.append(f"{sid}: not an everyday word in the takeaways: {m.group(0)}")
        for ids, text in re.findall(r'<span data-ref="([^"]*)">([^<]*)</span>', html):
            want = [pos.get(i) for i in ids.split()]; got = [int(x) for x in re.findall(r"\d+", text)]
            if want != got: out.append(f"{sid}: slide reference points at the wrong slide: '{text}' should be {want} ({ids})")
        bare = re.sub(r'<span data-ref="[^"]*">[^<]*</span>', " ", html)
        for m in re.finditer(r"\bslides? \d+", visible(bare) + " " + " ".join(re.findall(r"<aside>(.*?)</aside>", bare, flags=re.S))):
            out.append(f"{sid}: slide reference without data-ref: {m.group(0)}")
        for kick in re.findall(r'<p class="kick">(.*?)</p>', html, flags=re.S):
            if "<span" in kick: out.append(f"{sid}: kicker carries tags or notes: {re.sub(r'<[^>]+>', '', kick).strip()}")
        for t in re.findall(r'<span class="tag[^"]*">([^<]*)</span>', html):
            if t.strip() not in labels: out.append(f"{sid}: label not defined for readers: {t.strip()}")
        for m in re.finditer(r"\bslides? (\d+(?:\s*[–-]\s*\d+)?(?:(?:, | and )\d+(?:\s*[–-]\s*\d+)?)*)", vis + " " + notes):
            for num in map(int, re.findall(r"\d+", m.group(1))):
                if not 1 <= num <= n: out.append(f"{sid}: slide reference out of range: {m.group(0)} (deck has {n})")
    print("\n".join(out) if out else f"clean: {n} slides")
    sys.exit(1 if out else 0)

if __name__ == "__main__":
    main()
