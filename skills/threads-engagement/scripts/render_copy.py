#!/usr/bin/env python3
"""
render_copy.py - format brief (facts + short slot values) -> post manifest. Same brief -> same bytes.

A brief holds only facts and short slot values, written by the owner or by a model at
temperature 0. All wording around them comes from the project's templates.json, and the
variant is picked by a hash of the brief, so nothing is left to taste. The manifest then goes
through post_check.py like any other post: FMT-* checks the format's shape (formats.json).

Usage (run from the project folder, or pass --project):
  python3 render_copy.py brief.json [--out drafts/<id>.json]
  python3 render_copy.py --self-test

Brief: {"id", "date", "product", "format": F1..F5, "subtype" (F5), "voice", "lang", "type" (optional,
  else the first type post_types.json allows), "topic", "anchors", "media", "source", "source_file", "slots": {...}}
  voice/lang default to the product's "default_voice" (else its by_type pin, else its first "voices" tone that may write the
  type and format) and "lang" (or "language") in threads.json.
Slots per format (the template decides where they go):
  F1 audience, emoji, items [{name, does, emoji?, handle?}] (3-4), mine {name, does, emoji?}
  F2 line, emoji, ask (optional; adds post 2)    F3 hook, features [..] (2-4), closer, emoji, link
  F4 problem, tried, question, emoji             F5 by subtype; "post2" is passed through as written
Project files:
  templates.json  {"F1": {"<tone>": {"<lang>": {"post1": [variants], "item", "handle", "self"}}}, ...}
                  F3: post1, post2 lists. F5: one list per subtype, plus tour_post2. F2/F4: post1, post2 (optional).
  threads.json    tones.<tone>.self_marker {"<lang>": "+ one I made", "item": {"<lang>": "mine"}},
                  tones.<tone>.feature_bullet (F3, default "+ "), products.<key>.lang (or language)/default_voice/voices/account_role.
A line whose slots are all empty or absent is dropped; an absent slot on a line that keeps other values is BLOCKED.
(writer.py pick is stricter: a set of slot values must carry every key the brief names.)
Exit: 0 rendered, 2 BLOCKED (bad brief or missing template).
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import post_gates as G  # noqa: E402

class Blocked(Exception):
    pass

def pick(variants, key):
    h = int(hashlib.sha256(key.encode("utf-8")).hexdigest(), 16)
    i = h % len(variants)
    return variants[i], i

def fill(tpl, slots):
    out = []
    for line in tpl.split("\n"):
        names = re.findall(r"{(\w+)}", line)
        if names and all(not str(slots.get(n, "")).strip() for n in names):
            continue  # every slot on this line is empty: drop the line
        missing = [n for n in names if n not in slots]
        if missing: raise Blocked(f"missing slot(s) {missing} for template line {line!r}")
        out.append(line.format(**{k: str(v) for k, v in slots.items()}))
    text = "\n".join(out)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" +([,.:?!。、])", r"\1", text)
    text = "\n".join(l.strip() for l in text.split("\n"))
    return text.strip()

def load(project):
    p = Path(project)
    f = p / "templates.json"
    if not f.exists(): raise Blocked(f"{f} not found: format wording lives in the project, never in this skill")
    cfg = json.loads((p / "threads.json").read_text(encoding="utf-8")) if (p / "threads.json").exists() else {}
    return json.loads(f.read_text(encoding="utf-8")), cfg

def default_type(fmt, sub):
    """The first post type that may carry the format (post_types.json)."""
    return (G.format_types(fmt, sub) or [None])[0]

def pick_voice(prod, fmt, typ, cfg, lang=None):
    """The product's by_type pin, else its first listed tone that may write this type and this format in this language
    (as writer.py plan picks)."""
    pin = (prod.get("by_type") or {}).get(typ)
    if pin: return pin
    fv = G.FORMATS.get(fmt, {}).get("voices")
    for v in prod.get("voices") or []:
        t = G.resolve_tone(v, cfg.get("tones")) or {}
        if (not t.get("types") or typ in t["types"]) and (not fv or v in fv) and (not lang or lang in t.get("languages", [lang])): return v
    return (prod.get("voices") or [None])[0]

def render(b, tpl, cfg):
    for k in ("id", "format"):
        if not b.get(k): raise Blocked(f"brief has no {k!r}")
    prod = (cfg.get("products") or {}).get(b.get("product") or "", {})
    fmt = b["format"]
    if fmt not in G.FORMATS: raise Blocked(f"unknown format {fmt!r} (formats: {list(G.FORMATS)})")
    lang = b.get("lang") or prod.get("lang") or prod.get("language")
    voice = b.get("voice") or prod.get("default_voice") or pick_voice(prod, fmt, b.get("type") or default_type(fmt, b.get("subtype")), cfg, (lang or "").split("+")[0])
    if not voice or not lang: raise Blocked("voice/lang not in the brief and not in the product's default_voice/voices/lang")
    tone = G.resolve_tone(voice, cfg.get("tones"))
    if tone is None: raise Blocked(f"unknown tone {voice!r}")
    try: T = tpl[fmt][voice][lang]
    except KeyError: raise Blocked(f"templates.json has no {fmt}/{voice}/{lang}")
    sm = tone.get("self_marker") or {}
    s = dict(b.get("slots", {}))
    s.setdefault("emoji", "")
    s["self_marker"] = sm.get(lang, "")
    s["item_marker"] = (sm.get("item") or {}).get(lang, "")
    key = f"{b['id']}|{fmt}|{voice}|{lang}"
    posts, tid = [], f"{fmt}.{voice}.{lang}"
    try:
        if fmt == "F1":
            items = s.pop("items"); mine = s.pop("mine")
            s["count"] = len(items)
            p1, i = pick(T["post1"], key); tid += f".v{i}"
            posts.append(fill(p1, s))
            rows = []
            for n, it in enumerate(items, 1):
                rows.append(fill(T["item"], {"n": n, "name": it["name"], "does": it["does"], "emoji": it.get("emoji", "")}))
                if it.get("handle"): rows.append(T["handle"].format(handle=it["handle"].lstrip("@")))
            rows.append(fill(T["self"], {"n": len(items) + 1, "name": mine["name"], "does": mine["does"],
                                          "emoji": mine.get("emoji", ""), "item_marker": s["item_marker"]}))
            posts.append("\n".join(rows))
        elif fmt == "F3":
            bullet = tone.get("feature_bullet") or "+ "
            s["features"] = "\n".join(bullet + f for f in s.pop("features"))
            p1, i = pick(T["post1"], key); p2, j = pick(T["post2"], key + "|p2"); tid += f".v{i}{j}"
            posts += [fill(p1, s), fill(p2, s)]
        elif fmt == "F5":
            sub = b.get("subtype")
            if sub not in T: raise Blocked(f"templates.json has no F5 subtype {sub!r} for {voice}/{lang}")
            p1, i = pick(T[sub], key); tid += f".{sub}.v{i}"
            posts.append(fill(p1, s))
            if sub == "tour": posts.append(fill(pick(T["tour_post2"], key + "|p2")[0], s))
            elif s.get("post2"): posts.append(s["post2"])
        else:  # F2, F4
            p1, i = pick(T["post1"], key); tid += f".v{i}"
            posts.append(fill(p1, s))
            if "post2" in T and str(s.get("ask", "")).strip(): posts.append(fill(T["post2"][0], s))
    except KeyError as e:
        raise Blocked(f"{fmt} brief or template is missing {e}")
    m = {"id": b["id"], "date": b.get("date"), "product": b.get("product"), "voice": voice, "format": fmt,
         "subtype": b.get("subtype"), "lang": lang, "type": b.get("type") or default_type(fmt, b.get("subtype")),
         "account_role": b.get("account_role") or prod.get("account_role"),
         "topic": b.get("topic"), "posts": posts, "media": b.get("media", {}), "anchors": b.get("anchors", []),
         "template": tid}
    for k in ("source", "source_file", "time"):
        if b.get(k): m[k] = b[k]
    return m

# ---------------------------------------------------------------- self-test (neutral fixtures)
FIX_TPL = {"F1": {"cozy-maker": {"en": {
    "post1": ["{count} small apps for {audience} {self_marker} {emoji}", "{count} apps for {audience} {self_marker} {emoji}"],
    "item": "{n}. {name}: {does} {emoji}", "handle": "@{handle}", "self": "{n}. {name}: {item_marker}. {does} {emoji}"}}}}
FIX_CFG = {"tones": {"cozy-maker": {"self_marker": {"en": "+ one I built", "item": {"en": "mine"}}}},
           "products": {"exampleapp": {"name": "Exampleapp", "default_voice": "cozy-maker", "language": "en", "account_role": "maker"}}}
FIX_BRIEF = {"id": "fx-f1", "date": "2026-01-05", "product": "exampleapp", "format": "F1", "anchors": ["3 apps"],
             "media": {"kind": "image"},
             "slots": {"audience": "people who forget to drink water", "emoji": "☕",
                       "items": [{"name": "Sipwell", "does": "a cup fills up as you log"},
                                 {"name": "Tidewater", "does": "one tap per glass, no account", "handle": "@tidewater.example"},
                                 {"name": "Glassful", "does": "a widget that nags at 3pm"}],
                       "mine": {"name": "Exampleapp", "does": "logs a glass from the lock screen"}}}

def self_test():
    ok, n = 0, 0
    def case(name, cond):
        nonlocal ok, n; n += 1; ok += bool(cond)
        print(f"{'ok ' if cond else 'BAD'} {name}")
    a, c = render(FIX_BRIEF, FIX_TPL, FIX_CFG), render(FIX_BRIEF, FIX_TPL, FIX_CFG)
    case("same brief -> same bytes", json.dumps(a, ensure_ascii=False) == json.dumps(c, ensure_ascii=False))
    case("F1 post 1 = count + audience + marker", re.match(r"^3 (small )?apps for people who forget to drink water \+ one I built ☕$", a["posts"][0]))
    case("F1 list: 3 + ours last with the item marker", a["posts"][1].split("\n")[-1] == "4. Exampleapp: mine. logs a glass from the lock screen")
    case("handle line follows its item", "@tidewater.example" in a["posts"][1].split("\n"))
    case("empty emoji leaves no trailing space", not any(l.endswith(" ") for p in a["posts"] for l in p.split("\n")))
    case("type defaults from formats.json", a["type"] == "pitch")
    E, _ = G.format_errors(a, a["posts"], G.resolve_tone("cozy-maker", FIX_CFG["tones"]), "cozy-maker", "en")
    case("rendered F1 passes FMT-*", E == [])
    bad = json.loads(json.dumps(a)); bad["posts"][1] = "\n".join(bad["posts"][1].split("\n")[:-1]); bad["media"] = {}
    E, _ = G.format_errors(bad, bad["posts"], G.resolve_tone("cozy-maker", FIX_CFG["tones"]), "cozy-maker", "en")
    case("ours missing + no image -> FMT-STRUCT and FMT-MEDIA", any(e.startswith("FMT-STRUCT") for e in E) and any(e.startswith("FMT-MEDIA") for e in E))
    cfg2 = {"tones": FIX_CFG["tones"], "products": {"exampleapp": {"lang": "en", "voices": ["mascot-banter", "cozy-maker"]}}}
    case("no voice in the brief: first listed tone the type and format allow, lang from 'lang'",
         render(FIX_BRIEF, FIX_TPL, cfg2)["voice"] == "cozy-maker" and render(FIX_BRIEF, FIX_TPL, cfg2)["lang"] == "en")
    case("no voice in the brief: a tone without the product's language is skipped",
         pick_voice({"voices": ["cozy-maker", "dev-receipt"]}, "F1", "pitch", {}, "vi") == "dev-receipt" and pick_voice({"voices": ["cozy-maker", "dev-receipt"]}, "F1", "pitch", {}, "en") == "cozy-maker")
    for label, brief in (("missing slot -> BLOCKED", dict(FIX_BRIEF, slots={k: v for k, v in FIX_BRIEF["slots"].items() if k != "audience"})),
                         ("no template for tone/lang -> BLOCKED", dict(FIX_BRIEF, lang="ja"))):
        try: render(brief, FIX_TPL, FIX_CFG); case(label, False)
        except Blocked: case(label, True)
    print(f"render_copy self-test {'ok' if ok == n else 'FAILED'} ({ok}/{n})")
    return 0 if ok == n else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief", nargs="?"); ap.add_argument("--out"); ap.add_argument("--project", default=".")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test: sys.exit(self_test())
    if not a.brief: ap.error("give a brief.json or --self-test")
    try:
        tpl, cfg = load(a.project)
        m = render(json.loads(Path(a.brief).read_text(encoding="utf-8")), tpl, cfg)
    except Blocked as e:
        print(f"BLOCKED  {e}"); sys.exit(2)
    txt = json.dumps(m, ensure_ascii=False, indent=1)
    if a.out: Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(txt + "\n", encoding="utf-8")
    print(txt)
    print(f"next: python3 post_check.py --project {a.project} post {a.out or '<manifest>'}", file=sys.stderr)

if __name__ == "__main__":
    main()
