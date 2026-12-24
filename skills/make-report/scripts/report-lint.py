#!/usr/bin/env python3
"""Check a make-report page before it is shown. Usage: report-lint.py <project/Main.dc.html>
The report type is read from the page. write() runs this on every build.
Exit 0 = clean, 1 = findings, one per line as rule: text."""
import re, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from report_kit import ASSETS, FONT, KINDS, STATUS_TONE

VISUAL = r'<svg class="viz"|<img |<table '
HEAD = ".tb thead th,.tb.props th { background:#DEEBFF;"
FILLS = {"#FFFFFF", "#DEEBFF", "#E3FCEF", "#FFEBE6", "#FFF0B3", "#FFFAE6", "#EAE6FF", "#DFE1E6"}
def text(h): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<(svg|style)\b.*?</\1>", " ", h, flags=re.S))).strip()

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    s, out = Path(sys.argv[1]).read_text(), []
    m = re.search(r'<div class="rp" data-kind="([^"]*)"([^>]*)>(.*)</div>\s*</x-dc>', s, re.S)
    if not m: sys.exit("report-lint: no .rp page found; build it with report_kit.write()")
    b, kind = m[3], KINDS.get(m[1])
    if not kind: sys.exit(f"report-lint: unknown report type {m[1]!r}")
    # The same shell for every report type
    css = (ASSETS / "report.css").read_text()
    if re.findall(r"<style\b[^>]*>(.*?)</style>", s, re.S) != ["\n" + css]: out.append("style: the stylesheet is not report.css unchanged; no extra or edited CSS")
    if re.findall(r'<link [^>]*href="([^"]+)"', s) != [FONT.replace("&", "&amp;")]: out.append("style: the font link is not the kit's own")
    if re.search(r"<script|<iframe", b): out.append("style: no scripts or embeds in the page")
    for v in sorted(set([x.strip("\"'") for x in re.findall(r"""\sstyle\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)""", b, re.I)])):
        if not re.fullmatch(r"width: [\d.]+%|width: \d+px; height: \d+px|max-width: \d+px", v): out.append(f"style: inline style {v!r}; only the kit's widths are allowed")
    order = [b.find(x) for x in ('class="crumb"', "<h1", 'class="byline"', 'class="panel ', 'class="tb props"', 'class="toc"', "<h2 ")]
    if -1 not in order and order != sorted(order): out.append("anatomy: header order is breadcrumb, title, byline, panel, properties, contents, sections")
    by = re.search(r'class="byline">(.*?)</div>', b, re.S)
    if by and not re.search(r"\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}\b", text(by[1])): out.append("anatomy: byline has no date written like 22 Dec 2026")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", b, re.S)
    if h1 and not text(h1[1]).startswith(kind["title"]): out.append(f"anatomy: the title starts with {kind['title']!r}")
    if re.search(r'<table (?!class="tb(?: props)?")', b) or "<table>" in b: out.append("style: table not made by the kit")
    for tb in re.findall(r"<table .*?</table>", b, re.S):
        if tb.startswith('<table class="tb">') and "<thead>" not in tb: out.append(f"style: table with no header row: {text(tb)[:50]}")
        # A post-mortem section that does not apply is one row with a "Not applicable" label
        na = m[1] == "post-mortem" and re.search(r'class="chip grey">not applicable</span>', tb, re.I)
        if tb.startswith('<table class="tb">') and tb.split("<tbody>")[-1].count("<tr>") < 2 and not na: out.append(f"visual: one-row table, write a sentence: {text(tb)[:50]}")
    for tone, w in re.findall(r'<span class="chip (\w+)">(.*?)</span>', b):
        if STATUS_TONE.get(text(w).lower(), tone) != tone: out.append(f"style: label {text(w)!r} is always {STATUS_TONE[text(w).lower()]}")
    first = b.find("<h2 ")
    if first > -1 and 'class="panel ' in b[first:]: out.append("anatomy: the panel belongs above the first section")
    for need, name in (('class="crumb"', "breadcrumb"), ("<h1", "title"), ('class="byline"', "byline"),
                       ('class="tb props"', "page properties table"), ('class="panel ', "summary panel"), ('class="toc"', "table of contents")):
        if need not in b: out.append(f"anatomy: no {name}")
    if 'class="chip ' not in b.split("<h2", 1)[0]: out.append("anatomy: no status chip above the first section")
    secs = [x for x in re.split(r"(?=<h[23] )", b)[1:] if text(re.sub(r"<h[234].*?</h[234]>", "", x, flags=re.S)) or "<img " in x]
    for x in secs:
        t = text(re.match(r"<h[23].*?</h[23]>", x, re.S)[0])
        # A post-mortem root cause may be one short paragraph; more than one still needs a visual
        one = m[1] == "post-mortem" and re.sub(r"^[\d.]+ ", "", t) == "Root cause" and len(re.findall(r"<p\b", x)) == 1
        if not re.search(VISUAL, x) and not one: out.append(f"visual: section '{t}' is text only")
    heads = [(int(d), text(h)) for d, h in re.findall(r"<h([234]) [^>]*>(.*?)</h\1>", b, re.S)]
    bare = lambda h: re.sub(r"^[\d.]+ ", "", h)
    tree = []
    for d, h in heads:
        if d == 2: tree.append((bare(h), []))
        elif d == 3 and tree: tree[-1][1].append(bare(h))
    if kind["sections"]:
        got = [(a, c) for a, c in tree if not a.startswith("Appendix")]
        if got != kind["sections"]: out.append(f"structure: a {m[1]} has exactly these sections: " + "; ".join(a + (" (" + ", ".join(c) + ")" if c else "") for a, c in kind["sections"]) + "; then an optional Appendix")
        if any(a.startswith("Appendix") for a, _ in tree[:-1]): out.append("structure: the Appendix comes last")
    else:
        names = [a for a, _ in tree]
        if names[:1] != ["Summary"]: out.append("structure: the first section is Summary")
        tail = [x for x in ("What we did not test", "Next steps") if x in names]
        rest = [x for x in names if not x.startswith("Appendix")]
        if tail and rest[-len(tail):] != tail: out.append("structure: What we did not test, then Next steps, come last, before any Appendix")
    if len(tree) > 8: out.append(f"anatomy: {len(tree)} top-level sections; group them into 8 or fewer")
    nums = [h.split(" ")[0] for _, h in heads]
    for n in nums:
        if re.fullmatch(r"[\d.]+\.1", n) and n[:-1] + "2" not in nums: out.append(f"anatomy: {n} stands alone; drop that heading or split the section in two")
    for h in re.findall(r"<h[234]\b.*?</h[234]>", b, re.S):
        if not re.match(r"\d+(\.\d+)* ", text(h)): out.append(f"anatomy: heading has no number: {text(h)}")
    kinds = {k for k, r in (("screenshot", "<img "), ("chart or diagram", 'class="viz"')) if r in b}
    for k in ("screenshot", "chart or diagram"):
        if k == "screenshot" and 'data-no-screens="' in m[2]: continue
        if k not in kinds: out.append(f"visual: no {k} in the report")
    for x in re.findall(r"<(?:p|li)\b[^>]*>.*?</(?:p|li)>", b, re.S):
        n = len(text(x).split())
        if n > 45: out.append(f"text: {n}-word block, 45 at most: {text(x)[:60]}")
    for x in re.findall(r'<div class="panel [^>]*>.*?</div></div>', b, re.S):
        if len(text(x).split()) > 45: out.append(f"text: panel over 45 words: {text(x)[:60]}")
    for x in secs:
        n = sum(len(text(y).split()) for y in re.findall(r"<(?:p|li)\b[^>]*>.*?</(?:p|li)>", x, re.S))
        if n > 90: out.append(f"text: section '{text(re.match(r'<h[23].*?</h[23]>', x, re.S)[0])}' has {n} words of prose, 90 at most")
    prose = sum(len(text(x).split()) for x in re.findall(r"<(?:p|li)\b[^>]*>.*?</(?:p|li)>", b, re.S))
    if secs and prose / len(secs) > 90: out.append(f"text: {prose} words of prose over {len(secs)} sections; draw more of it")
    if re.search(r"font-weight:\s*(?:[123589]00|bold)", s): out.append("style: weights are 400, 600 and 700 only")
    if re.search(r"border-radius|\brx=", s): out.append("style: rounded corner found; every corner is square")
    for c in sorted({c.upper() for c in re.findall(r"background(?:-color)?:\s*([^;}\"]+)", s)} - FILLS): out.append(f"style: {c.strip()} is not a Confluence fill")
    if b.count('class="panel ') > 1: out.append("style: more than one panel; turn the others into plain text")
    if HEAD not in s: out.append("style: table headers have no Confluence blue fill")
    for v in sorted(set(re.findall(r"var\((--[\w-]+)", s)) - set(re.findall(r"(--[\w-]+)\s*:", s))): out.append(f"style: {v} is not defined")
    for z in re.findall(r'font-size(?:="|:\s*)([\d.]+)', s):
        if float(z) < 12: out.append(f"style: {z}px text is under 12px")
    for i in re.findall(r"<img [^>]*>", b):
        if not re.search(r'alt="[^"]+"', i): out.append(f"access: image with no alt text: {i[:70]}")
        if not re.search(r"width: \d+px; height: \d+px", i): out.append(f"layout: image with no fixed size: {i[:70]}")
    for e in set(re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", b)): out.append(f"privacy: email address in the report: {e}")
    if re.search("[\U0001F300-\U0001FAFF\u2705\u274C]", b): out.append("style: emoji found; use an icon from icons.json")
    print("\n".join(out) or "report-lint: clean"); return 1 if out else 0

if __name__ == "__main__": sys.exit(main())
