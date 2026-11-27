#!/usr/bin/env python3
"""
persona_card.py - a voice card measured from an account's own posts (mechanics only).

A card holds numeric bands (length, lines, emoji count) and rates (lowercase start, full stop
at the end, '!', '?', ALLCAPS, lists, links, digits). It never holds the account's words,
openers or emoji choices: those are the person's signature, and a card is what an AI writes
from. House rules always beat a card: a card can only narrow a limit, never loosen one.

Usage:
  python3 persona_card.py build --posts my_posts.txt --lang en [--out personas/owner.json]
  python3 persona_card.py classify personas/owner.json --refs <dir of other cards>
  python3 persona_card.py --self-test

Posts file: .txt with posts separated by a line containing only '---', a .json list of
strings, or {"rows": [{"text": ...}]}. Use 30+ posts; below that the card's per-post gates
report NOT_RUN instead of guessing.
No card yet? Manifests can use "persona": "generic": house limits only, rate checks NOT_RUN.
Exit: 0 ok, 1 self-test failed, 2 bad input.
"""
import argparse, json, math, re, statistics as st, sys
from pathlib import Path

MIN_POSTS = 30
EMOJI_RE = re.compile("[\U0001F1E6-\U0001F1FF\U0001F300-\U0001FAFF☀-➿⬀-⯿]️?")
LINK_RE = re.compile(r"(https?://\S+|\b[\w-]+\.(?:com|app|vn|cc|io|co|net|org|me|link|ly|ai|dev|jp|st)(?:/\S*)?\b)", re.I)
LATIN = re.compile(r"[A-Za-zÀ-ỹĐđ]")
ALLCAPS = re.compile(r"\b[A-ZÀ-ỸĐ]{4,}\b")
# Generic tech words that are all caps by convention; a project adds its own with build --acronyms.
ACRONYMS = {"IPAD", "IPHONE", "ASMR", "APPLE", "GOOGLE", "ANDROID",
            "FLUTTER", "EXPO", "BETA", "TESTFLIGHT", "SAAS", "SWIFTUI", "XCODE", "WWDC", "CHATGPT", "OPENAI"}
RATE_KEYS = ["starts_lowercase", "ends_period", "exclaim", "question", "allcaps", "emdash", "link", "list", "digit"]

# No owner card yet: house limits only. Rates are unknown, so rate checks report NOT_RUN, never PASS.
GENERIC = {"id": "generic", "kind": "generic", "source": "house limits", "lang": "any", "n_posts": None,
           "gates_active": True, "limits": {"chars": 500, "lines": 8, "emoji": 3}, "rates": None,
           "_doc": "Fallback when the owner has no card. Build one from 30+ of their own posts."}

def post_features(t, exempt=()):
    t = t.strip()
    body = LINK_RE.sub("", t)
    first = next((c for c in t if c.isalpha()), "")
    ok = ACRONYMS | {w.upper() for w in exempt}
    caps = [w for w in ALLCAPS.findall(body) if w not in ok]
    listy = len(re.findall(r"^\s*(\d+[.)]|[-•+])\s", t, re.M)) >= 2
    return {
        "chars": len(t), "lines": len([l for l in t.split("\n") if l.strip()]) or 1, "emoji": len(EMOJI_RE.findall(t)),
        "starts_lowercase": (first.islower() if first and LATIN.match(first) else None),
        "ends_period": t.rstrip().endswith("."), "exclaim": ("!" in t or "！" in t), "question": ("?" in t or "？" in t),
        "allcaps": bool(caps), "emdash": ("—" in t or "–" in t), "link": bool(LINK_RE.search(t)),
        "list": listy, "digit": bool(re.search(r"\d", LINK_RE.sub("", t))),
    }

def pct(xs, q):
    xs = sorted(xs); i = min(len(xs) - 1, max(0, int(round(q * (len(xs) - 1)))))
    return xs[i]

def card_from(texts, cid, lang, kind, source, extra=None):
    texts = [t for t in texts if t and t.strip() and not re.match(r"^\s*1[.)]\s", t)]
    n = len(texts)
    if n == 0: raise SystemExit("bad input: no posts")
    F = [post_features(t) for t in texts]
    band = lambda k: {"p10": pct([f[k] for f in F], .1), "p50": pct([f[k] for f in F], .5), "p90": pct([f[k] for f in F], .9)}
    rates = {}
    for k in RATE_KEYS:
        vals = [f[k] for f in F if f[k] is not None]
        rates[k] = round(sum(vals) / len(vals), 3) if vals else None
    c = {"id": cid, "kind": kind, "source": source, "lang": lang, "n_posts": n,
         "gates_active": n >= MIN_POSTS,
         "per_post": {"chars": band("chars"), "lines": band("lines"), "emoji": band("emoji")},
         "rates": rates,
         "_doc": "Mechanics only: bands and rates. No words, openers or emoji choices from the account. House rules always win."}
    if extra: c.update(extra)
    return c

def vector(c):
    r = c["rates"]; p = c["per_post"]
    v = [math.log1p(p["chars"]["p50"]), math.log1p(p["chars"]["p90"]), p["lines"]["p50"], p["emoji"]["p50"], p["emoji"]["p90"]]
    v += [r[k] if r[k] is not None else 0.0 for k in RATE_KEYS]
    return v

def zscorer(vectors):
    cols = list(zip(*vectors)); mu = [st.mean(c) for c in cols]; sd = [st.pstdev(c) or 1.0 for c in cols]
    return lambda v: [(x - m) / s for x, m, s in zip(v, mu, sd)]

def nearest(card, pool):
    z = zscorer([vector(c) for c in pool.values()] + [vector(card)])
    q = z(vector(card))
    return sorted((math.dist(q, z(vector(c))), h) for h, c in pool.items() if h != card["id"])

def same_lang(a, b):
    return bool(set(a.split("+")) & set(b.split("+")))

def read_posts(path):
    p = Path(path); s = p.read_text(encoding="utf-8")
    if p.suffix == ".txt": return [x.strip() for x in re.split(r"^\s*---\s*$", s, flags=re.M) if x.strip()]
    d = json.loads(s)
    if isinstance(d, dict): d = d.get("rows", [])
    return [x["text"] if isinstance(x, dict) else x for x in d]

def self_test():
    ok = True
    f = post_features("THE NEW BUILD IS SO SLOW 🥺")
    ok &= f["allcaps"] and f["emoji"] == 1 and f["starts_lowercase"] is False
    f = post_features("shipped it. 3 bugs left\n— not great")
    ok &= f["emdash"] and f["digit"] and f["starts_lowercase"] is True and not f["ends_period"]
    f = post_features("1. one\n2. two\nsee example.app")
    ok &= f["list"] and f["link"]
    c = card_from(["a"] * 5, "t", "en", "owner", "owner")
    ok &= c["gates_active"] is False and c["per_post"]["chars"]["p50"] == 1
    c = card_from([f"post {i}" for i in range(40)], "t", "en", "owner", "owner")
    ok &= c["gates_active"] and set(c) >= {"per_post", "rates"} and "text" not in c
    print("persona_card self-test", "ok" if ok else "FAILED"); return 0 if ok else 1

def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    b = sub.add_parser("build"); b.add_argument("--posts", required=True); b.add_argument("--lang", required=True)
    b.add_argument("--id", default="owner"); b.add_argument("--out")
    b.add_argument("--acronyms", default="", help="comma-separated all-caps words that are not shouting (exam names, place codes)")
    c = sub.add_parser("classify"); c.add_argument("card"); c.add_argument("--refs", required=True); c.add_argument("--any-lang", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test: sys.exit(self_test())
    if a.cmd == "build":
        extra = [w.strip().upper() for w in a.acronyms.split(",") if w.strip()]
        ACRONYMS.update(extra)  # the card's rates and the gates then use the same exemptions
        c = card_from(read_posts(a.posts), a.id, a.lang, "owner" if a.id == "owner" else "reference", a.id)
        if extra: c["acronyms"] = sorted(extra)
        out = Path(a.out or f"personas/{a.id}.json"); out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {out} ({c['n_posts']} posts; per-post gates {'active' if c['gates_active'] else 'NOT_RUN (< %d posts)' % MIN_POSTS})")
        return
    if a.cmd == "classify":
        card = json.loads(Path(a.card).read_text(encoding="utf-8"))
        pool = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted(Path(a.refs).glob("*.json"))}
        pool = {h: x for h, x in pool.items() if "rates" in x and x.get("rates") and (a.any_lang or same_lang(x["lang"], card["lang"]))}
        if not pool: print("bad input: no comparable cards in --refs"); sys.exit(2)
        for dist, h in nearest(card, pool)[:3]: print(f"  near {h:24} distance {dist:.2f}")
        print("  (near = similar length, punctuation and emoji habits; it says nothing about person vs billboard)")
        return
    ap.print_help(); sys.exit(2)

if __name__ == "__main__":
    main()
