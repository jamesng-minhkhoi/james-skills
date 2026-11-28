#!/usr/bin/env python3
"""
writer.py - everything around the words is code: material intake, the week plan, the writer brief,
picking among drafts, approval, and plan weights learned from outcomes. Only the wording comes from
a writer (a person or a model). Same inputs -> same plan, same brief, same pick.

Run from the project folder (or pass --project, before or after the subcommand). Project files, none of them in this skill:
  material/ + material/ledger.jsonl   the owner's material, logged and hash-chained
  threads.json                        products, tones, plan settings (see post_check.py)
  drafts/<id>.json                    one manifest per planned post; drafts/<id>.candidates.json from the writer
  drafts/<week>-replies.json          reply slots for the week
  briefs/<id>.md                      the exact prompt for one slot
  approved/<brief_sha>-<model>.json   approved text, reused when the same brief comes back
  history.jsonl                       approved posts and replies (duplicate and opener checks read it)
  plan_weights.json                   type weights from outcomes (writer.py weights)

Owner-only commands (an agent never runs these): material add|adopt|retire, approve.
  writer.py material add <file> --kind note --date 2026-11-26 [--type life] [--about "..."] [--sidecar "numbers in an image"]
  writer.py material add --text "what happened" --kind note --date 2026-11-26
  writer.py material adopt <files in material/> [--kind K --date D]   log files already there (read them first)
  writer.py material retire <file> --reason "..."                     a changed or withdrawn file stops being material
  writer.py approve drafts/<id>.json | drafts/<week>-replies.json      a PASS only; writes approved/ and history.jsonl
Anyone:
  writer.py material list | verify
  writer.py setup [--product exampleapp]                              read-only: what the project still needs (writes nothing)
  writer.py media drafts/<id>.json | --week-of 2026-12-01             attach an image (material, assets.json) or print a capture list
  writer.py media drafts/<id>.json --caption "..."                    a screenshot-plate caption, gated like post text
  writer.py plan --week-of 2026-12-01 --product exampleapp [--posts 5]   rerun after new material: fills the empty slots
  writer.py slot --date 2026-11-29 --product exampleapp [--file material/x] [--type T] [--time HH:MM]   one post on one day
  writer.py brief drafts/<id>.json [--model <id>] [--fresh]           writes briefs/<id>.md, or reuses approved text
  writer.py pick drafts/<id>.json                                      gate every candidate, keep the best PASS
  writer.py check drafts/<id>.json | --week-of 2026-12-01              post_check on the right files, with history.jsonl
  writer.py weights --ledger outcomes.jsonl                            references/learning-ledger.md records
  writer.py regress --show | --agent-cmd "<writer reading a brief on stdin>"   fixture week through a live writer (user-run)
  writer.py --self-test
Exit: 0 ok/PASS, 1 FAIL (rewrite), 2 BLOCKED (input or owner action needed).
"""
import argparse, datetime as dt, hashlib, io, json, math, re, shutil, sys, tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import post_check as PC  # noqa: E402
import post_gates as G   # noqa: E402
import render_copy as RC  # noqa: E402  format slots: template + slot values -> posts
import media as MD        # noqa: E402  the owner's asset library (assets.json)

KIND_TYPES = {k: v for k, v in G.TYPES["kind_types"].items() if k != "_doc"}
TEXTURE = set(G.TYPES["groups"]["texture"])
N_CANDIDATES = 5
MAX_ROUNDS = 3
WEIGHT_BOUNDS = (0.5, 1.5)
DEFAULT_PLAN = {"posts_per_week": 5, "rest_days": 2, "max_pitch": 1, "replies_per_post": 4,
                "windows": ["07:30-09:00", "12:00-13:30", "19:30-22:00"]}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".gif", ".mp4", ".mov"}

def sha(s): return hashlib.sha256(s.encode("utf-8")).hexdigest()
def h_int(*parts): return int(sha("|".join(map(str, parts))), 16)
def slug(s, n=40): return (re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:n].strip("-")) or "item"
def load_json(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def save_json(p, d): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
def blocked(msg): print(f"BLOCKED  {msg}"); return 2

# ---------------------------------------------------------------- 1. material intake (owner only)
def material_text(rel):
    """Text the gate grounds against for a logged file: the file, or an image's sidecar."""
    p = G.MATERIAL / rel
    if p.suffix.lower() in IMAGE_EXT:
        side = next((q for q in (p.with_suffix(".txt"), p.with_suffix(".md")) if q.is_file()), None)
        return side.read_text(encoding="utf-8", errors="replace") if side else ""
    return p.read_text(encoding="utf-8", errors="replace")

def material_add(src=None, text=None, kind=None, date=None, type_hint=None, about=None, sidecar=None):
    if kind not in KIND_TYPES: return blocked(f"--kind must be one of {sorted(KIND_TYPES)}")
    try: dt.date.fromisoformat(date or "")
    except ValueError: return blocked("--date must be YYYY-MM-DD: the day it happened")
    if type_hint and type_hint not in G.TYPES["types"]: return blocked(f"--type must be one of {list(G.TYPES['types'])}")
    if (src is None) == (text is None): return blocked("give a file or --text, not both")
    if kind == "ask":
        q = text if text is not None else (Path(src).read_text(encoding="utf-8", errors="replace") if Path(src).suffix.lower() in {".md", ".txt"} else "")
        if q.count("?") + q.count("？") != 1: return blocked("an ask is one question, with exactly one '?': log each question on its own")
    broken = chain_broken()
    if broken: return blocked(broken)
    G.MATERIAL.mkdir(parents=True, exist_ok=True)
    ext = Path(src).suffix.lower() if src else ".md"
    stem = re.sub(r"^\d{4}-\d\d-\d\d-[a-z]+-", "", Path(src).stem) if src else text[:40]
    base = f"{date}-{kind}-{slug(about or stem)}"
    dest = G.MATERIAL / f"{base}{ext}"; i = 2
    while dest.exists() or dest.with_suffix(".txt").exists(): dest = G.MATERIAL / f"{base}-{i}{ext}"; i += 1
    if src: shutil.copyfile(src, dest)
    else: dest.write_text(text.rstrip() + "\n", encoding="utf-8")
    side = None
    if sidecar:
        if ext not in IMAGE_EXT: dest.unlink(); return blocked("--sidecar is for an image or video: it states what the image shows")
        side = dest.with_suffix(".txt"); side.write_text(sidecar.rstrip() + "\n", encoding="utf-8")
    ground = material_text(dest.name)
    extra = [raw for raw, v in G.post_numbers([G.FC.SOURCE_DATE.sub(" ", about or "")], None) if v and not (v & G.num_values(ground))]
    if extra:
        dest.unlink(); side and side.unlink()
        return blocked(f"--about says '{extra[0]}', the material doesn't. Say only what the file shows")
    if side: G.ledger_append({"file": side.name, "sha256": G.file_sha(side), "kind": kind, "date": date, "sidecar_of": dest.name,
                              "added": dt.date.today().isoformat()})
    e = G.ledger_append({"file": dest.name, "sha256": G.file_sha(dest), "kind": kind, "date": date, "type": type_hint,
                         "about": about, "added": dt.date.today().isoformat()})
    print(f"logged   material/{dest.name}  ({kind}, {date}{', type ' + type_hint if type_hint else ''}; ledger entry {e['n']})")
    return 0

def chain_broken():
    """The reason the ledger can't be appended to, or None (a missing ledger is fine: the first add creates it)."""
    if not (G.MATERIAL / G.LEDGER_NAME).exists(): return None
    return G.ledger_read()[1]

def material_retire(files, reason):
    """Owner only. Marks logged files as no longer material (changed, wrong, or withdrawn). The history stays in the chain."""
    if not reason: return blocked("--reason is required: say why the file is retired")
    if not (G.MATERIAL / G.LEDGER_NAME).exists(): return blocked("no material/ledger.jsonl")
    rows, why = G.ledger_read()
    if rows is None: return blocked(why)
    logged = {e["file"] for e in rows}
    for f in files:
        name = Path(f).name
        if name not in logged: return blocked(f"material/{name} is not in the ledger")
        e = G.ledger_append({"file": name, "retired": True, "reason": reason, "added": dt.date.today().isoformat()})
        print(f"retired  material/{name}  (ledger entry {e['n']}): drafts that use it are BLOCKED; add the new version with 'material add'")
    return 0

def material_adopt(files, kind=None, date=None):
    broken = chain_broken()
    if broken: return blocked(broken)
    rows = G.ledger_read()[0] if (G.MATERIAL / G.LEDGER_NAME).exists() else []
    logged = {e["file"] for e in rows or []}
    for f in files:
        p = Path(f).resolve()
        if G.MATERIAL.resolve() not in p.parents or p.name == G.LEDGER_NAME: return blocked(f"{f} is not a file in material/")
        if p.name in logged: print(f"skip     material/{p.name} (already logged)"); continue
        mm = re.match(r"(\d{4}-\d\d-\d\d)-([a-z]+)", p.name)
        k, d = kind or (mm and mm.group(2)), date or (mm and mm.group(1))
        if k not in KIND_TYPES or not d: return blocked(f"{p.name}: pass --kind and --date (name it <date>-<kind>-... to skip them)")
        G.ledger_append({"file": p.name, "sha256": G.file_sha(p), "kind": k, "date": d, "adopted": True, "added": dt.date.today().isoformat()})
        print(f"logged   material/{p.name}  ({k}, {d}; adopted)")
    return 0

def used_sources(drafts_dir, history_path):
    used = set()
    for f in sorted(Path(drafts_dir).glob("*.json")) if Path(drafts_dir).exists() else []:
        try: d = load_json(f)
        except json.JSONDecodeError: continue
        for m in d if isinstance(d, list) else [d]:
            if isinstance(m, dict) and m.get("source_file"): used.add(Path(m["source_file"]).name)
    if history_path and Path(history_path).exists():
        for line in Path(history_path).read_text(encoding="utf-8").splitlines():
            if line.strip() and json.loads(line).get("source_file"): used.add(Path(json.loads(line)["source_file"]).name)
    return used

def material_list(drafts_dir, history_path):
    rows, why = G.ledger_read()
    if rows is None: return blocked(why)
    used = used_sources(drafts_dir, history_path)
    for e in rows:
        if e.get("sidecar_of"): continue
        print(f"{'used ' if e['file'] in used else 'free '} {e['date']}  {e['kind']:10} {e.get('type') or '-':9} material/{e['file']}")
    return 0

def material_verify():
    if not (G.MATERIAL / G.LEDGER_NAME).exists(): return blocked("no material/ledger.jsonl yet: the owner logs material with 'material add'")
    rows, why = G.ledger_read()
    if rows is None: return blocked(why)
    latest = {}
    for e in rows: latest[e["file"]] = e
    live = [e for e in latest.values() if not e.get("retired")]
    bad = [e["file"] for e in live if not (G.MATERIAL / e["file"]).is_file() or G.file_sha(G.MATERIAL / e["file"]) != e["sha256"]]
    loose = sorted(p.name for p in G.MATERIAL.iterdir() if p.is_file() and p.name != G.LEDGER_NAME and p.name not in latest)
    print(f"chain    intact, {len(rows)} entries, {len(live)} live files, {len(latest) - len(live)} retired")
    for f in bad: print(f"FAIL     material/{f} changed or missing since it was logged: restore the original bytes, "
                        f"or retire it ('material retire {f} --reason ...') and add the new version")
    for f in loose: print(f"warn     material/{f} is not logged; the gate won't read it")
    print(f"{'PASS     every live file matches its entry' if not bad else f'FAIL     {len(bad)} live file(s) changed or missing'}")
    return 1 if bad else 0

# ---------------------------------------------------------------- 2. the week plan
def summary(e):
    """The 'source' line for a manifest: kind, date and the owner's own words (never the agent's)."""
    txt = (e.get("about") or material_text(e["file"]).strip().split("\n")[0] or f"image {e['file']}").strip()
    txt = re.sub(rf"^\s*(?:{e['kind']}\s*)?(?:\w+\s+)?\d{{4}}-\d\d-\d\d\s*:\s*", "", txt, flags=re.I)
    if len(txt) > 140: txt = txt[:140].rsplit(" ", 1)[0]
    return f"{e['kind']} {e['date']}: {txt}"

def pick_types(avail, n, weights, max_pitch, prior=(), ok=None):
    """Assign a type to up to n entries (freshest first). prior = types already in the week, counted in the mix.
    ok = the types the product has a tone for (voice_map); others are never assigned."""
    chosen, total = [], n + len(prior)
    need_tex = math.ceil(total * 0.5)
    for e in avail:
        if len(chosen) == n: break
        cands = [e["type"]] if e.get("type") else [t for t in KIND_TYPES[e["kind"]] if t != "pitch"]
        types = list(prior) + [t for _, t in chosen]
        tex = sum(t in TEXTURE for t in types); pit = sum(t == "pitch" for t in types)
        if need_tex - tex >= n - len(chosen): cands = [t for t in cands if t in TEXTURE]
        cands = [t for t in cands if (t != "pitch" or pit < max_pitch) and (ok is None or t in ok)]
        if not cands: continue
        def score(t):
            s = weights.get(t, 1.0) * (1.5 if t in TEXTURE and tex < need_tex else 1.0)
            return s * (0.5 if types and types[-1] == t else 1.0)
        best = max(cands, key=lambda t: (score(t), -cands.index(t)))
        chosen.append((e, best))
    return chosen

def hhmm(m): return f"{m // 60:02d}:{m % 60:02d}"

def free_material(drafts_dir, history_path, on_or_before):
    """Logged, unchanged, not retired, not used by a draft or history, dated on or before the day. Freshest first.
    (entries, None) or (None, reason). A missing ledger is an empty one: the answer is then 'collect'."""
    if not (G.MATERIAL / G.LEDGER_NAME).exists(): return [], None
    rows, why = G.ledger_read()
    if rows is None: return None, why
    latest = {}
    for e in rows: latest[e["file"]] = e
    used = used_sources(drafts_dir, history_path)
    ok = [e for e in latest.values() if not e.get("sidecar_of") and not e.get("retired") and e["file"] not in used
          and dt.date.fromisoformat(e["date"]) <= on_or_before and (G.MATERIAL / e["file"]).is_file()
          and G.file_sha(G.MATERIAL / e["file"]) == e["sha256"]]
    return sorted(ok, key=lambda e: (e["date"], e["n"]), reverse=True), None

def make_manifest(e, t, day, minute, plan, product, prod, topic=None, tpl=None, fmt=None):
    """fmt=(format, subtype) pins a format; otherwise one the product lists is chosen when it fits (seeded by product and day)."""
    ok = prod.get("_voice")
    t = t or next((x for x in G.TYPES["groups"]["texture"] if ok is None or x in ok), "life")
    voice = voice_of(prod, t)
    m = {"id": f"{day}-{slug(product)}-{t}", "date": day, "time": hhmm(minute), "product": product, "lang": prod["lang"], "type": t,
         "voice": voice, "source": summary(e) if e else "", "source_file": f"material/{e['file']}" if e else "",
         "trigger": "T1" if e and t == "proof" and re.search(r"\d", G.FC.SOURCE_DATE.sub("", material_text(e["file"]))) else "T6",
         "posts": [], "plan": plan}
    if fmt is None and tpl and e:
        opts = [(f, u) for f, u in format_options(prod) if t in G.format_types(f, u) and not format_unfit(f, u, voice, prod["lang"], e, tpl, prod)]
        fmt = opts[h_int(product, day, "fmt") % len(opts)] if opts else None
    if fmt:
        m["format"] = fmt[0]
        if fmt[1]: m["subtype"] = fmt[1]
        med = media_for(fmt[0], fmt[1], e)
        if med: m["media"] = med
    if topic: m["topic"] = topic
    if not e: m["plan"]["collect"] = (f"a {'/'.join(sorted(TEXTURE - {'origin'}))} moment from the owner (note, photo, message), "
                                      f"or a question they want to ask (kind ask), dated on or before {plan.get('week_of') or day}")
    return m

def unique_id(m, drafts_dir, taken):
    base, k = m["id"], 2
    while m["id"] in taken or (Path(drafts_dir) / f"{m['id']}.json").exists(): m["id"] = f"{base}-{k}"; k += 1
    taken.add(m["id"]); return m

def week_slots(drafts_dir, week_of):
    """[(path, manifest)] planned for this week by 'plan', in slot order."""
    out = []
    for f in sorted(Path(drafts_dir).glob("*.json")) if Path(drafts_dir).exists() else []:
        if f.name.endswith(".candidates.json"): continue
        try: d = load_json(f)
        except json.JSONDecodeError: continue
        if isinstance(d, dict) and (d.get("plan") or {}).get("week_of") == week_of: out.append((f, d))
    return sorted(out, key=lambda x: x[1]["plan"].get("slot", 0))

def fmt_tag(m): return f"  [{m['format']}{'/' + m['subtype'] if m.get('subtype') else ''}]" if m.get("format") else ""

def formats_or_block(prod):
    """(templates, None), or (None, why) when the product lists formats the project cannot render."""
    if not prod.get("formats"): return {}, None
    bad = [x for x in prod["formats"] if parse_format(x)[2] and not (G.FORMATS.get(x) or {}).get("subtypes")]  # bare "F5" = every subtype
    if bad: return None, f"threads.json formats {bad}: {parse_format(bad[0])[2]}"
    tpl = templates()
    if not tpl: return None, "the product lists formats but the project has no templates.json (the wording around slot values lives there)"
    return tpl, None

def product_or_block(cfg, product):
    prod = (cfg.get("products") or {}).get(product)
    if not prod: return None, f"product '{product}' is not in threads.json products"
    prod = dict(prod, lang=prod.get("lang") or prod.get("language"))
    if not prod.get("voices") or not prod.get("lang"): return None, f"{product} needs 'lang' and 'voices' (its tones) in threads.json"
    return dict(prod, _voice=voice_map(cfg, prod)), None

def other_products(drafts_dir, history_path, product):
    """Other products whose posts or replies are already in this project's drafts/ or history: {product: a file naming it}."""
    out = {}
    for f in sorted(Path(drafts_dir).glob("*.json")) if Path(drafts_dir).exists() else []:
        try: d = load_json(f)
        except json.JSONDecodeError: continue
        for m in d if isinstance(d, list) else [d]:
            if isinstance(m, dict) and m.get("product") and m["product"] != product: out.setdefault(m["product"], f.name)
    if history_path and Path(history_path).exists():
        for line in Path(history_path).read_text(encoding="utf-8").splitlines():
            r = json.loads(line) if line.strip() else {}
            if r.get("product") and r["product"] != product: out.setdefault(r["product"], Path(history_path).name)
    return out

def one_account_why(drafts_dir, history_path, product):
    other = other_products(drafts_dir, history_path, product)
    if not other: return None
    return (f"this project already holds posts for {', '.join(f'{p} ({f})' for p, f in sorted(other.items()))}: a writer project is one "
            f"account (one feed, ledger and history). Give {product} its own project folder (--project)")

def voice_map(cfg, prod):
    """{post type: tone} for the types this product can write: its by_type pin, else the first listed tone whose
    rules allow the type and the product's language. A type with no such tone is left out, so plan never schedules it.
    An unknown tone is kept as is: post_check reports it (PC-VOICE-INPUT)."""
    out, lang = {}, prod["lang"].split("+")[0]
    for t in G.TYPES["types"]:
        pin = (prod.get("by_type") or {}).get(t)
        for v in ([pin] if pin else prod["voices"]):
            T = G.resolve_tone(v, cfg.get("tones"))
            if T is None or ((not T.get("types") or t in T["types"]) and lang in T.get("languages", [lang])):
                out[t] = v; break
    return out

def voice_of(prod, t):
    return (prod.get("_voice") or {}).get(t) or (prod.get("by_type") or {}).get(t) or prod["voices"][0]

def reply_voice(cfg, prod):
    """Replies are conversation: the first listed tone that has the product's language and is not limited to some post
    types (never a pitch-only promo tone)."""
    lang = prod["lang"].split("+")[0]
    for v in prod["voices"]:
        t = G.resolve_tone(v, cfg.get("tones")) or {}
        if not t.get("types") and lang in t.get("languages", [lang]): return v
    return prod["voices"][0]

def no_type_why(prod, product, t):
    return (f"no tone of {product} writes {t} posts in {prod['lang']} (its tones {prod['voices']}, by_type {prod.get('by_type') or {}}). "
            f"That is the owner's call: add a tone that writes {t} to products.{product}.voices, or pin one in by_type, in threads.json")

# ---------------------------------------------------------------- formats: wording from templates.json, never free text
def templates():
    """The project's templates.json, or {} when it has none."""
    try: return RC.load(G.PROJECT)[0]
    except RC.Blocked: return {}

def parse_format(x):
    """'F1' or 'F5/origin' -> (format, subtype, None) or (None, None, why)."""
    f, _, sub = (x or "").partition("/")
    F = G.FORMATS.get(f)
    if not F: return None, None, f"unknown format {x!r} (formats: {list(G.FORMATS)})"
    subs = F.get("subtypes") or {}
    if subs and sub not in subs: return None, None, f"{f} needs a subtype: {', '.join(f + '/' + k for k in subs)}"
    if not subs and sub: return None, None, f"{f} has no subtypes"
    return f, sub or None, None

def format_options(prod):
    """The product's threads.json "formats", expanded to (format, subtype). F3 (a screen demo) is never planned automatically."""
    out = []
    for x in prod.get("formats") or []:
        f, _, sub = x.partition("/")
        if f == "F3" or f not in G.FORMATS: continue
        subs = G.FORMATS[f].get("subtypes") or {}
        out += [(f, u) for u in ([sub] if sub else list(subs) or [None]) if u is None or u in subs]
    return out

def format_unfit(f, sub, voice, lang, e, tpl, prod):
    """None when (f, sub) can carry this slot's tone, language, material and Topic; else why not."""
    F = G.FORMATS[f]; label = f + (f"/{sub}" if sub else ""); why = []
    if voice not in F["voices"]: why.append(f"{label} is specified for {F['voices']}, not {voice}")
    if ((F.get("subtypes") or {}).get(sub) or {}).get("topic", F.get("topic")) == "required" and not prod.get("topics"):
        why.append(f"{label} needs a native Topic: the owner lists the product's topics in threads.json")
    T = ((tpl.get(f) or {}).get(voice) or {}).get(lang)
    if not T or (sub and sub not in T): why.append(f"templates.json has no {label} for {voice}/{lang}")
    kinds = F["subtypes"][sub].get("media", []) if sub else F.get("media", {}).get("kinds", [])
    needed = bool(kinds) if sub else F.get("media", {}).get("required", False)
    if needed and f != "F1" and not (e and Path(e["file"]).suffix.lower() in IMAGE_EXT):
        why.append(f"{label} needs the owner's {'/'.join(kinds)} as its material (F1's image is rendered; the others are captured)")
    return "; ".join(why) or None

def media_for(f, sub, e):
    F = G.FORMATS[f]
    kinds = F["subtypes"][sub].get("media", []) if sub else F.get("media", {}).get("kinds", [])
    if f == "F1": return {"kind": "image", "render": "F1.icon-row"}
    if not kinds or not (e and Path(e["file"]).suffix.lower() in IMAGE_EXT): return {}
    video = Path(e["file"]).suffix.lower() in {".mp4", ".mov"}
    med = {"kind": next((k for k in kinds if (k == "video") == video), kinds[0]), "file": f"material/{e['file']}"}
    proof = material_text(e["file"]).strip()
    if F.get("media", {}).get("proof_required") and proof: med["proof"] = proof[:200]  # the owner's sidecar: what the screenshot shows
    return med

ASK_CAP = G.TYPES["ask"]["max_per_week"]

def cap_asks(avail, already=0):
    """Keep at most ASK_CAP ask files a week (freshest first); the rest stay free for later weeks."""
    out, n = [], already
    for e in avail:
        if e["kind"] == "ask":
            if n >= ASK_CAP: continue
            n += 1
        out.append(e)
    return out

def plan_week(cfg, week_of, product, n=None, drafts_dir="drafts", history_path=None, weights=None, write=True):
    """New week: plan n slots. Week already planned: keep slots that have material, fill empty ones with new material."""
    prod, why = product_or_block(cfg, product)
    if why: return blocked(why), []
    tpl, why = formats_or_block(prod)
    if why: return blocked(why), []
    S = dict(DEFAULT_PLAN, **cfg.get("plan", {}))
    start = dt.date.fromisoformat(week_of); seed = f"{product}|{week_of}"
    avail, why = free_material(drafts_dir, history_path, start)
    if why: return blocked(why), []
    W = (weights or {}).get("type", {})
    why = one_account_why(drafts_dir, history_path, product)
    if why: return blocked(why), []
    tex = [t for t in G.TYPES["groups"]["texture"] if t in prod["_voice"]]
    if not tex: return blocked(no_type_why(prod, product, "texture (" + "/".join(G.TYPES["groups"]["texture"]) + ")") +
                               ": a week is at least half texture posts"), []
    existing = week_slots(drafts_dir, week_of)
    taken = set()
    if existing:
        kept = [(f, m) for f, m in existing if m.get("source_file")]
        empty = [(f, m) for f, m in existing if not m.get("source_file")]
        fills = pick_types(cap_asks(avail, sum(G.FC.is_ask(m.get("source")) for _, m in kept)), len(empty), W, S["max_pitch"],
                           prior=[m["type"] for _, m in kept], ok=prod["_voice"])
        ms = [m for _, m in kept]
        for (f, old), (e, t) in zip(empty, fills):
            mm = old["time"].split(":"); new = make_manifest(e, t, old["date"], int(mm[0]) * 60 + int(mm[1]), dict(old["plan"]), product, prod, old.get("topic"), tpl)
            new["plan"].pop("collect", None)
            if write: f.unlink()
            new = unique_id(new, drafts_dir, taken)
            if write: save_json(Path(drafts_dir) / f"{new['id']}.json", new)
            ms.append(new)
        ms += [m for _, m in empty[len(fills):]]
        ms.sort(key=lambda m: m["plan"]["slot"])
        n = len(ms)
    else:
        n = n or S["posts_per_week"]
        if n > 7 - max(1, S["rest_days"]): return blocked(f"{n} posts leaves fewer than {max(1, S['rest_days'])} rest days"), []
        chosen = pick_types(cap_asks(avail), n, W, S["max_pitch"], ok=prod["_voice"])
        days = sorted(sorted(range(7), key=lambda d: h_int(seed, "day", d))[:n])
        slots = list(chosen) + [(None, None)] * (n - len(chosen))
        for i in range(1, len(slots)):  # no two pitch posts in a row
            if slots[i][1] == "pitch" and slots[i - 1][1] == "pitch":
                j = next((k for k in range(i + 1, len(slots)) if slots[k][1] != "pitch"), None)
                if j: slots[i], slots[j] = slots[j], slots[i]
        wins = [tuple(int(x) * 60 + int(y) for x, y in (w.split("-")[0].split(":"), w.split("-")[1].split(":"))) for w in S["windows"]]
        topics = prod.get("topics") or []
        ms = []
        for i, ((e, t), d) in enumerate(zip(slots, days)):
            day = (start + dt.timedelta(days=d)).isoformat()
            a, b = wins[(h_int(seed, "win", i) + i) % len(wins)]
            minute = a + (h_int(seed, "min", i) % max(1, b - a)) // 5 * 5
            m = make_manifest(e, t, day, minute, {"week_of": week_of, "seed": seed, "slot": i}, product, prod,
                              topics[(h_int(seed, "topic") + i) % len(topics)] if topics else None, tpl)
            m = unique_id(m, drafts_dir, taken) if write else m
            if write: save_json(Path(drafts_dir) / f"{m['id']}.json", m)
            ms.append(m)
    rf = Path(drafts_dir) / f"{week_of}-replies.json"
    if write and not rf.exists():
        save_json(rf, [{"id": f"{week_of}-r{j + 1:02d}", "date": week_of, "lang": prod["lang"], "voice": reply_voice(cfg, prod), "product": product,
                        "target": "stranger", "invited": False, "parent": "", "text": ""} for j in range(S["replies_per_post"] * n)])
    short = sum(1 for m in ms if not m["source_file"])
    for m in ms:
        print(f"planned  {m['date']} {m['time']}  {m['type']:9} {m['voice']:22} {m['source_file'] or 'NO MATERIAL: ' + m['plan']['collect']}{fmt_tag(m)}")
    if short: print(f"collect  {short} more moment(s) from the owner, then rerun this plan: it keeps the filled slots and fills the empty ones")
    return (2 if short else 0), ms

def plan_slot(cfg, date, product, drafts_dir, history_path, file=None, type_hint=None, time=None, weights=None, fmt=None):
    """One post on one day (e.g. tomorrow) from the given or freshest free material. fmt='F1' or 'F5/origin' pins a format
    (the only way to get F3, a disclosed screen demo)."""
    prod, why = product_or_block(cfg, product)
    if why: return blocked(why)
    why = one_account_why(drafts_dir, history_path, product)
    if why: return blocked(why)
    tpl, why = formats_or_block(prod)
    if why: return blocked(why)
    pinned = None
    if fmt:
        f, sub, why = parse_format(fmt)
        if why: return blocked(why)
        if (f, sub) not in [(a, b) for x in prod.get("formats") or [] for a, b in
                            ([(x.partition("/")[0], u) for u in (G.FORMATS.get(x, {}).get("subtypes") or {})] if "/" not in x and G.FORMATS.get(x, {}).get("subtypes")
                             else [(x.partition("/")[0], x.partition("/")[2] or None)])]:
            return blocked(f"{fmt} is not in {product}'s formats in threads.json ({prod.get('formats') or 'none'}); the owner adds it there first")
        fts = G.format_types(f, sub)
        if not fts: return blocked(f"no post type carries {fmt} (post_types.json)")
        if type_hint and type_hint not in fts: return blocked(f"{fmt} carries {fts} posts, not {type_hint}")
        type_hint, pinned = type_hint or fts[0], (f, sub)
        tpl = tpl or templates()
    d = dt.date.fromisoformat(date)
    avail, why = free_material(drafts_dir, history_path, d)
    if why: return blocked(why)
    if file: avail = [e for e in avail if e["file"] == Path(file).name]
    if type_hint: avail = [dict(e, type=type_hint) for e in avail]
    # a type the owner asked for (--type, or the material's own hint) is honoured: the week's texture quota is for planned
    # weeks, and 'check --week-of' still judges the mix
    asked = type_hint or (avail[0].get("type") if avail else None)
    if asked and asked not in prod["_voice"]: return blocked(no_type_why(prod, product, asked))
    chosen = ([(avail[0], asked)] if avail else []) if asked else pick_types(avail, 1, (weights or {}).get("type", {}), 1, ok=prod["_voice"])
    if not chosen: return blocked(f"no free logged material dated on or before {date}{' matching ' + file if file else ''}: "
                                  "collect a moment from the owner (note, photo, message) and have them log it")
    e, t = chosen[0]
    if pinned:
        voice = voice_of(prod, t)
        why = format_unfit(*pinned, voice, prod["lang"], e, tpl, prod)
        if why: return blocked(why)
    if time: hh, mi = map(int, time.split(":")); minute = hh * 60 + mi
    else:
        S = dict(DEFAULT_PLAN, **cfg.get("plan", {})); w = S["windows"][h_int(product, date, "win") % len(S["windows"])]
        a, b = (int(x) * 60 + int(y) for x, y in (w.split("-")[0].split(":"), w.split("-")[1].split(":")))
        minute = a + (h_int(product, date, "min") % max(1, b - a)) // 5 * 5
    topics = prod.get("topics") or []
    m = unique_id(make_manifest(e, t, date, minute, {"week_of": None, "seed": f"{product}|{date}", "slot": 0, "single": True}, product, prod,
                                topics[h_int(product, date, "topic") % len(topics)] if topics else None, tpl=tpl, fmt=pinned), drafts_dir, set())
    save_json(Path(drafts_dir) / f"{m['id']}.json", m)
    print(f"planned  {m['date']} {m['time']}  {m['type']:9} {m['voice']:22} {m['source_file']}{fmt_tag(m)}  -> drafts/{m['id']}.json")
    return 0

# ---------------------------------------------------------------- 3. the brief
def tone_line(t, lang, emin=0):
    L = t["limits"]; bits = [f"case: {t['case']}", f"emoji {emin}-{L['emoji_max']}" + (" in post 1" if emin else ""), f"'!' at most {t['exclaim_max']}",
                             f"'?' at most {t['question_max']}", f"at most {L['lines']} lines"]
    if (t.get("pronoun_first") or {}).get(lang): bits.append(f"first person: {', '.join(t['pronoun_first'][lang])}")
    if (t.get("pronoun_first_banned") or {}).get(lang): bits.append(f"never: {', '.join(t['pronoun_first_banned'][lang])}")
    if t.get("palette"): bits.append(f"emoji only from: {' '.join(t['palette'])}")
    return "; ".join(bits)

COMPUTED_SLOTS = {"count", "self_marker", "item_marker", "n"}

def format_shown(m, T):
    """[(label, template line)] this slot renders with: the same variants render_copy picks."""
    f, sub = m["format"], m.get("subtype"); key = f"{m['id']}|{f}|{m['voice']}|{m['lang']}"
    if f == "F1": return [("post 1", RC.pick(T["post1"], key)[0]), ("each other app", T["item"])] + ([("its handle", T["handle"])] if "handle" in T else []) + [("ours, last", T["self"])]
    if f == "F3": return [("post 1", RC.pick(T["post1"], key)[0]), ("post 2", RC.pick(T["post2"], key + "|p2")[0])]
    if f == "F5": return [("post 1", RC.pick(T[sub], key)[0])] + ([("post 2", RC.pick(T["tour_post2"], key + "|p2")[0])] if sub == "tour" else [])
    return [("post 1", RC.pick(T["post1"], key)[0])] + ([("post 2 (only when ask is set)", T["post2"][0])] if T.get("post2") else [])

def slot_names(m, T):
    """(required, optional) slot keys a set of values must carry. F1's rows take their names from items and mine."""
    shown = format_shown(m, T)
    if m["format"] == "F1":
        return sorted(set(re.findall(r"{(\w+)}", shown[0][1])) - COMPUTED_SLOTS | {"items", "mine"}), []
    req = {n for lab, t in shown if "only when" not in lab for n in re.findall(r"{(\w+)}", t)} - COMPUTED_SLOTS
    opt = {n for lab, t in shown if "only when" in lab for n in re.findall(r"{(\w+)}", t)} - COMPUTED_SLOTS - req
    return sorted(req), sorted(opt) + (["post2"] if m["format"] == "F5" and m.get("subtype") != "tour" else [])

def format_lines(m, T, pname, tone):
    """The format part of a brief: the exact template lines this slot renders with, and the slot values to return."""
    f, sub = m["format"], m.get("subtype")
    F = G.FORMATS[f]
    shown = format_shown(m, T); req, opt = slot_names(m, T)
    p1 = (F.get("subtypes") or {}).get(sub) or F.get("post1", {})
    chars = p1.get("chars"); chars = chars.get(m["lang"]) if isinstance(chars, dict) else chars
    if f == "F1":
        opts = F.get("list_size_options") or [n - 1 for n in F.get("post2", {}).get("numbered_items", [4, 5])]; others = f"{min(opts)}-{max(opts)}"
        shape = ('{"audience": "...", "emoji": "...", "items": [{"name": "...", "does": "...", "emoji": "", "handle": ""}, ...], '
                 f'"mine": {{"name": "{pname}", "does": "..."}}}}' + f"  (items: {others} other apps the material names, in its order; handle only if the material gives it)")
    else:
        vals = {n: ("[\"...\", \"...\"]" if n == "features" else '"..."') for n in req + [o for o in opt if o != "post2"]}
        shape = "{" + ", ".join(f'"{n}": {v}' for n, v in vals.items()) + "}" + ("  (features: 2-4 short lines)" if f == "F3" else "")
        if [o for o in opt if o != "post2"]: shape += f"  (optional: {', '.join(o for o in opt if o != 'post2')})"
        if F.get("filled_slots"): shape += f"  (never empty: {', '.join(F['filled_slots'])})"
        if "post2" in opt: shape += '  (optional "post2": a second post written in full, the one free-text value; it is gated like any post)'
    return ["", f"## Format {f}{'/' + sub if sub else ''}: {F['name']}",
            "The words around your values are fixed. This slot renders with these template lines ({slot} = your value):",
            *[f"- {lab}: {t!r}" for lab, t in shown],
            "{count}, {n}, {self_marker} and {item_marker} are filled by code. Give every key; a value of \"\" drops every line it is alone on.",
            *([f"- post 1 after filling: {chars[0]}-{chars[1]} chars"] if chars else []),
            f"- slot values: {shape}"]

def compile_brief(m, cfg, history):
    """Byte-identical for the same manifest, material, tone, project and history before this week."""
    tone = G.resolve_tone(m.get("voice"), cfg.get("tones"))
    if not tone: return None, f"unknown voice {m.get('voice')!r}"
    weak = G.source_weak(m.get("source"))
    if weak: return None, f"PC-SOURCE: {weak}. Ask the owner; the slot says what to collect: {m.get('plan', {}).get('collect', '')}"
    ground, why = G.read_material(m.get("source_file"))
    if why: return None, f"PC-SOURCE-FILE: {why}"
    img, numground = [], ground or ""
    if (m.get("media") or {}).get("asset"):
        shows, why = G.asset_shows(m["media"]["asset"])
        if why: return None, f"MEDIA-ASSET: {why}. Rerun writer.py media"
        img = ["", f"## Image shown with the post ({m['media']['file']})", f"- it shows: {shows}",
               "- the post may point at it; use a number only if it is stated here or in the material"]
        numground = f"{numground}\n{shows}"
    if G.FC.is_ask(m.get("source")):
        img += ["", "## Ask post", "- the owner's question is the whole post: ask exactly that one question, in your words",
                "- tell no event, quote nobody, and add no number or claim the question doesn't have"]
    T = G.TYPES["types"][m["type"]]
    nums = sorted({raw for raw, v in G.post_numbers([G.FC.SOURCE_DATE.sub(" ", numground)], None) if v}, key=lambda x: (len(x), x))
    week0 = (m.get("plan") or {}).get("week_of") or m["date"]
    d0 = dt.date.fromisoformat(week0)
    openers = sorted({h["opener"] for h in history if h.get("opener") and not h.get("reply") and h["id"] != m["id"]
                      and h["date"] < d0 and (d0 - h["date"]).days <= PC.WINDOW_DAYS})
    prod = (cfg.get("products") or {}).get(m.get("product") or "") or {}
    pname = prod.get("name") or m.get("product") or "the product"
    rules = {"forbidden": f"never name {pname}", "allowed": f"may name {pname} if it belongs", "required": f"name {pname}"}[T["product_mention"]]
    link = {"forbidden": "no links", "post2_only": "a link only in a second post"}[T["link"]]
    trig = G.TYPES["triggers"].get(m.get("trigger") or "", {})
    card, _ = G.load_card(m["persona"]) if m.get("persona") not in (None, "", "generic") else (None, None)
    typical = card["per_post"]["chars"]["p50"] if card and card.get("per_post") else tone.get("typical_chars")
    fl = []
    if m.get("format"):
        tt = ((templates().get(m["format"]) or {}).get(m["voice"]) or {}).get(m["lang"])
        if not tt: return None, f"templates.json has no {m['format']} for {m['voice']}/{m['lang']}"
        fl = format_lines(m, tt, pname, tone)
    first = (f"Write {N_CANDIDATES} different sets of slot values for one Threads {m['format']} slot. Code renders each set through the project's template."
             if fl else f"Write {N_CANDIDATES} different candidate posts for one Threads slot. Each candidate is a list of 1 or 2 strings (post 1, optional post 2).")
    out_shape = ('{"brief_sha": "<the sha at the top of this brief>", "model": "<your model id>", "candidates": [{<slot values>}, {<slot values>}]}' if fl else
                 '{"brief_sha": "<the sha at the top of this brief>", "model": "<your model id>", "candidates": [["post 1"], ["post 1", "post 2"]]}')
    body = "\n".join([
        first,
        "Write only from the material below. Use no fact, number, name or event that is not in it. Do not copy anyone's phrasing.",
        "", "## Slot",
        f"- type: {m['type']} ({rules}; {link}; {'no call to action' if T['cta'] == 'forbidden' else 'a call to action is allowed'}; post 1 under {min(T['chars_max'], tone['limits']['chars'])} chars"
        + ("; show a real number" if T.get("digit_required") else "") + ")",
        f"- language: {m['lang']}", f"- day: {m['date']}",
        f"- first line: {trig.get('name', 'line 1 works alone')}" + (f" ({m['trigger']})" if m.get("trigger") else ""),
        "", f"## Tone: {m['voice']}", f"- who is speaking: {tone['stance']}",
        *[f"- move: {x}" for x in tone.get("moves", [])],
        f"- rules: {tone_line(tone, m['lang'], tone['limits'].get('emoji_min', 0) if m.get('format') else 0)}", f"- typical length: about {typical} chars" if typical else "- typical length: short",
        *fl,
        "", f"## Material ({m['source_file']}, verbatim)", (ground or f"(an image with no owner note: use no numbers) {m['source']}").strip(),
        *img,
        "", f"## Numbers you may use: {', '.join(nums) if nums else 'none (write no numbers)'}",
        f"## Openers already used (do not start with these): {'; '.join(openers) if openers else 'none'}",
        "", "## House rules", "- no hashtags, no em or en dashes, no ' - ' separators, no hype emoji, no 'excited to share' phrasing",
        "- no typos on purpose; no invented moments; never change a number",
        "", "## Output",
        f"Write JSON to drafts/{m['id']}.candidates.json:",
        out_shape,
        f"Then run: python3 <skill>/scripts/writer.py pick drafts/{m['id']}.json",
        "Never run 'writer.py material', 'writer.py approve', or edit material/, threads.json or the gates."])
    s = sha(body)
    return f"# Brief {m['id']}\nbrief_sha: {s}\n\n{body}\n", s

def cmd_brief(path, cfg, history, model, fresh):
    m = load_json(path)
    text, s = compile_brief(m, cfg, history)
    if text is None: return blocked(s)
    out = G.PROJECT / "briefs" / f"{m['id']}.md"; out.parent.mkdir(exist_ok=True); out.write_text(text, encoding="utf-8")
    m["brief_sha"] = s
    hit = G.PROJECT / "approved" / f"{s}-{slug(model)}.json"
    if hit.exists() and not fresh:
        a = load_json(hit); m["posts"] = a["posts"]; m.update({k: a[k] for k in ("slots", "template") if k in a}); m["pick"] = {"cached": hit.name, "brief_sha": s, "model": a["model"]}
        save_json(path, m); print(f"CACHED   {m['id']}: approved text for this brief and model ({hit.name}); no writing needed"); return 0
    save_json(path, m); print(f"brief    {out.relative_to(G.PROJECT)}  sha {s[:12]}"); return 0

# ---------------------------------------------------------------- 4. pick (heuristic score, fixed weights)
SCORE_W = {"overlap": 0.35, "specific": 0.25, "length": 0.25, "fresh": 0.15}
OVERLAP_BAND = (0.3, 0.8)    # share of the post's content words that come from the material
COPY_JACCARD = 0.8           # char-trigram similarity to the material above this = parroting

def score(posts, ground, typical, openers, warnings):
    """Heuristic, documented, fixed. Higher is better. Returns (score, parts)."""
    text = "\n".join(posts); pt, gt = G.content_tokens(text), G.content_tokens(ground)
    share = len(pt & gt) / len(pt) if pt else 0.0
    lo, hi = OVERLAP_BAND
    # under the band: drifting from the material, down to 0. Over it: all material words and none of the writer's, down to 0.5
    # (a near-copy of the material is the trigram check below, not this)
    overlap = 1.0 if lo <= share <= hi else max(0.0, 1 - (lo - share) / lo) if share < lo else 1 - 0.5 * (share - hi) / (1 - hi)
    if PC.jaccard(PC.grams(text), PC.grams(ground)) > COPY_JACCARD: overlap -= 1.0
    used_nums = sum(1 for _, v in G.post_numbers(posts, None) if v & G.num_values(ground))
    specific = min(1.0, (used_nums + len({w for w in pt & gt if len(w) >= 5})) / 3)
    length = max(0.0, 1 - abs(len(posts[0]) - typical) / typical) if typical else 0.5
    fresh = 0.0 if G.opener(posts[0]) in openers else 1.0
    penalty = 0.1 * sum(1 for w in warnings if w.startswith("AI-TONE"))
    parts = {"overlap": round(overlap, 3), "specific": round(specific, 3), "length": round(length, 3), "fresh": fresh, "penalty": round(penalty, 3)}
    return round(sum(SCORE_W[k] * parts[k] for k in SCORE_W) - penalty, 4), parts

def week_history(m, drafts_dir, history):
    """History plus this week's other drafts that have text, so pick sees openers and duplicates across the week."""
    extra = []
    for f in sorted(Path(drafts_dir).glob("*.json")):
        if f.name.endswith(".candidates.json"): continue
        try: d = load_json(f)
        except json.JSONDecodeError: continue
        if isinstance(d, dict) and d.get("id") != m["id"] and d.get("posts") and d.get("date"):
            t = PC.nfc(d["posts"][0])
            extra.append({"id": d["id"], "date": dt.date.fromisoformat(d["date"]), "g": PC.grams(t), "opener": G.opener(t), "reply": False, "text": t})
    return history + extra

def cmd_pick(path, cfg, history):
    path = Path(path); m = load_json(path)
    cf = path.with_name(path.stem + ".candidates.json")
    if not m.get("brief_sha"): return blocked(f"{m['id']}: no brief yet (writer.py brief {path})")
    if not cf.exists(): return blocked(f"no {cf}: the writer saves candidates there")
    c = load_json(cf)
    if c.get("brief_sha") != m["brief_sha"]: return blocked(f"{cf.name} was written for brief {str(c.get('brief_sha'))[:12]}, the slot's brief is {m['brief_sha'][:12]}: re-brief and rewrite")
    raw = c.get("candidates", [])
    if not raw: return blocked(f"{cf.name} has no candidates")
    rendered = {}  # i -> (slots, template) for a format slot
    if m.get("format"):
        tpl, cands = templates(), []
        tt = ((tpl.get(m["format"]) or {}).get(m["voice"]) or {}).get(m["lang"])
        if not tt: return blocked(f"templates.json has no {m['format']} for {m['voice']}/{m['lang']}")
        need = slot_names(m, tt)[0]
        for i, x in enumerate(raw):
            if not isinstance(x, dict): cands.append("SLOTS: a format slot takes slot values (an object), not post text"); continue
            gone = [k for k in need if k not in x]
            if gone: cands.append(f"SLOTS: missing {gone} (give \"\" to drop a line on purpose)"); continue
            hollow = [k for k in G.FORMATS[m["format"]].get("filled_slots", []) if not str(x.get(k, "")).strip()]
            if hollow: cands.append(f"SLOTS: {m['format']} needs {hollow} filled, not empty"); continue
            b = {k: m.get(k) for k in ("id", "format", "subtype", "voice", "lang", "product")}
            try: r = RC.render(dict(b, slots=x), tpl, cfg)
            except (RC.Blocked, TypeError, AttributeError, KeyError) as e: cands.append(f"SLOTS: {e}"); continue
            cands.append(r["posts"]); rendered[i] = (x, r["template"])
    else: cands = [[x] if isinstance(x, str) else x for x in raw]
    ground, why = G.read_material(m.get("source_file"))
    if why: return blocked(f"PC-SOURCE-FILE: {why}")
    ground = ground or m.get("source", "")
    tone = G.resolve_tone(m["voice"], cfg.get("tones")) or {}
    card, _ = G.load_card(m["persona"]) if m.get("persona") not in (None, "", "generic") else (None, None)
    typical = card["per_post"]["chars"]["p50"] if card and card.get("per_post") else tone.get("typical_chars")
    hist = week_history(m, path.parent, history)
    d0 = dt.date.fromisoformat(m["date"])
    openers = {h["opener"] for h in hist if h.get("opener") and not h.get("reply") and h["id"] != m["id"] and abs((d0 - h["date"]).days) <= PC.WINDOW_DAYS}
    rows = []
    for i, posts in enumerate(cands):
        if isinstance(posts, str):  # slot values that did not render
            rows.append({"i": i, "verdict": "FAIL", "score": None, "parts": None, "errors": [posts], "sha": sha(json.dumps(raw[i], ensure_ascii=False))}); continue
        res, code = PC.run([dict(m, posts=posts)], cfg, hist)
        r = res[0]
        sc, parts = score([PC.nfc(p) for p in posts], ground, typical, openers, r["warnings"]) if code == 0 else (None, None)
        rows.append({"i": i, "verdict": r["verdict"], "score": sc, "parts": parts, "errors": r["errors"], "sha": sha(json.dumps(posts, ensure_ascii=False))})
    ok = [r for r in rows if r["verdict"] == "PASS"]
    for r in rows: print(f"{r['verdict']:8} candidate {r['i']}  " + (f"score {r['score']:.4f} {r['parts']}" if r["score"] is not None else "; ".join(r["errors"][:2])))
    m["pick_rounds"] = m.get("pick_rounds", 0) + (0 if ok else 1)
    if not ok:
        save_json(path, m)
        if m["pick_rounds"] >= MAX_ROUNDS: return blocked(f"{m['id']}: {MAX_ROUNDS} rounds with no PASS. Stop and ask the owner: the material may be too thin for a {m['type']} post")
        print(f"FAIL     {m['id']}: no candidate passed (round {m['pick_rounds']}/{MAX_ROUNDS}); rewrite against the errors above"); return 1
    best = sorted(ok, key=lambda r: (-r["score"], r["sha"]))[0]   # ties: lowest text sha, so the pick never depends on order
    m["posts"] = cands[best["i"]]
    if best["i"] in rendered: m["slots"], m["template"] = rendered[best["i"]]
    m["pick"] = {"brief_sha": m["brief_sha"], "model": c.get("model", "unknown"), "chosen": best["i"], "score": best["score"],
                 "candidates": [{k: r[k] for k in ("i", "verdict", "score", "errors")} for r in rows]}
    save_json(path, m); print(f"PICKED   {m['id']}: candidate {best['i']} (score {best['score']:.4f}); the owner reviews it, then approves")
    if (m.get("media") or {}).get("render"): print(f"image    python3 <skill>/scripts/render_image.py --from-copy {path.parent.name}/{path.name}  (then look at the PNG)")
    return 0

# ---------------------------------------------------------------- 5. check: the right files, with history
def week_files(drafts_dir, week_of):
    """Post manifests dated in the 7 days from week_of (planned or single), and that week's replies file."""
    d0 = dt.date.fromisoformat(week_of); ms = []
    for f in sorted(Path(drafts_dir).glob("*.json")) if Path(drafts_dir).exists() else []:
        if f.name.endswith(".candidates.json") or f.name.endswith("-replies.json"): continue
        try: d = load_json(f)
        except json.JSONDecodeError: continue
        if isinstance(d, dict) and d.get("type") and d.get("date") and 0 <= (dt.date.fromisoformat(d["date"]) - d0).days < 7: ms.append(d)
    rf = Path(drafts_dir) / f"{week_of}-replies.json"
    return ms, (load_json(rf) if rf.exists() else [])

def cmd_check(cfg, history, drafts_dir, draft=None, week_of=None):
    if draft:
        d = load_json(draft)
        res, code = (PC.run_replies(d, cfg, history) if isinstance(d, list) else PC.run([d], cfg, history))
        PC.print_results(res); return code
    ms, reps = week_files(drafts_dir, week_of)
    if not ms: return blocked(f"no post manifests dated {week_of} to +6 days in {drafts_dir}: run 'writer.py plan' first")
    return PC.cmd_week(ms, cfg, history, reps)

# ---------------------------------------------------------------- 5b. media: an image for every post, or what to capture
def fmt_kinds(m):
    """The format's own media kinds ([] = the format carries no media), or None for a plain post."""
    if not m.get("format"): return None
    F = G.FORMATS[m["format"]]
    return F["subtypes"][m["subtype"]].get("media", []) if m.get("subtype") else (F.get("media") or {}).get("kinds", [])

def material_kind(sf):
    """The asset kind of a logged image or video: from the owner's ledger kind, else the file type."""
    p = Path(sf); e, _ = G.ledger_entry(G.BASE_DIR / p) if sf else (None, None)
    k = (e or {}).get("kind")
    if p.suffix.lower() in {".mp4", ".mov"} or k in ("video", "recording"): return "video"
    return "photo" if k == "photo" else "screenshot"

def media_one(path, cfg, drafts_dir, history_path, caption=None):
    path = Path(path); m = load_json(path)
    if isinstance(m, list) or "target" in m: return blocked(f"{path.name} holds replies; images go on posts")
    S = cfg.get("media") or {}
    med = m.get("media") or {}
    if caption is not None:
        if med.get("recipe") != "screenshot-plate": return blocked(f"{m['id']}: --caption is for a screenshot-plate image; this post has none")
        trial = dict(m, media=dict(med, caption=caption))
        E = PC.caption_errors(trial, cfg)
        if E:
            for x in E: print(f"FAIL     {x}")
            print(f"FAIL     {m['id']}: caption not saved; rewrite it"); return 1
        save_json(path, trial)
        print(f"caption  saved on {m['id']}")
        print(f"render   python3 <skill>/scripts/render_image.py --from-copy {path.parent.name}/{path.name}  (then open the PNG and look at it)"); return 0
    if m.get("posts"):
        if m.get("media_step"): print(f"media    already ran on {m['id']} ({m['media_step'].get('result')}); nothing to do"); return 0
        return blocked(f"{m['id']}: already picked. The image goes into the brief, so the media step runs before brief")
    if G.source_weak(m.get("source")):
        print(f"image    none yet: {m['id']} has no material (collect it first: {(m.get('plan') or {}).get('collect', 'a moment from the owner')})"); return 2
    fk = fmt_kinds(m); ask = G.FC.is_ask(m.get("source"))
    pol = G.TYPES["media_policy"].get(m["type"], {})
    def done(result, line, code=0, **kw):
        m["media_step"] = dict(result=result, **kw)
        if m.pop("brief_sha", None): line += "\n         the brief changed: rerun writer.py brief"
        save_json(path, m); print(line); return code
    if med.get("render"):
        return done("rendered", f"image    rendered after the pick: render_image.py --from-copy {path.parent.name}/{path.name} (then open the PNG)")
    if str(med.get("file", "")).startswith("material/"):
        return done("material", f"image    {med['file']}  (the owner's own material; open it before handing over)")
    sf, skipped = m.get("source_file") or "", []
    if Path(sf).suffix.lower() in IMAGE_EXT:
        k = material_kind(sf)
        if k in MD.kinds_for(m["type"], fk):
            mk = next((x for x in fk if k in MD.FORMAT_KIND.get(x, {x})), k) if fk else k
            m["media"] = dict(med, kind=mk, file=sf)
            return done("material", f"image    {sf}  (the owner's own material; open it before handing over)")
        skipped.append(("material", f"the material is a {k}; a {m['type']} post takes {'/'.join(sorted(MD.kinds_for(m['type'], fk)))}"))
    rows, why = MD.load(G.PROJECT)
    if rows is None: return blocked(why)
    ground = (G.read_material(sf)[0] or "") if sf else ""
    recent = MD.recent_assets(drafts_dir, history_path, m["date"], S.get("reuse_days", MD.REUSE_DAYS), m["id"])
    mm = dict(m, _fmt_kinds=fk, _ask=ask)
    row, sk = MD.choose(rows, mm, ground, G.PROJECT, cfg, recent)
    skipped += sk
    if row:
        mk = next((x for x in fk if row["kind"] in MD.FORMAT_KIND.get(x, {x})), row["kind"]) if fk else row["kind"]
        new = {"kind": mk, "file": row["path"], "asset": row["id"]}
        if row["kind"] == "screenshot" and not m.get("format") and S.get("screenshot_recipe") == "screenshot-plate": new["recipe"] = "screenshot-plate"
        m["media"] = new
        line = (f"image    {row['path']}  (asset {row['id']}: shows \"{row['shows']}\")\n"
                f"look     open {row['path']} and check it shows that. If it doesn't, stop: the owner fixes the row in assets.json")
        if new.get("recipe"):
            line += (f"\ncaption  after the pick: writer.py media {path.parent.name}/{path.name} --caption \"<{PC.CAPTION_MAX} chars or fewer, "
                     f"in {m['lang']}, from the material>\", then render_image.py --from-copy")
        return done("asset", line)
    if not rows: skipped.append(("assets.json", "none in this project"))
    if pol.get("default") != "wanted" or ask or fk == []:
        why = "an ask post" if ask else ("this format carries no media" if fk == [] else f"optional for {m['type']} posts")
        return done("none", f"image    none ({why}); no asset fits" + "".join(f"\n         skipped {i}: {w}" for i, w in skipped))
    cl = MD.capture_list(mm, fk, skipped)
    return done("capture", "capture  " + "\n         ".join(cl), 2, checklist=cl)

def cmd_media(cfg, drafts_dir, history_path, draft=None, week_of=None, caption=None):
    if draft: return media_one(draft, cfg, drafts_dir, history_path, caption)
    if caption is not None: return blocked("--caption goes with one draft file")
    files = [f for f in sorted(Path(drafts_dir).glob("*.json")) if not f.name.endswith((".candidates.json", "-replies.json"))
             and (load_json(f).get("date") or "") and 0 <= (dt.date.fromisoformat(load_json(f)["date"]) - dt.date.fromisoformat(week_of)).days < 7]
    if not files: return blocked(f"no post manifests dated {week_of} to +6 days in {drafts_dir}: run 'writer.py plan' first")
    worst = 0
    for f in files:
        print(f"== {f.name}"); code = media_one(f, cfg, drafts_dir, history_path); worst = max(worst, code)
    return worst

# ---------------------------------------------------------------- 5c. setup: what a project still needs (read-only)
def cmd_setup(cfg, product=None):
    P = G.PROJECT; starter = (HERE.parent / "examples" / "starter-vi").as_posix()
    if not (P / "threads.json").exists():
        print("setup    no threads.json here, so this is not a writer project")
        print("formats: NOT_RUN (no writer project)")
        print("media: NOT_RUN (no writer project)")
        print("TODO     the owner sets the project up (references/media.md, 'Set up a new project'):")
        for i, x in enumerate([f"copy {starter}/threads.example.json to threads.json and fill in products, tones and bans",
                               f"copy {starter}/templates.example.json to templates.json if the product lists formats",
                               "save kit/<product>/icon-1024.png if the product lists F1",
                               f"write assets.json (shape: {starter}/assets.example.json; or media.py convert from an existing manifest)",
                               "log this week's material: writer.py material add <file> --kind note --date YYYY-MM-DD"], 1): print(f"  {i}. {x}")
        print("SETUP: NOT_READY"); return 2
    prods = [k for k, v in (cfg.get("products") or {}).items() if isinstance(v, dict)]
    product = product or (prods[0] if len(prods) == 1 else None)
    if not product: return blocked(f"threads.json lists {prods or 'no products'}: pass --product")
    prod, why = product_or_block(cfg, product)
    if why: print(f"TODO     {why}"); print("SETUP: NOT_READY"); return 2
    todo = []
    print(f"ok       product {product} ({prod['lang']}), tones {', '.join(prod.get('voices') or [prod.get('default_voice') or '?'])}")
    tex = [t for t in G.TYPES["groups"]["texture"] if t in prod["_voice"]]
    if not tex: todo.append(no_type_why(prod, product, "texture posts"))
    listed = prod.get("formats") or []
    if not listed: print("formats: NOT_RUN (the product lists no formats; every post is a plain post)")
    else:
        tpl, miss = templates(), []
        if not tpl: miss.append("templates.json is missing")
        for x in listed:
            f, _, sub = x.partition("/")
            if f not in G.FORMATS: miss.append(f"{x}: unknown format"); continue
            vs = [v for v in dict.fromkeys(list(prod.get("voices") or []) + [prod.get("default_voice")]) if v in G.FORMATS[f]["voices"]]
            if not vs: miss.append(f"{x}: no tone of {product} is specified for {f} ({G.FORMATS[f]['voices']})"); continue
            T = [((tpl.get(f) or {}).get(v) or {}).get(prod["lang"]) for v in vs]
            if tpl and not any(t and (not sub or sub in t) for t in T): miss.append(f"{x}: templates.json has no {x} for {'/'.join(vs)} in {prod['lang']}")
            if G.FORMATS[f].get("topic") == "required" and not prod.get("topics"): miss.append(f"{x}: needs products.{product}.topics")
            if f == "F1" and not (P / "kit" / product / "icon-1024.png").exists(): miss.append(f"F1: save kit/{product}/icon-1024.png (the product's own icon)")
        print(f"formats: {'READY ' + ', '.join(listed) if not miss else 'BLOCKED'}")
        for x in miss: print(f"TODO     {x}")
        todo += miss
    rows, why = MD.load(P)
    if rows is None: todo.append(why); print(f"media: BLOCKED ({why})")
    elif not rows: todo.append("assets.json"); print("media: NOT_RUN (no assets.json: every post needs its own image as material, or a capture)")
    else:
        use = [r for r in rows if not MD.row_problems(r, P)]
        unk = [r.get("id") for r in rows if any(r.get(k) == MD.UNKNOWN for k in MD.FIELDS)]
        other = [r.get("id") for r in rows if MD.row_problems(r, P) and r.get("id") not in unk]
        kinds = ", ".join(f"{sum(r['kind'] == k for r in use)} {k}" for k in sorted({r["kind"] for r in use}))
        print(f"media: {'READY' if use else 'BLOCKED'} ({len(use)} usable{': ' + kinds if kinds else ''})")
        if unk: print(f"note     UNKNOWN fields, skipped until the owner fills them: {', '.join(map(str, unk))}")
        if other: print(f"note     never usable or broken (media.py verify says why): {', '.join(map(str, other))}")
        if not use: todo.append("no usable asset row")
    lr = G.ledger_read()[0] if (G.MATERIAL / G.LEDGER_NAME).exists() else []
    if lr is None: todo.append("the material ledger is broken (writer.py material verify)"); print("TODO     material ledger broken")
    elif not lr: todo.append("material"); print("TODO     no material logged yet: the owner runs writer.py material add ...")
    else: print(f"ok       material: {len([e for e in lr if not e.get('sidecar_of')])} file(s) logged")
    print(f"SETUP: {'READY' if not todo else f'NOT_READY ({len(todo)} to do)'}")
    return 0 if not todo else 2

# ---------------------------------------------------------------- 6. approve (owner only) + cache
def approve_replies(path, rows, cfg, history, history_path):
    drafted = [r for r in rows if str(r.get("text", "")).strip()]
    if not drafted: return blocked(f"{path.name} has no reply text yet")
    res, code = PC.run_replies(drafted, cfg, history)
    if code != 0: PC.print_results(res); print(f"FAIL     {path.name}: every drafted reply must PASS before the file is approved"); return code
    seen = {json.loads(l)["id"] for l in Path(history_path).read_text(encoding="utf-8").splitlines() if l.strip()} if Path(history_path).exists() else set()
    with Path(history_path).open("a", encoding="utf-8") as fh:
        for r in drafted:
            if r["id"] not in seen:
                fh.write(json.dumps({"id": r["id"], "date": r["date"], "kind": "reply", "target": r["target"], "parent": r.get("parent", ""),
                                     "text": r["text"], "status": "approved"}, ensure_ascii=False) + "\n")
    skipped = len(rows) - len(drafted)
    print(f"APPROVED {len(drafted)} replies in {path.name}{f' ({skipped} empty slots skipped)' if skipped else ''}; posting is still a separate, explicit step")
    return 0

def cmd_approve(path, cfg, history, history_path):
    path = Path(path); m = load_json(path)
    if isinstance(m, list): return approve_replies(path, m, cfg, history, history_path)
    reply = "target" in m
    if reply: res, code = PC.run_replies([m], cfg, history)
    else:
        if not (m.get("posts") and m.get("brief_sha")): return blocked(f"{m['id']}: nothing picked yet")
        res, code = PC.run([m], cfg, history)
    if code != 0: PC.print_results(res); print(f"FAIL     {m['id']}: only a PASS is approved"); return code
    if not reply:
        model = (m.get("pick") or {}).get("model", "unknown")
        save_json(G.PROJECT / "approved" / f"{m['brief_sha']}-{slug(model)}.json",
                  {"id": m["id"], "brief_sha": m["brief_sha"], "model": model, "posts": m["posts"], "approved": dt.date.today().isoformat(),
                   **{k: m[k] for k in ("slots", "template") if k in m}})
    seen = {json.loads(l)["id"] for l in Path(history_path).read_text(encoding="utf-8").splitlines() if l.strip()} if Path(history_path).exists() else set()
    if m["id"] not in seen:
        rec = ({"id": m["id"], "date": m["date"], "kind": "reply", "text": m["text"], "target": m["target"]} if reply else
               {"id": m["id"], "date": m["date"], "kind": "post", "type": m["type"], "voice": m["voice"], "product": m.get("product"),
                "asset": (m.get("media") or {}).get("asset"),
                "source_file": m.get("source_file"), "posts": m["posts"], "brief_sha": m["brief_sha"]})
        with Path(history_path).open("a", encoding="utf-8") as fh: fh.write(json.dumps(dict(rec, status="approved"), ensure_ascii=False) + "\n")
    print(f"APPROVED {m['id']}  (recorded in {Path(history_path).name}; posting is still a separate, explicit step)"); return 0

# ---------------------------------------------------------------- 7. weights from outcomes
def weights_from(records):
    import threads_learning as TL
    ev = {}
    for r in records:
        if r.get("record_type", "action") != "action" or r.get("post_type") not in G.TYPES["types"]: continue
        a = (r.get("outcome") or {}).get("assessment")
        if a not in TL.VALID_ASSESSMENTS or a == "unknown": continue
        e = ev.setdefault(r["post_type"], {"observed": 0, "positive": 0, "negative": 0})
        e["observed"] += 1; e["positive"] += a == "positive"; e["negative"] += a == "negative"
    W = {}
    for t, e in sorted(ev.items()):
        # the ledger's maturity rule, applied to each direction: N outcomes, M of them positive (or negative)
        up, down = TL.pattern_status(e["observed"], e["positive"]), TL.pattern_status(e["observed"], e["negative"])
        step = lambda st: {"candidate": 0.5, "repeated": 0.25}.get(st, 0.0)
        if e["positive"] / e["observed"] >= 0.6: e["direction"], e["status"], w = "up", up, 1 + step(up)
        elif e["negative"] / e["observed"] >= 0.6: e["direction"], e["status"], w = "down", down, 1 - step(down)
        else: e["direction"], e["status"], w = "none", "anecdote", 1.0   # outcomes disagree: no direction to promote
        W[t] = min(WEIGHT_BOUNDS[1], max(WEIGHT_BOUNDS[0], w))
    return {"_doc": f"Type weights for writer.py plan, bounded {WEIGHT_BOUNDS}. A type moves only when 60%+ of its outcomes point one way and that "
                    "direction is repeated (3+ outcomes, 2+ that way: x1.25/0.75) or candidate (8+, 5+: x1.5/0.5); anecdotes and mixed stay 1.0. "
                    "The mix gates (texture share, pitch cap) still hold. Descriptive, not causal.",
            "type": W, "evidence": ev}

def cmd_weights(ledger):
    import threads_learning as TL
    recs, errs = TL.read_records(ledger)
    if errs: return blocked("; ".join(errs[:3]))
    w = weights_from(recs); w["ledger_sha"] = G.file_sha(ledger)
    save_json(G.PROJECT / "plan_weights.json", w)
    for t, e in w["evidence"].items(): print(f"{t:10} {e['status']:9} {e['direction']:4} {e['positive']}+/{e['negative']}- of {e['observed']} -> weight {w['type'][t]}")
    if not w["evidence"]: print("no action records with post_type and an outcome yet: every weight stays 1.0")
    return 0

# ---------------------------------------------------------------- self-test: the whole pipeline in a temp project
def quiet(fn, *a, **k):
    buf = io.StringIO()
    with redirect_stdout(buf): code = fn(*a, **k)
    return code, buf.getvalue()

FIX_CFG = {"products": {"exampleapp": {"name": "Exampleapp", "lang": "en", "voices": ["quiet-builder", "cozy-maker"], "by_type": {"life": "cozy-maker"}}},
           "plan": {"posts_per_week": 4}}
FIX_MAT = [("note", "2026-11-26", "life", None, "I spilled coffee on the keyboard during my standup call"),
           ("email", "2026-11-24", None, None, "App Review rejected build 1.3 over the login screen"),
           ("dm", "2026-11-22", None, None, "a user said the streak got them back to running"),
           ("screenshot", "2026-11-25", "proof", "12 people finished the 7-day streak", None)]
# sha256 of the life-slot brief for the fixture. It changes when the brief template, tones.json or post_types.json change:
# that is the point. Read the new brief (writer.py regress --show), then update this line in the same change.
BRIEF_SNAPSHOT = "a30d873c2464f93ab89907acb9415d56815c6df70c71eedb2d4b8125b48cfeb5"

def fixture_project(cfg=FIX_CFG):
    """A temp project with the four fixture files logged. The caller removes it."""
    tmp = Path(tempfile.mkdtemp(prefix="writer-"))
    (tmp / "threads.json").write_text(json.dumps(cfg), encoding="utf-8")
    G.configure(tmp, tmp / "material")
    img = tmp / "dash.png"; img.write_bytes(b"\x89PNG fixture")
    for kind, date, typ, side, text in FIX_MAT:
        if side: quiet(material_add, src=str(img), kind=kind, date=date, type_hint=typ, about="streak dashboard", sidecar=side)
        else: quiet(material_add, text=text, kind=kind, date=date, type_hint=typ)
    img.unlink()
    return tmp

def cli(project, *args, cwd=None):
    """Run this script as a user would (the self-test checks the documented commands, not only the functions)."""
    import subprocess
    r = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), *map(str, args), "--project", str(project)],
                       capture_output=True, text=True, cwd=cwd or project)
    return r.returncode, r.stdout + r.stderr

def self_test():
    bad = 0
    def ok(cond, name, extra=""):
        nonlocal bad; print(f"{'ok ' if cond else 'BAD'} {name}" + ("" if cond else f"  {extra}")); bad += not cond
    CFG, project = FIX_CFG, fixture_project
    tmps = []
    try:
        tmp = project(); tmps.append(tmp)
        code, _ = quiet(material_add, text="the streak doubled", kind="note", date="2026-11-27", about="streak went from 3 to 300")
        ok(code == 2, "intake refuses an --about with a number the material doesn't have")
        code, out = quiet(material_verify); ok(code == 0 and "4 entries" not in out and "5 entries" in out, "ledger: 4 files + 1 sidecar, chain intact", out)
        # 2. plan: deterministic, and the shape pass is clean
        D = tmp / "drafts"
        (code, _), _ = quiet(lambda: plan_week(CFG, "2026-12-01", "exampleapp", drafts_dir=D, history_path=tmp / "history.jsonl"))
        ms = [load_json(f) for f in sorted(D.glob("2026-12-0*.json")) if "replies" not in f.name]
        ok(code == 0 and len(ms) == 4, "plan: 4 slots from 4 logged files", code)
        tmp2 = project(); tmps.append(tmp2)
        quiet(lambda: plan_week(CFG, "2026-12-01", "exampleapp", drafts_dir=tmp2 / "drafts"))
        same = [f.read_text() for f in sorted((tmp2 / "drafts").glob("*.json"))] == [f.read_text() for f in sorted(D.glob("*.json"))]
        ok(same, "plan: a second project with the same material plans byte-identical drafts")
        G.configure(tmp, tmp / "material")
        ok({m["type"] for m in ms} == {"life", "struggle", "community", "proof"} and all(m["voice"] == ("cozy-maker" if m["type"] == "life" else "quiet-builder") for m in ms),
           "plan: types from the owner's hints and the kind table; tones from the product map", [(m["type"], m["voice"]) for m in ms])
        reps = load_json(D / "2026-12-01-replies.json")
        code, out = cli(tmp, "check", "--week-of", "2026-12-01")
        ok(" FAIL " not in out and "BLOCKED" not in out and "WEEK: NOT_RUN" in out, "week shape pass (writer.py check --week-of): no gate red, text gates NOT_RUN", out[-400:])
        for weeks, seeds in (("2026-12-08", 0), ("2026-12-15", 1)):  # property: other weeks also plan clean
            t3 = project(); tmps.append(t3)
            for extra in range(4): quiet(material_add, text=f"note number {extra} about the {['desk', 'commute', 'gym', 'garden'][extra]}", kind="note", date="2026-11-2" + str(extra))
            quiet(lambda: plan_week(dict(CFG, plan={"posts_per_week": 5}), weeks, "exampleapp", drafts_dir=t3 / "drafts"))
            ms3 = [load_json(f) for f in sorted((t3 / "drafts").glob("*.json")) if "replies" not in f.name]
            c3, o3 = quiet(PC.cmd_week, ms3, CFG, [], load_json(next((t3 / "drafts").glob("*replies.json"))))
            ok(" FAIL " not in o3 and "BLOCKED" not in o3, f"week {weeks}: 5 slots plan with no shape gate red", o3[-300:])
        G.configure(tmp, tmp / "material")
        t4 = project(); tmps.append(t4)
        code, out = quiet(lambda: plan_week(dict(CFG, plan={"posts_per_week": 5}), "2026-12-01", "exampleapp", drafts_dir=t4 / "drafts")[0])
        ok(code == 2 and "collect" in out, "plan: 5 slots from 4 files -> 1 slot to collect, never padded", out[-200:])
        G.configure(tmp, tmp / "material")
        # 3. brief: byte-identical, BLOCKED without material
        f0 = sorted(D.glob("2026-12-0*-life.json"))[0]
        b1, s1 = compile_brief(load_json(f0), CFG, []); b2, s2 = compile_brief(load_json(f0), CFG, [])
        ok(b1 == b2 and s1 == s2 and str(tmp) not in b1 and "12" not in b1.split("## Numbers")[1].split("\n")[0], "brief: byte-identical, no machine paths, only the material's numbers")
        ok(s1 == BRIEF_SNAPSHOT, "brief snapshot: the fixture brief is unchanged", f"now {s1}; read it (regress --show) and update BRIEF_SNAPSHOT")
        bad_m = dict(load_json(f0), source="", source_file="")
        ok(compile_brief(bad_m, CFG, [])[0] is None, "brief: a slot with no material is BLOCKED")
        # 4. pick: canned candidates per slot
        CANDS = {"life": [["spilled coffee on my keyboard mid standup — classic"], ["spilled coffee on my keyboard mid standup, kept talking"],
                          ["coffee on the keyboard, standup still going"]],
                 "struggle": [["App Review rejected build 1.3 over the login screen. Again."], ["Rejected again, 3 times now"],
                              ["Build 1.3 got rejected over the login screen. Fixing the login screen tonight."]],
                 "community": [["A user said the streak got them back to running. Made my week."], ["Someone loves the app"]],
                 "proof": [["12 people finished the 7-day streak this week."], ["120 people finished the 7-day streak"]]}
        picked = {}
        for f in sorted(D.glob("2026-12-0*.json")):
            if "replies" in f.name or "candidates" in f.name: continue
            quiet(cmd_brief, f, CFG, [], "test-model", False)
            m = load_json(f)
            save_json(f.with_name(f.stem + ".candidates.json"), {"brief_sha": m["brief_sha"], "model": "test-model", "candidates": CANDS[m["type"]]})
            code, out = quiet(cmd_pick, f, CFG, [])
            picked[m["type"]] = (code, load_json(f).get("pick", {}).get("chosen"), out)
        ok(all(c == 0 for c, _, _ in picked.values()), "pick: every slot gets a PASS", {k: v[2][-200:] for k, v in picked.items() if v[0]})
        ok(picked["life"][1] in (1, 2) and picked["proof"][1] == 0 and picked["community"][1] == 0,
           "pick: em-dash and inflated-number candidates never win", {k: v[1] for k, v in picked.items()})
        again = {}
        for f in sorted(D.glob("2026-12-0*.json")):
            if "replies" in f.name or "candidates" in f.name: continue
            m = load_json(f); m.pop("pick", None); m["posts"] = []; m.pop("pick_rounds", None); save_json(f, m)
            quiet(cmd_pick, f, CFG, []); again[load_json(f)["type"]] = load_json(f)["pick"]["chosen"]
        ok(again == {k: v[1] for k, v in picked.items()}, "pick: same candidates -> same choice")
        fl = sorted(D.glob("2026-12-0*-life.json"))[0]; cfl = fl.with_name(fl.stem + ".candidates.json")
        saved = cfl.read_text()
        save_json(cfl, dict(load_json(cfl), brief_sha="0" * 64)); code, _ = quiet(cmd_pick, fl, CFG, [])
        ok(code == 2, "pick: candidates written for another brief are BLOCKED")
        save_json(cfl, dict(load_json(cfl), brief_sha=load_json(fl)["brief_sha"], candidates=[["coffee — on the keyboard"], ["#coffee spilled"]]))
        codes = [quiet(cmd_pick, fl, CFG, [])[0] for _ in range(3)]
        ok(codes == [1, 1, 2], "pick: no PASS is a rewrite (FAIL), three rounds stops and asks the owner (BLOCKED)", codes)
        cfl.write_text(saved); m = load_json(fl); m["pick_rounds"] = 0; save_json(fl, m); quiet(cmd_pick, fl, CFG, [])
        # 5. week full pass with replies
        words = ["login", "deploy", "pricing", "onboarding", "icons", "widgets", "testflight", "metadata",
                 "screenshots", "keywords", "refunds", "crashes", "dark mode", "localization", "paywall", "analytics"]
        for i, r in enumerate(reps):
            r["parent"] = f"my {words[i]} work took all weekend, anyone else?"; r["text"] = f"Same, {words[i]} ate my Sunday"
        save_json(D / "2026-12-01-replies.json", reps)
        ms = [load_json(f) for f in sorted(D.glob("2026-12-0*.json")) if "replies" not in f.name and "candidates" not in f.name]
        code, out = cli(tmp, "check", "--week-of", "2026-12-01")
        ok(code == 0 and "WEEK: PASS" in out, "week full pass (check --week-of, candidates files present): posts, 16 replies, feed PASS", out[-600:])
        # 6. approve + cache
        hp = tmp / "history.jsonl"
        for f in sorted(D.glob("2026-12-0*.json")):
            if "replies" in f.name or "candidates" in f.name: continue
            code, out = quiet(cmd_approve, f, CFG, PC.load_history(hp if hp.exists() else None), hp)
            if code: ok(False, "approve", out)
        ok(len(list((tmp / "approved").glob("*.json"))) == 4 and len(hp.read_text().splitlines()) == 4, "approve: 4 approved files, 4 history lines")
        code, out = cli(tmp, "approve", "drafts/2026-12-01-replies.json")
        ok(code == 0 and sum('"kind": "reply"' in l for l in hp.read_text().splitlines()) == 16, "approve: a replies file records 16 replies in history", out)
        again_m = dict(load_json(sorted(D.glob("2026-12-0*-life.json"))[0]), id="2026-12-10-exampleapp-life", date="2026-12-10")
        save_json(D / "later" / "again.json", again_m)
        code, out = cli(tmp, "check", "drafts/later/again.json")
        ok(code == 1 and ("PC-OPENER" in out or "THREADS-DUP" in out), "check reads history.jsonl: the same post 9 days later FAILs", out[-300:])
        shutil.rmtree(D / "later")
        hits = []
        for f in sorted(D.glob("2026-12-0*.json")):
            if "replies" in f.name or "candidates" in f.name: continue
            before = load_json(f)["posts"]; m = load_json(f); m["posts"] = []; save_json(f, m)
            code, out = quiet(cmd_brief, f, CFG, PC.load_history(hp), "test-model", False)
            hits.append("CACHED" in out and load_json(f)["posts"] == before)
        ok(all(hits), "cache: re-briefing an approved slot returns the approved text", hits)
        code, out = quiet(cmd_brief, sorted(D.glob("2026-12-0*-life.json"))[0], CFG, PC.load_history(hp), "other-model", False)
        ok("CACHED" not in out, "cache: another model id is a miss")
        # 7. weights
        rec = lambda i, a: {"id": f"o{i}", "record_type": "action", "post_type": "life", "outcome": {"assessment": a}}
        ok(weights_from([rec(1, "positive"), rec(2, "positive")])["type"] == {"life": 1.0}, "weights: 2 positive outcomes are an anecdote (1.0)")
        ok(weights_from([rec(i, "positive") for i in range(3)])["type"] == {"life": 1.25}, "weights: 3 positive -> repeated (1.25)")
        ok(weights_from([rec(i, "negative") for i in range(9)])["type"] == {"life": 0.5}, "weights: 9 negative -> candidate, floor 0.5")
        heavy = pick_types([{"kind": "note", "type": None, "file": f"n{i}"} for i in range(4)], 4, {"opinion": 1.5}, 1)
        ok(sum(t == "opinion" for _, t in heavy) >= 2 and all(t in TEXTURE for _, t in heavy), "weights: a heavier type is planned more, the texture floor holds")
        # 8. the regression harness, driven by a canned writer process (the live run swaps in a real one)
        canned = ("import sys,json,re; b=sys.stdin.read(); s=re.search(r'brief_sha: (\\w+)',b).group(1); "
                  "t=re.search(r'- type: (\\w+)',b).group(1); "
                  f"c={json.dumps({k: v[1:] if k == 'life' else v for k, v in CANDS.items()})}[t]; "
                  "print(json.dumps({'brief_sha':s,'model':'canned','candidates':c}))")
        import shlex
        code, out = quiet(regress, agent_cmd=f"{shlex.quote(sys.executable)} -c {shlex.quote(canned)}")
        ok(code == 0 and "WRITER REGRESSION: PASS" in out and "4/4" in out, "regress: a canned writer process runs the fixture week to PASS", out)
        code, out = quiet(regress, agent_cmd=f"{shlex.quote(sys.executable)} -c {shlex.quote('print(1)')}")
        ok(code == 2 and "BLOCKED" in out, "regress: a writer that returns no candidates is BLOCKED", out[-200:])
        # 9. the owner's paths, through the command line
        tR = Path(tempfile.mkdtemp(prefix="writer-")); tmps.append(tR)
        (tR / "threads.json").write_text(json.dumps(dict(CFG, plan={"posts_per_week": 3})), encoding="utf-8")
        code, out = cli(tR, "plan", "--week-of", "2026-12-01", "--product", "exampleapp")
        slots = lambda: [load_json(f) for f in sorted((tR / "drafts").glob("2026-12-0*.json")) if "replies" not in f.name]
        ok(code == 2 and "collect" in out and len(slots()) == 3 and not any(m["source_file"] for m in slots()),
           "no ledger yet: plan returns 3 empty slots and the collect list", out)
        cli(tR, "material", "add", "--text", "the coffee machine broke before standup", "--kind", "note", "--date", "2026-11-27")
        cli(tR, "material", "add", "--text", "a user sent a photo of their 30-day streak", "--kind", "message", "--date", "2026-11-28")
        code, out = cli(tR, "plan", "--week-of", "2026-12-01", "--product", "exampleapp")
        got = slots(); filled = [m for m in got if m["source_file"]]
        ok(code == 2 and len(got) == 3 and len(filled) == 2 and len({m["date"] for m in got}) == 3
           and out.count("NO MATERIAL") == 1 and all(m["source_file"] in out for m in filled),
           "re-plan: new material fills 2 empty slots on disk, 1 stays to collect, stdout matches the files", out)
        code, out = cli(tR, "material", "list")
        ok(code == 0 and out.count("used ") == 2, "material list: both new files show as used", out)
        cli(tR, "material", "add", "--text", "shipped the dark mode toggle tonight", "--kind", "note", "--date", "2026-11-28")
        code, out = cli(tR, "slot", "--date", "2026-11-29", "--product", "exampleapp")
        one = [load_json(f) for f in (tR / "drafts").glob("2026-11-29-*.json")]
        ok(code == 0 and len(one) == 1 and one[0]["date"] == "2026-11-29" and "dark-mode" in one[0]["source_file"], "slot: one post dated tomorrow from the free note", out)
        code2, _ = cli(tR, "material", "verify", cwd=tempfile.gettempdir())
        ok(code2 == 0, "--project after the subcommand works from another folder")
        mf = tR / filled[0]["source_file"]; mf.write_text(mf.read_text() + "edited\n", encoding="utf-8")
        code, out = cli(tR, "material", "verify")
        ok(code == 1 and "retire" in out and "FAIL     1 live" in out, "verify: an edited file FAILs and names the recovery", out)
        save_json(tR / "drafts" / "probe.json", dict(filled[0], posts=["coffee machine broke"]))
        code, out = cli(tR, "check", "drafts/probe.json")
        ok(code == 2 and "changed after" in out, "check: a draft on an edited file is BLOCKED", out[-200:])
        code, out = cli(tR, "material", "retire", mf.name, "--reason", "edited after logging")
        code2, out2 = cli(tR, "material", "verify")
        code3, out3 = cli(tR, "check", "drafts/probe.json")
        ok(code == 0 and code2 == 0 and code3 == 2 and "retired" in out3, "retire: verify PASSes again; drafts on the retired file stay BLOCKED", out2 + out3[-200:])
        lp = tR / "material" / "ledger.jsonl"; lines = lp.read_text().splitlines()
        lines[0] = lines[0].replace("2026-11-27", "2026-11-20"); lp.write_text("\n".join(lines) + "\n")
        code, out = cli(tR, "material", "add", "--text", "anything", "--kind", "note", "--date", "2026-11-28")
        ok(code == 2 and "BLOCKED" in out and "hash chain" in out, "a tampered ledger BLOCKS material add with exit 2", out)
        # 8. formats: plan takes a listed format, the brief asks for slot values, pick renders then gates
        FCFG = {"products": {"exampleapp": {"name": "Exampleapp", "lang": "en", "voices": ["quiet-builder", "cozy-maker"],
                                            "by_type": {"life": "cozy-maker", "pitch": "cozy-maker"}, "formats": ["F1", "F3", "F2"]}},
                "tones": RC.FIX_CFG["tones"]}
        tF = Path(tempfile.mkdtemp(prefix="writer-fmt-")); tmps.append(tF)
        (tF / "threads.json").write_text(json.dumps(FCFG)); (tF / "templates.json").write_text(json.dumps(RC.FIX_TPL))
        G.configure(tF, tF / "material")
        quiet(material_add, text="Before building Exampleapp I tried Sipwell, Tidewater and Glassful. Sipwell fills a cup as you log, "
              "Tidewater is one tap per glass with no account, Glassful has a widget that nags at 3pm. Exampleapp logs a glass from the lock screen.",
              kind="note", date="2026-11-26", type_hint="pitch", about="water apps I tried")
        code, out = cli(tF, "slot", "--date", "2026-11-28", "--product", "exampleapp")
        fp = next((tF / "drafts").glob("*-pitch.json"), None); fm = load_json(fp) if fp else {}
        ok(code == 0 and fm.get("format") == "F1" and fm.get("media") == {"kind": "image", "render": "F1.icon-row"} and "[F1]" in out,
           "formats: a pitch slot takes the product's F1 (F3 is listed but never automatic)", out)
        code, out = cli(tF, "brief", fp)
        bt = (tF / "briefs" / f"{fm.get('id')}.md").read_text() if code == 0 else out
        ok(code == 0 and "## Format F1" in bt and "{audience}" in bt and '"mine": {"name": "Exampleapp"' in bt and "sets of slot values" in bt,
           "formats: the brief shows the exact template lines and asks for slot values", bt[:300])
        ok(compile_brief(load_json(fp), FCFG, []) == compile_brief(load_json(fp), FCFG, []), "formats: the brief is byte-identical")
        good = {"audience": "people who forget to drink water", "emoji": "☕",
                "items": [{"name": "Sipwell", "does": "fills a cup as you log"}, {"name": "Tidewater", "does": "one tap per glass, no account"},
                          {"name": "Glassful", "does": "a widget that nags at 3pm"}], "mine": {"name": "Exampleapp", "does": "logs a glass from the lock screen"}}
        save_json(fp.with_name(fp.stem + ".candidates.json"), {"brief_sha": load_json(fp)["brief_sha"], "model": "fixture",
                                                               "candidates": [{k: v for k, v in good.items() if k != "mine"}, "3 apps I tried", good,
                                                                              dict(good, items=good["items"][:2])]})
        code, out = cli(tF, "pick", fp); pm = load_json(fp)
        ok("FMT-STRUCT" in out and "other apps before the owner's, got 2" in out, "formats: an F1 list with 2 other apps FAILs (3-4)", out)
        ok("emoji 1-3 in post 1" in bt and "emoji 0-" not in bt, "formats: the brief states one emoji range", bt[:600])
        want = RC.render(dict(id=pm["id"], format="F1", voice=pm["voice"], lang="en", product="exampleapp", slots=good), RC.FIX_TPL, FCFG)["posts"]
        ok(code == 0 and pm.get("slots") == good and pm.get("posts") == want and out.count("SLOTS:") == 2 and "render_image.py --from-copy" in out,
           "formats: pick renders slot values, FAILs post text and broken slots, keeps the PASS", out)
        quiet(material_add, text="Filmed the lock screen widget logging a glass", kind="note", date="2026-11-27", about="widget clip")
        code, out = cli(tF, "slot", "--date", "2026-11-29", "--product", "exampleapp", "--format", "F3")
        ok(code == 2 and "not cozy-maker" in out and "native Topic" in out, "formats: slot --format F3 is BLOCKED with every reason (tone, Topic)", out)
        code, out = cli(tF, "slot", "--date", "2026-11-29", "--product", "exampleapp", "--format", "F4")
        ok(code == 2 and "not in exampleapp's formats" in out, "formats: a pinned format must be in the product's formats", out)
        F4c = json.loads(json.dumps(FCFG)); P4 = F4c["products"]["exampleapp"]
        P4.update(formats=["F1", "F4"], topics=["Indie Dev"]); P4["by_type"]["struggle"] = "cozy-maker"
        (tF / "threads.json").write_text(json.dumps(F4c))
        (tF / "templates.json").write_text(json.dumps(dict(RC.FIX_TPL, F4={"cozy-maker": {"en": {"post1": ["{problem}. tried {tried} {emoji}\n{question}"]}}})))
        quiet(material_add, text="My lock screen widget drains battery. I tried a refresh every 15 minutes. How do people test widgets?",
              kind="note", date="2026-11-28", type_hint="struggle", about="widget battery")
        code, out = cli(tF, "slot", "--date", "2026-11-30", "--product", "exampleapp", "--format", "F4", "--file", "material/2026-11-28-note-widget-battery.md")
        f4 = next((tF / "drafts").glob("*-struggle.json"), None); m4 = load_json(f4) if f4 else {}
        ok(code == 0 and m4.get("topic") == "Indie Dev" and m4.get("format") == "F4", "formats: slot gives a Topic format its product topic", out)
        if f4:
            cli(tF, "brief", f4)
            save_json(f4.with_name(f4.stem + ".candidates.json"), {"brief_sha": load_json(f4)["brief_sha"], "model": "fixture", "candidates": [
                {"problem": "my lock screen widget drains battery", "tried": "a refresh every 15 minutes", "emoji": "☕", "question": "how do people test widgets?"},
                {"problem": "my lock screen widget drains battery", "emoji": "☕", "question": "how do people test widgets?"},
                {"problem": "my lock screen widget drains battery", "tried": "", "emoji": "☕", "question": "how do people test widgets?"}]})
            code, out = cli(tF, "pick", f4)
            ok(code == 0 and "PICKED" in out and "SLOTS: missing ['tried']" in out, "formats: F4 picks a PASS; a set missing a key FAILs SLOTS", out)
            b4 = (tF / "briefs" / f"{m4['id']}.md").read_text(encoding="utf-8")
            ok("needs ['tried'] filled" in out and "never empty: problem, tried, question" in b4,
               "formats: an F4 with tried \"\" FAILs SLOTS, and the brief says which slots are never empty", out)
        req, _ = slot_names({"format": "F5", "subtype": "origin", "id": "x", "voice": "cozy-maker", "lang": "en"}, {"origin": ["{product}: {problem}. {detail} {name} {emoji}"]})
        ok("name" in req and "detail" in req, "formats: the brief asks for every template slot, including name", req)
        tE = Path(tempfile.mkdtemp(prefix="writer-empty-")); tmps.append(tE)
        (tE / "threads.json").write_text(json.dumps(FCFG)); (tE / "templates.json").write_text(json.dumps(RC.FIX_TPL))
        code, out = cli(tE, "slot", "--date", "2026-11-29", "--product", "exampleapp", "--format", "F1")
        ok(code == 2 and "BLOCKED" in out and "collect" in out and "Traceback" not in out, "formats: a pinned slot with no material is BLOCKED, not a crash", out)
        (tF / "templates.json").unlink()
        code, out = cli(tF, "plan", "--week-of", "2026-12-08", "--product", "exampleapp")
        ok(code == 2 and "templates.json" in out, "formats: listed formats with no templates.json -> BLOCKED", out)
        F2c = json.loads(json.dumps(FCFG)); F2c["products"]["exampleapp"]["formats"] = ["F5/nope"]; (tF / "threads.json").write_text(json.dumps(F2c))
        code, out = cli(tF, "plan", "--week-of", "2026-12-08", "--product", "exampleapp")
        ok(code == 2 and "subtype" in out, "formats: an unknown subtype in threads.json -> BLOCKED", out)
        tM = Path(tempfile.mkdtemp(prefix="writer-two-")); tmps.append(tM)
        M2 = json.loads(json.dumps(FCFG)); M2["products"]["otherapp"] = dict(M2["products"]["exampleapp"], name="Otherapp")
        (tM / "threads.json").write_text(json.dumps(M2)); (tM / "templates.json").write_text(json.dumps(RC.FIX_TPL))
        cli(tM, "plan", "--week-of", "2026-12-08", "--product", "exampleapp")
        c2, o2 = cli(tM, "plan", "--week-of", "2026-12-08", "--product", "otherapp")
        ok(c2 == 2 and "one account" in o2 and "exampleapp" in o2 and not list((tM / "drafts").glob("*otherapp*")),
           "plan: a second product is BLOCKED, never handed another product's week slots", o2)
        c2, o2 = cli(tM, "plan", "--week-of", "2026-12-15", "--product", "otherapp")
        c2b, o2b = cli(tM, "slot", "--date", "2026-12-16", "--product", "otherapp")
        ok(c2 == 2 and c2b == 2 and "one account" in o2 and "one account" in o2b and not list((tM / "drafts").glob("*otherapp*")),
           "plan (another week) and slot for a second product are BLOCKED too", o2 + o2b)
        M2["products"]["otherapp"]["voices"] = ["genz-discovery"]; (tM / "threads.json").write_text(json.dumps(M2))
        c2, o2 = cli(tM, "plan", "--week-of", "2026-12-08", "--product", "otherapp")
        ok(c2 == 2 and "one account" in o2, "one-account BLOCK comes before the tone BLOCK (Case 19)", o2)
        tV = Path(tempfile.mkdtemp(prefix="writer-tone-")); tmps.append(tV)
        V2 = {"products": {"exampleapp": {"name": "Exampleapp", "lang": "en", "voices": ["genz-discovery"]}}}
        (tV / "threads.json").write_text(json.dumps(V2))
        c3, o3 = cli(tV, "plan", "--week-of", "2026-12-08", "--product", "exampleapp")
        ok(c3 == 2 and "owner's call" in o3 and "texture" in o3 and not (tV / "drafts").exists(),
           "plan: a product whose only tone is pitch-only is BLOCKED (owner adds a texture tone), no slots written", o3)
        c4, o4 = cli(tV, "slot", "--date", "2026-12-08", "--product", "exampleapp", "--type", "life")
        ok(c4 == 2 and "writes life" in o4, "slot --type life with a pitch-only tone -> BLOCKED, owner's call", o4)
        V2["products"]["exampleapp"]["voices"] = ["genz-discovery", "cozy-maker"]; (tV / "threads.json").write_text(json.dumps(V2))
        c5, o5 = cli(tV, "plan", "--week-of", "2026-12-08", "--product", "exampleapp")
        vs = [load_json(f)["voice"] for f in (tV / "drafts").glob("*-life.json")]
        ok(c5 == 2 and vs and set(vs) == {"cozy-maker"}, "plan: a texture slot takes the first tone allowed to write it, never a pitch-only one", o5)
        rv = {r["voice"] for r in load_json(next((tV / "drafts").glob("*-replies.json")))}
        ok(rv == {"cozy-maker"}, "plan: week replies take a conversational tone, never a pitch-only one", str(rv))
        vi = {"products": {"p": {"lang": "vi", "voices": ["quiet-builder", "dev-receipt"]}}}
        ok(reply_voice(vi, vi["products"]["p"]) == "dev-receipt", "replies take a tone that has the product's language", reply_voice(vi, vi["products"]["p"]))
        try: media_tests(ok, tmps, project)
        except Exception as e:  # a crash in the new cases is a red case, not a broken run
            import traceback; ok(False, "setup / media / ask / starter cases ran", traceback.format_exc()[-600:])
    finally:
        G.configure()
        for t in tmps: shutil.rmtree(t, ignore_errors=True)
    print("writer self-test", "ok" if not bad else "FAILED"); return 1 if bad else 0

def media_tests(ok, tmps, project):
    """setup, the media step, ask material and the starter kit, run through the documented commands."""
    STARTER = HERE.parent / "examples" / "starter-vi"
    t0 = Path(tempfile.mkdtemp(prefix="writer-setup-")); tmps.append(t0)
    c, o = cli(t0, "setup")
    ok(c == 2 and "formats: NOT_RUN (no writer project)" in o and "starter-vi" in o and not list(t0.iterdir()),
       "setup: no threads.json -> 'formats: NOT_RUN (no writer project)', the checklist, and no file written", o)
    # the media step on the fixture week
    tm = project(); tmps.append(tm)
    shot = tm / "assets" / "login.png"; shot.parent.mkdir(); shot.write_bytes(b"\x89PNG login screen")
    (tm / "assets" / "login-copy.png").write_bytes(shot.read_bytes()); (tm / "assets" / "mock.png").write_bytes(b"\x89PNG mock"); (tm / "assets" / "stock.jpg").write_bytes(b"JFIF stock photo")
    rows = [{"id": "SC1", "path": "assets/login.png", "kind": "screenshot", "capture": "real", "rights": "owned", "lang": "en", "proof": None,
             "shows": "the login screen App Review rejected in build 1.3", "tags": ["review"], "sha256": G.file_sha(shot)},
            {"id": "SC2", "path": "assets/login-copy.png", "kind": "screenshot", "capture": "real", "rights": "owned", "lang": "en", "proof": None,
             "shows": "the sign-in screen next to the streak banner", "tags": ["streak"], "sha256": G.file_sha(shot)},
            {"id": "MK1", "path": "assets/mock.png", "kind": "screenshot", "capture": "mock", "rights": "owned", "lang": "en", "proof": None,
             "shows": "a login screen mock from App Review week", "tags": ["review"], "sha256": G.file_sha(tm / "assets" / "mock.png")},
            {"id": "PH1", "path": "assets/stock.jpg", "kind": "photo", "capture": "real", "rights": "stock", "lang": "none", "proof": None,
             "shows": "a stock photo of coffee spilled on a keyboard", "tags": ["coffee"], "sha256": G.file_sha(tm / "assets" / "stock.jpg")}]
    (tm / "assets.json").write_text(json.dumps({"assets": rows}), encoding="utf-8")
    cfg = dict(FIX_CFG, media={"screenshot_recipe": "screenshot-plate"}); (tm / "threads.json").write_text(json.dumps(cfg), encoding="utf-8")
    cli(tm, "plan", "--week-of", "2026-12-01", "--product", "exampleapp")
    slot = lambda t: next((tm / "drafts").glob(f"*-{t}.json"))
    c, o = cli(tm, "media", f"drafts/{slot('struggle').name}")
    sm = load_json(slot("struggle"))
    ok(c == 0 and "image" in o and "assets/login.png" in o and "open" in o and (sm.get("media") or {}).get("asset") == "SC1",
       "media: a struggle post gets the matching screenshot from assets.json, and the agent is told to open it", o)
    ok((sm.get("media") or {}).get("recipe") == "screenshot-plate" and "--caption" in o, "media: screenshot_recipe puts the screenshot on a plate and asks for a caption", o)
    c, o = cli(tm, "media", f"drafts/{slot('community').name}")
    ok(c == 2 and "capture" in o and "SC1" in o and "MK1" in o and "SC2: the same file as SC1" in o,
       "media: the same asset (or the same bytes under another id) is not reused inside the window, mocks never: capture list with reasons", o)
    c, o = cli(tm, "media", f"drafts/{slot('life').name}")
    ok(c == 2 and "capture" in o and "PH1" in o and "stock" in o, "media: a stock photo never goes on a life post: capture list", o)
    c, o = cli(tm, "media", f"drafts/{slot('proof').name}")
    ok(c == 0 and "material/" in o and ".png" in o, "media: a post whose material is the owner's image uses that image", o)
    c, o = cli(tm, "brief", f"drafts/{slot('struggle').name}")
    bt = (tm / "briefs" / f"{load_json(slot('struggle'))['id']}.md").read_text(encoding="utf-8")
    ok(c == 0 and "## Image" in bt and "App Review rejected in build 1.3" in bt, "brief: the attached image's shows line goes into the brief", bt[-500:])
    c, o = cli(tm, "media", f"drafts/{slot('struggle').name}", "--caption", "build 1.3, rejected for this — again")
    ok(c == 1 and "MEDIA-CAPTION" in o and "caption" not in (load_json(slot("struggle")).get("media") or {}), "media --caption: a caption that fails a gate is not saved", o)
    c, o = cli(tm, "media", f"drafts/{slot('struggle').name}", "--caption", "the login screen from build 1.3")
    ok(c == 0 and load_json(slot("struggle"))["media"].get("caption") == "the login screen from build 1.3" and "render_image.py --from-copy" in o,
       "media --caption: a passing caption is saved and the render command printed", o)
    m = load_json(slot("craft")) if list((tm / "drafts").glob("*-craft.json")) else dict(load_json(slot("community")), id="x-picked")
    m = {k: v for k, v in m.items() if k != "media_step"}
    pk = tm / "drafts" / "x-picked.json"; save_json(pk, dict(m, id="x-picked", posts=["done"], brief_sha="abc"))
    c, o = cli(tm, "media", "drafts/x-picked.json")
    ok(c == 2 and "brief" in o, "media after a pick, with no media step before it, is BLOCKED: the image changes the brief", o)
    save_json(pk, dict(load_json(pk), media_step={"result": "asset"}))
    c, o = cli(tm, "media", "drafts/x-picked.json")
    ok(c == 0 and "already ran" in o and "BLOCKED" not in o, "media rerun on a picked post whose step already ran: 'already ran', nothing to delete", o)
    save_json(pk, dict(m, id="x-picked", source="", source_file=None)); c, o = cli(tm, "media", "drafts/x-picked.json")
    ok(c == 2 and "no material" in o and "capture" not in o, "media on an empty slot: collect the material first, no capture list", o); pk.unlink()
    # ask material: the owner's own question becomes one community slot a week
    ta = project(); tmps.append(ta)
    quiet(material_add, text="how do you keep a habit going on weekends?", kind="ask", date="2026-11-27")
    quiet(material_add, text="what do you do when a streak breaks on a trip?", kind="ask", date="2026-11-28")
    c, o = cli(ta, "plan", "--week-of", "2026-12-01", "--product", "exampleapp", "--posts", "5")
    asks = [load_json(f) for f in (ta / "drafts").glob("*.json") if not f.name.endswith("replies.json") and load_json(f).get("source", "").startswith("ask ")]
    ok(len(asks) == 1 and asks[0]["type"] == "community", "plan: an owner-logged ask becomes a community slot, at most one a week", o)
    code, o = quiet(material_add, text="what do you do on weekends? and on trips?", kind="ask", date="2026-11-29")
    ok(code == 2 and "one question" in o, "material add --kind ask: two questions are refused (one question per ask)", o)
    af = next(f for f in (ta / "drafts").glob("*.json") if not f.name.endswith("replies.json") and load_json(f).get("source", "").startswith("ask "))
    cli(ta, "brief", f"drafts/{af.name}", "--model", "fixture")
    bt = (ta / "briefs" / f"{af.stem}.md").read_text(encoding="utf-8")
    ok("## Ask post" in bt and "exactly that one question" in bt, "brief: an ask slot's brief carries the ask rules", bt[-600:])
    # the starter kit, saved by the owner as threads.json and templates.json
    tS = Path(tempfile.mkdtemp(prefix="writer-starter-")); tmps.append(tS)
    shutil.copyfile(STARTER / "threads.example.json", tS / "threads.json"); shutil.copyfile(STARTER / "templates.example.json", tS / "templates.json")
    c, o = cli(tS, "setup", "--product", "exampleapp")
    ok(c == 2 and "kit/exampleapp/icon-1024.png" in o and "media: NOT_RUN (no assets.json" in o and "SETUP: NOT_READY" in o,
       "setup on the starter: names the icon, assets.json and material the owner still adds", o)
    (tS / "kit" / "exampleapp").mkdir(parents=True); (tS / "kit" / "exampleapp" / "icon-1024.png").write_bytes(b"\x89PNG icon")
    ex = load_json(STARTER / "assets.example.json")
    for r in ex["assets"]:
        f = tS / r["path"]; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(("fixture " + r["id"]).encode())
        if r.get("sha256") not in (None, "UNKNOWN"): r["sha256"] = G.file_sha(f)
    save_json(tS / "assets.json", ex)
    G.configure(tS, tS / "material")
    for kind, date, typ, text in [("note", "2026-11-27", "life", "sáng nay mình quên tưới cây lần thứ ba trong tuần"),
                                  ("email", "2026-11-25", None, "App Review từ chối bản 1.4 vì màn hình đăng nhập"),
                                  ("ask", "2026-11-24", None, "mọi người giữ thói quen vào cuối tuần kiểu gì?"),
                                  ("decision", "2026-11-23", "craft", "mình chuyển biểu đồ chuỗi ngày lên đầu màn hình thống kê")]:
        quiet(material_add, text=text, kind=kind, date=date, type_hint=typ)
    c, o = cli(tS, "setup", "--product", "exampleapp")
    ok(c == 0 and "SETUP: READY" in o and "media: READY" in o and "UNKNOWN" in o, "setup on the completed starter: READY, and the UNKNOWN example row is named", o)
    c, o = cli(tS, "plan", "--week-of", "2026-12-01", "--product", "exampleapp", "--posts", "4")
    ok(c == 0 and "BLOCKED" not in o, "starter: the week plans in Vietnamese with the starter tones", o)
    c, o = cli(tS, "media", "--week-of", "2026-12-01")
    ok("BLOCKED" not in o and o.count("image") + o.count("capture") >= 4, "starter: every slot gets an image line or a capture list", o)
    lf = next((tS / "drafts").glob("*-life.json"))
    cli(tS, "brief", f"drafts/{lf.name}", "--model", "fixture")
    save_json(lf.with_name(lf.stem + ".candidates.json"), {"brief_sha": load_json(lf)["brief_sha"], "model": "fixture",
              "candidates": [["quên tưới cây lần thứ ba trong tuần rồi"], ["sáng nay lại quên tưới cây, lần thứ ba trong tuần"]]})
    c, o = cli(tS, "pick", f"drafts/{lf.name}")
    ok(c == 0 and "PICKED" in o, "starter: a Vietnamese life post picks a PASS through the starter config", o)
    # every variant of every starter template renders and passes the format gates
    stpl, scfg = load_json(STARTER / "templates.example.json"), load_json(STARTER / "threads.example.json")
    SL = {"F1": {"audience": "người hay quên uống nước", "items": [{"name": n, "does": "đánh dấu một lần mỗi ngày"} for n in ("Sipwell", "Tidewater", "Glassful")],
                 "mine": {"name": "Exampleapp", "does": "đánh dấu từ màn hình khoá"}},
          "F2": {"line": "12 người giữ chuỗi 7 ngày tuần này", "ask": "mọi người đo chuỗi ngày kiểu gì?"},
          "F4": {"problem": "app bị từ chối vì màn hình đăng nhập", "tried": "thêm tài khoản demo", "question": "mọi người xử lý kiểu gì?"},
          "F5/origin": {"product": "Exampleapp", "problem": "mình hay bỏ thói quen vào cuối tuần", "detail": "nên làm một app chỉ để đánh dấu mỗi tối"},
          "F5/milestone": {"product": "Exampleapp", "number": "100 người dùng", "detail": "đa số mở app buổi tối"}}
    MK = {"F1": {"kind": "image"}, "F2": {"kind": "screenshot", "proof": "P1"}, "F4": {}, "F5/origin": {"kind": "photos"}, "F5/milestone": {"kind": "screenshot"}}
    bad_t, seen = [], set()
    for x in scfg["products"]["exampleapp"]["formats"]:
        f, _, sub = x.partition("/")
        for i in range(40):
            mm = RC.render({"id": f"st{i}", "product": "exampleapp", "format": f, "subtype": sub or None, "slots": json.loads(json.dumps(SL[x])), "media": MK[x], "topic": scfg["products"]["exampleapp"]["topics"][0]}, stpl, scfg)
            if mm["template"] in seen: continue
            seen.add(mm["template"])
            fe = G.format_errors(mm, mm["posts"], G.resolve_tone(mm["voice"], scfg.get("tones")), mm["voice"], mm["lang"])[0]
            if fe: bad_t.append((mm["template"], fe))
    nvar = sum(len(v) if isinstance(v, list) else 0 for F in stpl.values() if isinstance(F, dict) for T in F.values() for L in T.values() for k, v in L.items() if k in ("post1",) or k in ("origin", "milestone"))
    ok(not bad_t and len(seen) == nvar, f"starter templates: all {nvar} variants render and pass FMT ({len(seen)} seen)", bad_t)
    G.configure()

# ---------------------------------------------------------------- 8. writer regression (live part is user-run)
def regress(agent_cmd=None, show=False, model="agent", timeout=600):
    """Plan the fixture week, brief every slot, hand each brief to a writer command, gate and pick what comes back.
    The writer reads the brief on stdin and prints the candidates JSON (or writes drafts/<id>.candidates.json).
    Deterministic everywhere except the writer, so a drop in PASS rate is the writer or the brief, not the harness."""
    import shlex, subprocess
    tmp = fixture_project()
    try:
        quiet(lambda: plan_week(FIX_CFG, "2026-12-01", "exampleapp", drafts_dir=tmp / "drafts"))
        slots = [f for f in sorted((tmp / "drafts").glob("2026-12-0*.json")) if "replies" not in f.name]
        if show:
            print(compile_brief(load_json(next(f for f in slots if f.name.endswith("-life.json"))), FIX_CFG, [])[0]); return 0
        if not agent_cmd: return blocked("pass --agent-cmd '<command that reads a brief on stdin>' (the deterministic part is --self-test)")
        rows = []
        for f in slots:
            quiet(cmd_brief, f, FIX_CFG, [], model, True)
            m = load_json(f); brief = (tmp / "briefs" / f"{m['id']}.md").read_text(encoding="utf-8")
            cf = f.with_name(f.stem + ".candidates.json")
            try: out = subprocess.run(shlex.split(agent_cmd), input=brief, capture_output=True, text=True, cwd=tmp, timeout=timeout).stdout
            except subprocess.TimeoutExpired: rows.append((m["id"], "BLOCKED", "writer timed out")); continue
            j = out[out.find("{"):out.rfind("}") + 1] if "{" in out else ""
            if j:
                try: save_json(cf, json.loads(j))
                except json.JSONDecodeError: pass
            if not cf.exists(): rows.append((m["id"], "BLOCKED", "no candidates JSON on stdout or in drafts/")); continue
            code, log = quiet(cmd_pick, f, FIX_CFG, [])
            n_pass = log.count("\nPASS ") + log.startswith("PASS ")
            rows.append((m["id"], {0: "PASS", 1: "FAIL"}.get(code, "BLOCKED"), f"{n_pass}/{len(load_json(cf).get('candidates', []))} candidates passed"
                         + ("" if code != 1 else "; " + log.splitlines()[0])))
        for r in rows: print(f"{r[1]:8} {r[0]}  {r[2]}")
        order = ["BLOCKED", "FAIL", "NOT_RUN", "PASS"]
        verdict = min((r[1] for r in rows), key=order.index, default="NOT_RUN")
        print(f"WRITER REGRESSION: {verdict}  ({sum(r[1] == 'PASS' for r in rows)}/{len(rows)} slots picked a PASS on round 1)")
        return {"PASS": 0, "FAIL": 1}.get(verdict, 2)
    finally:
        G.configure(); shutil.rmtree(tmp, ignore_errors=True)

def main():
    common = argparse.ArgumentParser(add_help=False)  # --project / --history work before or after the subcommand
    common.add_argument("--project", default=argparse.SUPPRESS); common.add_argument("--history", default=argparse.SUPPRESS, help="default: <project>/history.jsonl")
    ap = argparse.ArgumentParser(parents=[common]); ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    P = lambda parent, name: parent.add_parser(name, parents=[common])
    mt = P(sub, "material"); ms = mt.add_subparsers(dest="mcmd")
    a = P(ms, "add"); a.add_argument("file", nargs="?"); a.add_argument("--text"); a.add_argument("--kind", required=True)
    a.add_argument("--date", required=True); a.add_argument("--type"); a.add_argument("--about"); a.add_argument("--sidecar")
    ad = P(ms, "adopt"); ad.add_argument("files", nargs="+"); ad.add_argument("--kind"); ad.add_argument("--date")
    rt = P(ms, "retire"); rt.add_argument("files", nargs="+"); rt.add_argument("--reason", required=True)
    P(ms, "list"); P(ms, "verify")
    pl = P(sub, "plan"); pl.add_argument("--week-of", required=True); pl.add_argument("--product", required=True); pl.add_argument("--posts", type=int)
    sl = P(sub, "slot"); sl.add_argument("--date", required=True); sl.add_argument("--product", required=True)
    sl.add_argument("--file", help="material/<file> to use (default: the freshest free one)"); sl.add_argument("--type"); sl.add_argument("--time")
    sl.add_argument("--format", help="pin a format: F1, F2, F3, F4 or F5/<subtype> (F3 only this way)")
    br = P(sub, "brief"); br.add_argument("draft"); br.add_argument("--model", default="unknown"); br.add_argument("--fresh", action="store_true")
    pk = P(sub, "pick"); pk.add_argument("draft")
    ck = P(sub, "check"); ck.add_argument("draft", nargs="?"); ck.add_argument("--week-of")
    apv = P(sub, "approve"); apv.add_argument("draft")
    wt = P(sub, "weights"); wt.add_argument("--ledger", required=True)
    su = P(sub, "setup"); su.add_argument("--product")
    me = P(sub, "media"); me.add_argument("draft", nargs="?"); me.add_argument("--week-of"); me.add_argument("--caption")
    rg = P(sub, "regress"); rg.add_argument("--agent-cmd"); rg.add_argument("--show", action="store_true"); rg.add_argument("--model", default="agent")
    x = ap.parse_args()
    if x.self_test: sys.exit(self_test())
    if not x.cmd: ap.print_help(); sys.exit(2)
    if x.cmd == "regress": sys.exit(regress(x.agent_cmd, x.show, x.model))
    x.project, x.history = getattr(x, "project", None), getattr(x, "history", None)
    G.configure(x.project)
    cfg = PC.load_project(G.PROJECT)
    hp = Path(x.history) if x.history else G.PROJECT / "history.jsonl"
    hist = PC.load_history(hp if hp.exists() else None)
    drafts = G.PROJECT / "drafts"
    if x.cmd == "material":
        if x.mcmd == "add": sys.exit(material_add(src=x.file, text=x.text, kind=x.kind, date=x.date, type_hint=x.type, about=x.about, sidecar=x.sidecar))
        if x.mcmd == "adopt": sys.exit(material_adopt(x.files, x.kind, x.date))
        if x.mcmd == "retire": sys.exit(material_retire(x.files, x.reason))
        if x.mcmd == "list": sys.exit(material_list(drafts, hp))
        if x.mcmd == "verify": sys.exit(material_verify())
        mt.print_help(); sys.exit(2)
    if x.cmd == "plan":
        wf = G.PROJECT / "plan_weights.json"
        sys.exit(plan_week(cfg, x.week_of, x.product, x.posts, drafts, hp, load_json(wf) if wf.exists() else None)[0])
    wts = load_json(G.PROJECT / "plan_weights.json") if (G.PROJECT / "plan_weights.json").exists() else None
    if x.cmd == "slot": sys.exit(plan_slot(cfg, x.date, x.product, drafts, hp, x.file, x.type, x.time, wts, x.format))
    if x.cmd == "check":
        if bool(x.draft) == bool(x.week_of): print("BLOCKED  give one draft file or --week-of"); sys.exit(2)
        sys.exit(cmd_check(cfg, hist, drafts, x.draft, x.week_of))
    if x.cmd == "brief": sys.exit(cmd_brief(x.draft, cfg, hist, x.model, x.fresh))
    if x.cmd == "setup": sys.exit(cmd_setup(cfg, x.product))
    if x.cmd == "media":
        if bool(x.draft) == bool(x.week_of): print("BLOCKED  give one draft file or --week-of"); sys.exit(2)
        sys.exit(cmd_media(cfg, drafts, hp, x.draft, x.week_of, x.caption))
    if x.cmd == "pick": sys.exit(cmd_pick(x.draft, cfg, hist))
    if x.cmd == "approve": sys.exit(cmd_approve(x.draft, cfg, hist, hp))
    if x.cmd == "weights": sys.exit(cmd_weights(x.ledger))

if __name__ == "__main__":
    main()
