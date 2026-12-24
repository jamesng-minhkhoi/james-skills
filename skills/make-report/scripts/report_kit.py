"""Building blocks for a make-report page: Confluence document style.

    import sys; sys.path.insert(0, "<skill>/scripts")
    from report_kit import *
    write("out/", "Report title", body_html, kind="report", images={"/_blob/<id>": "/local/file.png"})

Every helper returns an HTML string. Tones: green red amber blue purple grey.
Text arguments are escaped unless wrapped in raw().
Icon names: print(sorted(ICONS)). A chart's label argument is read aloud by screen
readers and is NOT visible; put visible notes in cap() after the chart.
"""
import html, json, math, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "references" / "assets"
ICONS = json.loads((ASSETS / "icons.json").read_text())["paths"]
FONT = "https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap"
TONES = {"green", "red", "amber", "blue", "purple", "grey"}
INK, FG2, LINE = "#172B4D", "#5E6C84", "#C1C7D0"

# Sections by report type. Everything else is the same for every type.
KINDS = {
    "report": {"title": "", "sections": None},
    "post-mortem": {"title": "Post-mortem: ", "sections": [
        ("Incident summary", []),
        ("What happened", ["Leadup", "Fault", "Impact"]),
        ("How we handled it", ["Detection", "Response", "Recovery", "Timeline"]),
        ("Why it happened", ["Five whys", "Root cause", "Backlog check and recurrence"]),
        ("What we do next", ["Lessons learned", "Corrective actions"])]},
}

# One word, one colour, in every report. chip() refuses a different colour for these.
STATUS = {
    "green": ["done", "works", "passed", "fixed", "released", "resolved", "opened", "opens"],
    "red": ["open", "failed", "fails", "crashed", "crashes", "blocked", "high"],
    "amber": ["not released", "decision needed", "check first", "partial", "at risk", "medium"],
    "blue": ["in progress", "proposed", "information"],
    "purple": ["waiting", "scheduled"],
    "grey": ["not started", "not run", "not applicable", "low"],
}
STATUS_TONE = {w: t for t, ws in STATUS.items() for w in ws}

class raw(str):
    """Marks trusted HTML so esc() leaves it alone."""

def esc(t):
    return t if isinstance(t, raw) else raw(html.escape(str(t), quote=True))

def _tone(t):
    if t not in TONES: raise ValueError(f"unknown tone {t!r}; use one of {sorted(TONES)}")
    return t

def icon(name, size=15, at=None, color="currentColor"):
    if name not in ICONS: raise ValueError(f"unknown icon {name!r}; use one of {sorted(ICONS)}")
    p = "".join(f'<path d="{d}" fill="{color}" fill-rule="evenodd" clip-rule="evenodd"></path>' for d in ICONS[name])
    if at: return raw(f'<g transform="translate({at[0]} {at[1]}) scale({size/15:.3f})">{p}</g>')
    return raw(f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 15 15" aria-hidden="true">{p}</svg>')

DEFAULT_ICON = {"green": "check-circled", "red": "cross-circled", "amber": "exclamation-triangle",
                "blue": "info-circled", "purple": "clock", "grey": "minus-circled"}

def chip(text, tone=None):
    """Confluence status label, two or three words. The tone comes from STATUS; pass one only for words not listed there."""
    known = STATUS_TONE.get(str(text).lower())
    if known and tone and tone != known: raise ValueError(f"chip {text!r} is always {known}, not {tone}")
    if not (known or tone): raise ValueError(f"chip {text!r} is not in STATUS; pass a tone")
    return raw(f'<span class="chip {_tone(known or tone)}">{esc(text)}</span>')

def _badge(tone):
    c = "var(--%s)" % _tone(tone)
    mark = {"green": '<path d="M5.5 10.2l3 3 6-6.4" fill="none" stroke="#FFFFFF" stroke-width="2"></path>',
            "red": '<path d="M6.5 6.5l7 7M13.5 6.5l-7 7" stroke="#FFFFFF" stroke-width="2"></path>',
            "amber": '<path d="M10 5v6M10 13v2" stroke="#172B4D" stroke-width="2"></path>'}.get(
            tone, '<path d="M10 9v6M10 5v2" stroke="#FFFFFF" stroke-width="2"></path>')
    return f'<svg class="ic" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="9" fill="{c}"></circle>{mark}</svg>'

def panel(text, tone="blue"):
    """Confluence info panel. One per report, for the answer."""
    return raw(f'<div class="panel {_tone(tone)}">{_badge(tone)}<div>{esc(text)}</div></div>')

def header(crumbs, title, byline):
    """byline: plain strings, such as "Prepared for Sam" and "22 Dec 2026"."""
    c = "<span>/</span>".join(f"<span>{esc(x)}</span>" for x in crumbs)
    b = "<span>·</span>".join(f"<span>{esc(x)}</span>" for x in byline)
    return raw(f'<div class="crumb">{c}</div><h1>{esc(title)}</h1><div class="byline">{b}</div>')

def props(rows):
    """Page properties. rows: [(name, value)]"""
    r = "".join(f'<tr><th scope="row"{W(28, i)}>{esc(k)}</th><td{W(72, i)}>{esc(v)}</td></tr>' for i, (k, v) in enumerate(rows))
    return raw(f'<table class="tb props"><tbody>{r}</tbody></table>')

def W(pct, i): return f' style="width: {pct}%"' if i == 0 else ""

def table(head, rows, widths):
    """First cell of each row is its header; a (text, note) tuple adds a small second line."""
    if len(head) != len(widths) or any(len(r) != len(head) for r in rows): raise ValueError("table: uneven columns")
    cell = lambda c: f"{esc(c[0])}<small>{esc(c[1])}</small>" if isinstance(c, tuple) else esc(c)
    h = "".join(f'<th scope="col" style="width: {w}%">{esc(x)}</th>' for x, w in zip(head, widths))
    b = "".join("<tr>" + "".join(f'<th scope="row">{cell(c)}</th>' if i == 0 else f"<td>{cell(c)}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
    return raw(f'<table class="tb"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>')

def h2(text):
    """Section heading. write() adds the number: 1, 2, 3."""
    return raw(f"<h2>{esc(text)}</h2>")
def h3(text):
    """Heading inside a section. write() adds the number: 2.1, 2.2."""
    return raw(f"<h3>{esc(text)}</h3>")
def h4(text):
    """Heading inside an h3, only when it has two or more parts: 2.2.1, 2.2.2."""
    return raw(f"<h4>{esc(text)}</h4>")
def p(text):
    """One short paragraph, 45 words at most."""
    return raw(f"<p>{esc(text)}</p>")
def cap(text):
    """Small visible note under a visual: source, caveat, 'approximate'."""
    return raw(f'<p class="cap">{esc(text)}</p>')
def toc():
    """Place for the contents list. write() fills it from the h2 and h3 headings."""
    return raw("<!--toc-->")

def number(body):
    """Numbers every heading and builds the matching contents list."""
    n, items = [0, 0, 0], []
    def one(m):
        d = int(m[1]) - 2
        if d and not n[d-1]: raise ValueError(f"heading {m[2]!r} has no parent heading above it")
        n[d] += 1; n[d+1:] = [0]*(2 - d)
        num = ".".join(map(str, n[:d+1])); ref = "s" + num.replace(".", "-")
        if d < 2: items.append((d, ref, num, m[2]))
        return f'<h{m[1]} id="{ref}"><span class="num">{num}</span> {m[2]}</h{m[1]}>'
    body = re.sub(r"<h([234])>(.*?)</h\1>", one, body, flags=re.S)
    li = "".join(f'<li class="l{d+1}"><a href="#{ref}"><span class="num">{num}</span> {text}</a></li>' for d, ref, num, text in items)
    return body.replace("<!--toc-->", f'<nav class="toc" aria-label="Contents"><ul{" class=" + chr(34) + "long" + chr(34) if len(items) > 8 else ""}>{li}</ul></nav>')

def shots(items, arrows=True):
    """items: [(src, alt, caption, width, height)]; the caption may be a chip.
    Captions sit above the image: the PDF export can strand one below a tall image."""
    f = [f'<figure><figcaption class="cap" style="max-width: {w}px">{esc(c)}</figcaption><img src="{s}" alt="{esc(a)}" style="width: {w}px; height: {h}px"></figure>' for s, a, c, w, h in items]
    return raw('<div class="shots">' + (icon("arrow-right", 16) if arrows else "").join(f) + "</div>")

def shot(src, alt, width, height, label=""):
    """One screenshot for a table cell, with an optional chip or text above it."""
    top = f'<figcaption class="cap">{esc(label)}</figcaption>' if label else ""
    return raw(f'<figure class="shot">{top}<img src="{src}" alt="{esc(alt)}" style="width: {width}px; height: {height}px"></figure>')

def runs(count, tone, text):
    """A row of dots for a table cell, one per run, 10 at most. text: "5 of 5 crashed"."""
    if not 1 <= count <= 10: raise ValueError("runs: 1 to 10; use dots() for more")
    marks = "".join(f'<circle cx="{7+i*18}" cy="7" r="7" fill="var(--{_tone(tone)})"></circle>' for i in range(count))
    return raw(f'<svg class="viz" role="img" aria-label="{esc(text)}" width="{count*18}" height="14" viewBox="0 0 {count*18} 14">{marks}</svg><small>{esc(text)}</small>')

def _svg(w, h, label, inner):
    return raw(f'<svg class="viz" role="img" aria-label="{esc(label)}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>')

def _t(x, y, s, size=13, color=INK, anchor="start", weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>'

def donut(parts, center, label, note="", size=150):
    """Parts of ONE whole, 2 to 5 of them. parts: [(name, count, tone)]"""
    total = sum(n for _, n, _ in parts)
    if not 2 <= len(parts) <= 5: raise ValueError("donut: 2 to 5 parts; use a table or bars instead")
    if total <= 0 or any(n < 0 for _, n, _ in parts): raise ValueError("donut: counts must be positive")
    r, c, out, off = size/2 - 13, size/2, "", 0
    circ = 2*math.pi*r
    for _, n, t in parts:
        d = circ*n/total
        out += f'<circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="var(--{_tone(t)})" stroke-width="20" stroke-dasharray="{max(d-2,0):.2f} {circ-max(d-2,0):.2f}" stroke-dashoffset="{-off:.2f}" transform="rotate(-90 {c} {c})"></circle>'
        off += d
    out += _t(c, c + 4, center, 30, anchor="middle") + (_t(c, c + 22, note, 12, FG2, "middle") if note else "")
    y = c - len(parts)*13 + 10
    for name, n, t in parts:
        out += f'<circle cx="{size+20}" cy="{y}" r="5" fill="var(--{t})"></circle>' + _t(size+32, y+5, f"{n} {name}", 14); y += 26
    w = size + 40 + int(max(len(f"{n} {name}") for name, n, _ in parts)*8)
    if w > 650: raise ValueError("donut: part names are too long; 55 characters at most")
    return _svg(w, size, label, out)

def dots(rows, label, labels_w=190, width=650):
    """Icon array: one dot per run. rows: [(name, [(count, tone, word)])]"""
    out, y = "", 20
    for name, groups in rows:
        runs = [_tone(t) for n, t, _ in groups for _i in range(n)]
        if len(runs) > 100: raise ValueError("dots: 100 runs per row at most; use bars or a table")
        words = " · ".join(f"{n} {w}" for n, _, w in groups)
        names = _lines(str(name), int((labels_w - 12)/7.6)); per = int((width - labels_w)/24)
        out += "".join(_t(0, y+5+k*17, l, 14) for k, l in enumerate(names))
        for i, t in enumerate(runs): out += f'<circle cx="{labels_w+8+(i%per)*24}" cy="{y+(i//per)*24}" r="8" fill="var(--{t})"></circle>'
        last = max(len(runs)-1, 0)//per; x = labels_w + (len(runs) - last*per)*24 + 8; ly = y + last*24
        if x + len(words)*7 > width: x, ly = labels_w, ly + 26
        out += _t(x, ly+5, words, 13, FG2); y = max(ly, y + (len(names)-1)*17) + 32
    return _svg(width, y - 8, label, out)

def bars(rows, label, unit="", labels_w=190, width=650):
    """Ranking of up to 7 categories. rows: [(name, value, tone)]"""
    if len(rows) > 7: raise ValueError("bars: 7 rows at most")
    top, out = max(v for _, v, _ in rows) or 1, ""
    for i, (n, v, t) in enumerate(rows):
        y, w = i*32, (width - labels_w - 70)*v/top
        out += _t(0, y+18, n, 14) + f'<rect x="{labels_w}" y="{y+4}" width="{w:.1f}" height="20" fill="var(--{_tone(t)})"></rect>' + _t(labels_w+w+8, y+19, f"{v}{unit}", 13)
    return _svg(width, len(rows)*32, label, out)

def _lines(s, n):
    out = [""]
    for w in s.split():
        if len(out[-1]) + len(w) + 1 > n and out[-1]: out.append(w)
        else: out[-1] = (out[-1] + " " + w).strip()
    return out

def _node(x, y, w, h, text, tone=None, ic=None):
    edge, fg = (f"var(--{_tone(tone)})", f"var(--{tone}-fg)") if tone else (LINE, INK)
    ls = _lines(text, int((w - (42 if ic else 24))/7.6)); tx = x + (36 if ic else 14)
    s = f'<rect x="{x+.75}" y="{y+.75}" width="{w-1.5}" height="{h-1.5}" fill="none" stroke="{edge}" stroke-width="1.5"></rect>'
    if ic: s += icon(ic, 15, (x+14, y+h/2-7.5), fg)
    return s + "".join(_t(tx, y+h/2+5+(i-(len(ls)-1)/2)*17, l, 14, fg, weight=600 if tone else 400) for i, l in enumerate(ls))

def _arrow(x1, y1, x2, y2):
    a = math.atan2(y2-y1, x2-x1); h = [(x2-7*math.cos(a+s), y2-7*math.sin(a+s)) for s in (.5, -.5)]
    return f'<path d="M{x1} {y1}L{x2} {y2}M{h[0][0]:.1f} {h[0][1]:.1f}L{x2} {y2}L{h[1][0]:.1f} {h[1][1]:.1f}" fill="none" stroke="#6B778C" stroke-width="1.5"></path>'

def decision(start, questions, end, label, width=650):
    """Flow chart. start: (text, icon name). questions: [(question, answer_down, answer_side, side_text, tone)]; end: (text, tone)"""
    nw, nh, gap, sx = 290, 46, 40, 390
    out, y = _node(0, 0, nw, nh, start[0], ic=start[1]), 0
    for q, down, side, text, tone in questions:
        ny = y + nh + gap
        out += _arrow(nw/2, y+nh+2, nw/2, ny-3) + _node(0, ny, nw, nh, q, ic="question-mark-circled")
        out += _arrow(nw+4, ny+nh/2, sx-4, ny+nh/2) + _t((nw+sx)/2, ny+nh/2-7, side, 13, FG2, "middle")
        out += _node(sx, ny, width-sx, nh, text, tone, DEFAULT_ICON[tone])
        y = ny; last = down
        out += _t(nw/2+10, y+nh+25, down, 13, FG2)
    ny = y + nh + gap
    out += _arrow(nw/2, y+nh+2, nw/2, ny-3) + _node(0, ny, nw, nh, end[0], end[1], DEFAULT_ICON[end[1]])
    return _svg(width, ny + nh, label, out)

def flow(steps, label, width=650):
    """Process, 2 to 5 steps. steps: [(icon, title, detail, tone)]"""
    if not 2 <= len(steps) <= 5: raise ValueError("flow: 2 to 5 steps")
    n, g = len(steps), 34; w = (width - g*(n-1))/n; out = ""; tall = 0
    heads = [_lines(s[1], int(w/8.4)) for s in steps]; top = 62 + max(map(len, heads))*18
    for i, (ic, title, detail, tone) in enumerate(steps):
        x = i*(w+g)
        out += f'' + icon(ic, 24, (x, 8), f"var(--{_tone(tone)}-fg)")
        if i < n-1: out += _arrow(x+36, 20, x+w+g-10, 20)
        out += "".join(_t(x, 62+k*18, l, 14, weight=600) for k, l in enumerate(heads[i])); ls = _lines(detail, int(w/7.1)); tall = max(tall, len(ls))
        out += "".join(_t(x, top+1+k*17, l, 13, FG2) for k, l in enumerate(ls))
    return _svg(width, top - 8 + tall*17, label, out)

def timeline(points, label, width=650):
    """points: [(position 0..1, when, what, tone)], in order; labels alternate above and below."""
    out = f'<path d="M6 66H{width-6}" stroke="{LINE}" stroke-width="2"></path>'
    for i, (pos, when, what, tone) in enumerate(points):
        x = 8 + pos*(width-16); a = "start" if pos < .15 else "end" if pos > .85 else "middle"; up = i % 2 == 0
        out += f'<circle cx="{x:.1f}" cy="66" r="7" fill="var(--{_tone(tone)})"></circle>'
        tx = x - 7 if a == "start" else x + 7 if a == "end" else x
        out += _t(f"{tx:.1f}", 28 if up else 98, when, 13, FG2, a) + _t(f"{tx:.1f}", 46 if up else 116, what, 14, anchor=a, weight=600)
    return _svg(width, 124, label, out)

def write(out, title, body, kind, images=None, height=3000, base_index=None, no_screens=""):
    """Writes project/Main.dc.html, project/canvas.json and preview.html (local images, for the render check),
    then runs report-lint.py and exits 1 on any finding. kind: a key of KINDS.
    no_screens: the reason, when there was nothing on screen to capture."""
    if kind not in KINDS: raise ValueError(f"unknown kind {kind!r}; use one of {sorted(KINDS)}")
    if height > 8000: raise ValueError("write: over 8000px; split the report or move detail to an appendix page")
    out = Path(out); (out / "project").mkdir(parents=True, exist_ok=True)
    body = number(body)
    css = (ASSETS / "report.css").read_text()
    head = f'<link rel="stylesheet" href="{html.escape(FONT)}">\n<style>\n{css}</style>'
    skip = f' data-no-screens="{esc(no_screens)}"' if no_screens else ""
    page = f'<div class="rp" data-kind="{kind}"{skip}>\n{body}\n</div>'
    dp = json.dumps({"$preview": {"width": 794, "height": height}})
    (out / "project" / "Main.dc.html").write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{head}
</helmet>
{page}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{dp}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
''')
    idx = json.loads(Path(base_index).read_text()) if base_index else {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, "pages": [], "boards": {}, "order": [], "notes": {}, "designSystems": []}
    b = idx["boards"].get("Main.dc.html", {"x": 0, "y": 0})
    b.update({"w": 794, "h": height, "print": "flow", "paper": "a4", "title": title})
    idx["boards"]["Main.dc.html"] = b; idx["title"] = title; idx.setdefault("launch", {"view": "canvas"})
    if "Main.dc.html" not in idx["order"]: idx["order"].append("Main.dc.html")
    (out / "project" / "canvas.json").write_text(json.dumps(idx, indent=1))
    pv = page
    for k, v in (images or {}).items(): pv = pv.replace(k, Path(v).resolve().as_uri())
    (out / "preview.html").write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(title)}</title>{head}<style>@page {{ size:A4; margin:40px 0; }}</style>{pv}</html>')
    done = subprocess.run([sys.executable, str(Path(__file__).with_name("report-lint.py")), str(out / "project" / "Main.dc.html")])
    if done.returncode: sys.exit("report not ready: fix the lines above, then build again")
