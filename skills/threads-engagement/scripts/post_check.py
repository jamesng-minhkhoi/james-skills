#!/usr/bin/env python3
"""
post_check.py - one verdict per Threads post, and one per week. Same input -> same verdict.

The words come from the writer (a person or a model); the verdict comes from here. A post
exists only as a manifest, and only a PASS is handed over for posting.

Usage (run from the project folder, or pass --project):
  python3 post_check.py post drafts/<file>.json [--history history.jsonl]
  python3 post_check.py week drafts/*.json [--replies replies.json] [--history history.jsonl]
  python3 post_check.py --self-test

Manifest (one post):
  {"id", "date": "YYYY-MM-DD", "time": "HH:MM" (week only), "lang", "type",
   "voice": a tone from tones.json (cozy-maker, quiet-builder, lowercase-storyteller, dev-receipt, mascot-banter, genz-discovery),
   "product": a key in threads.json "products" (its allowed tones are enforced),
   "persona": "owner" | "reference:<name>" (optional; without it the tone's limits are the ceiling),
   "source": "<material word> YYYY-MM-DD: what the owner supplied",
   "source_file": "material/<file>",
   "posts": ["post 1", "optional post 2 (links go here)"],
   optional: "product_terms", "format", "subtype", "trigger" (T1-T6), "topic", "media": {"kind", "proof"}, "slots", "template"}
Project config (optional, private to the project): <project>/threads.json
  {"products": {"exampleapp": {"name": "Exampleapp", "terms": [], "voices": ["cozy-maker", "quiet-builder"],
                               "by_type": {"proof": "quiet-builder"}}},
   "tones": {"cozy-maker": {"palette": ["<the emoji this account uses>"], "emoji_max": 2}},
   "product_terms": [], "acronyms": ["all-caps words that are not shouting"], "banned_patterns": [["regex", "why", "RULE-ID (optional)"]],
   "banned_sets": {"<name>": [["regex", "why"]]}}   with products.<p>.banned_sets: ["<name>"]
  Bans are case-insensitive and word-bounded (a pattern starting with ^, a word boundary, (? or a symbol keeps its own edges;
  a side whose own character is Japanese or Chinese gets no edge).
  "voices" lists the tones a product may use (first = primary); "by_type" pins a tone for a post type.
  "tones" narrows a catalog tone or defines a new one (languages, case, limits, punctuation maxima).
History: JSONL, one {"id", "date", "posts": [...]} per line, for duplicate and opener checks.

House rules every project shares (THREADS-*): 500 chars per post, no hashtags (use Topic),
no link in post 1, no em/en dash or ' - ' separator, no hype emoji, the social-copy AI-tone
lexicon, no near-duplicate of a post within 30 days. Typed gates: post_gates.py.
A format post (format F1-F5) is also checked against formats.json (FMT-*, post_gates.format_errors);
render_copy.py renders one from slot values. lexicon.json adds AI-TONE-VI/JA, THREADS-HYPE and PC-DISCLOSE.
Exit: 0 PASS, 1 FAIL, 2 BLOCKED (or NOT_RUN for a week with no text yet).
"""
import argparse, datetime as dt, json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "social-copy" / "scripts"))
import post_gates as G  # noqa: E402
try:
    import lint_post as LP  # EN AI-tone lexicon owner
except ImportError:
    LP = None

CHAR_LIMIT = 500
DUP_JACCARD = 0.6
WINDOW_DAYS = 30
HYPE_EMOJI = set("🔥🚀👇🚨🩸💀💯⚡📢🆓✅❌👉") | {"‼"}
HASHTAG = re.compile(r"(?<![\w&])#[^\W\d_][\w]*")

def nfc(s): return unicodedata.normalize("NFC", s)

def grams(t, n=3):
    t = re.sub(r"[^\w ]", "", G.P.EMOJI_RE.sub("", t.lower()))
    t = re.sub(r"\s+", " ", t).strip()
    return {t[i:i + n] for i in range(max(0, len(t) - n + 1))}

def jaccard(a, b): return len(a & b) / len(a | b) if a and b else 0.0

def load_project(project):
    f = Path(project) / "threads.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

def load_history(path):
    out = []
    if not path: return out
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip(): continue
        r = json.loads(line); txt = nfc((r.get("posts") or [r.get("text", "")])[0])
        d = (r.get("date") or r.get("time") or "")[:10]
        if not d: continue
        out.append({"id": r.get("id", f"line{n}"), "date": dt.date.fromisoformat(d), "g": grams(txt), "opener": G.opener(txt),
                    "reply": r.get("kind") == "reply", "text": txt})
    return out

def house_rules(m, posts, cfg, history, batch_seen, kind="post"):
    E, W, C = [], [], []
    err = lambda r, x: E.append(f"{r}: {x}")
    full = "\n".join(posts)
    for i, p in enumerate(posts, 1):
        body = G.HANDLE_RE.sub("", G.LINK_RE.sub("", p))
        if len(p) > CHAR_LIMIT: err("THREADS-LEN", f"post {i} is {len(p)} chars > {CHAR_LIMIT}")
        if HASHTAG.search(p): err("THREADS-HASHTAG", f"post {i} has a hashtag; use the Topic field instead")
        if "—" in p or "–" in p: err("AI-TONE-02", f"post {i} uses an em/en dash")
        if re.search(r"\S - \S", body): err("AI-TONE-02", f"post {i} uses ' - ' as a sentence separator")
        for e in G.P.EMOJI_RE.findall(p):
            if e.replace("️", "") in HYPE_EMOJI: err("THREADS-HYPE", f"post {i} uses hype emoji {e}")
        if "‼" in p: err("THREADS-HYPE", f"post {i} uses ‼")
    if kind == "post" and G.LINK_RE.search(posts[0]): err("THREADS-LINK-P1", f"link in post 1 ('{G.LINK_RE.search(posts[0]).group(0)}'); move it to post 2")
    E += G.lexicon_errors(full)
    E += G.ban_errors(full, cfg, m.get("product"))
    if LP is None: C.append("AI-TONE-01/03: NOT_RUN (social-copy/scripts/lint_post.py not found)")
    else:
        for pat, label in LP.BANNED_PHRASES:
            mm = re.search(pat, full, re.I)
            if mm: err("AI-TONE-01", f"'{mm.group(0)}' ({label})")
        for pat in LP.NOT_BUT_PATTERNS:
            mm = re.search(pat, full)
            if mm: err("AI-TONE-03", f"'{mm.group(0)}'")
        for pat, label in LP.JUDGMENT_WORDS:
            if re.search(pat, full, re.I): W.append(f"AI-TONE-01: judgment word '{label}'")
    if kind == "reply": return E, W, C  # replies have their own duplicate rule (REPLY-DUP)
    g1 = grams(posts[0]); day = dt.date.fromisoformat(m["date"])
    for h in history:
        if h["id"] == m["id"] or h.get("reply"): continue  # an approved copy of this post is not a duplicate of it
        if abs((day - h["date"]).days) <= WINDOW_DAYS and jaccard(g1, h["g"]) >= DUP_JACCARD:
            err("THREADS-DUP", f"post 1 is {jaccard(g1, h['g']):.0%} similar to '{h['id']}' ({h['date']})")
    for oid, og in batch_seen:
        if jaccard(g1, og) >= DUP_JACCARD: err("THREADS-DUP", f"post 1 is {jaccard(g1, og):.0%} similar to batch item '{oid}'")
    batch_seen.append((m["id"], g1))
    return E, W, C

def check_one(m, cfg, history, batch_seen):
    for k in ("id", "date", "lang", "type", "posts"):
        if k not in m: return [f"INPUT: missing '{k}'"], [], [], True
    if not isinstance(m["posts"], list) or not m["posts"] or not all(isinstance(x, str) and x.strip() for x in m["posts"]):
        return ["INPUT: posts must be a non-empty list of non-empty strings"], [], [], True
    try: dt.date.fromisoformat(m["date"])
    except ValueError: return [f"INPUT: date {m['date']!r} is not YYYY-MM-DD"], [], [], True
    posts = [nfc(p) for p in m["posts"]]
    fmt = m.get("format"); fmt_key = (f"{fmt}/{m['subtype']}" if m.get("subtype") else fmt) if fmt else None
    vid, lang = m.get("voice"), m["lang"]
    tone = G.resolve_tone(vid, cfg.get("tones"))
    if not vid: return [f"PC-VOICE-INPUT: missing 'voice' (a tone: {list(G.TONES)})"], [], [], True
    if not tone: return [f"PC-VOICE-INPUT: unknown voice '{vid}' (tones: {list(G.TONES)}, or define it in threads.json \"tones\")"], [], [], True
    if lang.split("+")[0] not in tone["languages"]: return [f"PC-VOICE-INPUT: {vid} has no '{lang}' rules (has {tone['languages']})"], [], [], True
    products = cfg.get("products", {})
    prod = products.get(m.get("product") or "")
    VE, VW = [], []
    if tone.get("types") and m["type"] not in tone["types"]:
        VE.append(f"PC-VOICE-TYPE: {vid} is for {tone['types']} posts only; a feed in it reads as a billboard")
    if not tone.get("human_like", True): VW.append(f"PC-VOICE-HUMAN: {vid} is a promo voice; keep it to a pitch now and then")
    if prod:
        allowed = prod.get("voices") or []
        pinned = (prod.get("by_type") or {}).get(m["type"])
        if allowed and vid not in allowed: VE.append(f"PC-VOICE-PRODUCT: {m['product']} speaks as {allowed}, not {vid}")
        elif pinned and pinned != vid: VE.append(f"PC-VOICE-PRODUCT: {m['product']} writes {m['type']} posts as {pinned}, not {vid}")
    elif products and m.get("product"): return [f"PC-VOICE-INPUT: product '{m['product']}' is not in threads.json products {list(products)}"], [], [], True
    elif not products: VW.append("PC-VOICE-PRODUCT: no products in threads.json, so which tones a product may use is not checked")
    names = [x.get("name", "") for x in products.values() if isinstance(x, dict)]
    caps_ok = [w for n in names + list(cfg.get("product_terms", [])) + list(cfg.get("acronyms", [])) for w in re.findall(r"[^\W\d_]+", n)]
    terms = list(cfg.get("product_terms", [])) + list((prod or {}).get("terms", []))
    gE, gW, gC, blocked = G.check(m, posts, fmt_key, products, tone["limits"]["emoji_max"], terms,
                                  fallback_card=G.tone_card(vid, tone))
    if blocked: return gE, gW, gC, True
    tE, tC = G.tone_errors(posts, tone, vid, lang.split("+")[0], caps_ok, fmt_key)
    fE, fC = G.format_errors(m, posts, tone, vid, lang.split("+")[0])
    if any(e.startswith("FMT-INPUT") for e in fE): return fE, [], [], True
    tE, tC = tE + fE, tC + fC
    hE, hW, hC = house_rules(m, posts, cfg, history, batch_seen)
    mE, mC = media_checks(m, cfg)
    return hE + VE + tE + gE + mE, hW + VW + gW, hC + tC + gC + mC, False

CAPTION_MAX, CAPTION_LINES = 70, 2

def caption_errors(m, cfg):
    """An image caption is post text: the same bans, dash rule and grounding, plus its own size limits."""
    med = m.get("media") or {}; cap = med.get("caption")
    if cap is None: return []
    if med.get("recipe") != "screenshot-plate": return ["MEDIA-CAPTION: a caption belongs to a screenshot-plate image only"]
    c = nfc(str(cap)); E = []
    err = lambda x: E.append(f"MEDIA-CAPTION: {x}")
    if not c.strip(): err("empty")
    if len(c) > CAPTION_MAX: err(f"{len(c)} chars > {CAPTION_MAX}")
    if c.count("\n") + 1 > CAPTION_LINES: err(f"more than {CAPTION_LINES} lines")
    if "—" in c or "–" in c or re.search(r"\S - \S", c): err("AI-TONE-02: a dash")
    if G.P.EMOJI_RE.search(c): err("emoji in an image caption; keep emoji in the post")
    if G.LINK_RE.search(c) or HASHTAG.search(c): err("a link or hashtag")
    E += [f"MEDIA-CAPTION: {x}" for x in G.lexicon_errors(c) + G.ban_errors(c, cfg, m.get("product"))]
    ground, _ = G.read_material(m.get("source_file"))
    ground = ground or G.FC.SOURCE_DATE.sub(" ", m.get("source") or "")
    if med.get("asset"):
        shows, _ = G.asset_shows(med["asset"]); ground += "\n" + (shows or "")
    for raw, vals in G.post_numbers([c], None):
        if vals and not (vals & G.num_values(ground)): err(f"PC-GROUND-NUM: '{raw}' is not in the material or what the image shows")
    T = G.TYPES["types"].get(m.get("type"), {})
    if T.get("product_mention") == "forbidden" and G.mentions(c, G.product_terms(m, cfg.get("products"))): err("names the product on a post that never does")
    return E

def media_checks(m, cfg):
    """(errors, checks): caption gates, and a MEDIA line saying whether the media step ran."""
    E = caption_errors(m, cfg); C = []
    med, step = m.get("media") or {}, m.get("media_step") or {}
    pol = G.TYPES["media_policy"].get(m.get("type"), {})
    wanted = pol.get("default") == "wanted" and not G.FC.is_ask(m.get("source"))
    if med.get("recipe") == "screenshot-plate" and not med.get("caption"):
        C.append("MEDIA-CAPTION: NOT_RUN (no caption yet: writer.py media <draft> --caption \"...\")")
    if step.get("result") == "capture": C.append("MEDIA: NOT_RUN (capture needed: " + "; ".join(step.get("checklist", [])[:1]) + ")")
    elif not med.get("kind") and not med.get("render") and wanted and step.get("result") != "none":
        C.append(f"MEDIA: NOT_RUN (no image attached and no capture list: writer.py media drafts/{m.get('id')}.json)")
    return E, C

def run(manifests, cfg, history):
    seen, results, worst = [], [], 0
    batch = G.batch_check(manifests, [(h["id"], h["opener"], h["date"]) for h in history if h.get("opener") and not h.get("reply")], WINDOW_DAYS)
    for m in manifests:
        E, W, C, bad = check_one(m, cfg, history, seen)
        if not bad: E = E + batch.get(m.get("id"), [])
        verdict = "BLOCKED" if bad else ("FAIL" if E else "PASS")
        worst = max(worst, 2 if bad else (1 if E else 0))
        results.append({"id": m.get("id"), "verdict": verdict, "errors": E, "warnings": W, "not_run": C})
    return results, worst

# ---------------------------------------------------------------- replies
REPLY_MAX = 280          # replies on person-like accounts run ~30 chars; this is a ceiling, not a target
REACTION_CHARS = 30      # a short reaction ("same", "ha, mine too") may share no word with the parent

def check_reply(r, cfg, history, batch):
    """One reply manifest: {id, date, lang, voice, product, target: own|stranger, invited, parent, text, [source_file]}."""
    E, W, C = [], [], []
    err = lambda rid, x: E.append(f"{rid}: {x}")
    for k in ("id", "date", "lang", "voice", "target", "text"):
        if not r.get(k): return [f"INPUT: reply missing '{k}'"], [], [], True
    if r["target"] not in ("own", "stranger"): return [f"INPUT: target {r['target']!r} not own|stranger"], [], [], True
    if r["target"] == "stranger" and not str(r.get("parent", "")).strip():
        return ["INPUT: a reply on a stranger's post needs 'parent' (the post's text, pasted)"], [], [], True
    tone = G.resolve_tone(r["voice"], cfg.get("tones"))
    if not tone or r["lang"].split("+")[0] not in tone["languages"]:
        return [f"PC-VOICE-INPUT: no '{r['lang']}' rules for voice '{r['voice']}'"], [], [], True
    text = nfc(r["text"]); parent = nfc(str(r.get("parent", "")))
    prod = (cfg.get("products") or {}).get(r.get("product") or "") or {}
    if prod.get("voices") and r["voice"] not in prod["voices"]: err("PC-VOICE-PRODUCT", f"{r['product']} speaks as {prod['voices']}, not {r['voice']}")
    terms = G.product_terms(r, cfg.get("products"), list(cfg.get("product_terms", [])) + list(prod.get("terms", [])))
    hit = [(text.lower().find(t.lower()), t) for t in terms if G.mentions(text, [t])]
    stranger = r["target"] == "stranger"
    if stranger and hit and not r.get("invited"):
        err("REPLY-PLUG", f"names {hit[0][1]} under a stranger's post that didn't ask for apps")
    if stranger and hit and r.get("invited") and min(i for i, _ in hit) < G.FC.PLUG_LEAD_CHARS:
        err("REPLY-ENGAGE-FIRST", f"names the product in the first {G.FC.PLUG_LEAD_CHARS} chars; answer the person first")
    if stranger and G.LINK_RE.search(text): err("REPLY-LINK", "no links under strangers' posts")
    if stranger and not (G.content_tokens(text) & G.content_tokens(parent)):
        if len(text) > REACTION_CHARS: err("REPLY-PARENT", "shares no word with the parent post; reply to what they said")
        else: W.append(f"REPLY-PARENT: short reaction ({len(text)} chars) with no word from the parent")
    if len(text) > REPLY_MAX: err("REPLY-LEN", f"{len(text)} chars; replies stay under {REPLY_MAX}")
    nums = [(raw, v) for raw, v in G.post_numbers([text], None) if v and not (v & G.num_values(parent))]
    if nums:
        if not r.get("source_file"): err("REPLY-GROUND", f"'{nums[0][0]}' needs the owner's material: add source_file, or drop the number")
        else:
            ground, why = G.read_material(r["source_file"])
            if why: return [f"PC-SOURCE-FILE: {why}"], [], [], True
            for raw, v in nums:
                if not (v & G.num_values(ground or "")): err("REPLY-GROUND", f"'{raw}' is not in the material")
    tE, tC = G.tone_errors([text], tone, r["voice"], r["lang"].split("+")[0], [w for t in terms for w in re.findall(r"[^\W\d_]+", t)])
    tE = [e for e in tE if not e.startswith("TONE-EMOJI")] + \
         [f"TONE-EMOJI: {n} emoji; {r['voice']} uses at most {tone['limits']['emoji_max']}" for n in [len(G.P.EMOJI_RE.findall(text))] if n > tone["limits"]["emoji_max"]]
    hE, hW, hC = house_rules(dict(r, posts=[text]), [text], cfg, [], [], kind="reply")
    if len(text) >= G.FC.DUP_MIN_CHARS:
        mine = G.FC.norm(text)
        others = [(o["id"], G.FC.norm(nfc(o["text"]))) for o in batch if o is not r and o.get("text")] + \
                 [(h["id"], G.FC.norm(h["text"])) for h in history if h.get("reply") and h["id"] != r["id"]]
        for oid, ot in others:
            if len(ot) >= G.FC.DUP_MIN_CHARS and G.FC.SequenceMatcher(None, mine, ot).ratio() >= G.FC.DUP_RATIO:
                err("REPLY-DUP", f"near-duplicate of reply '{oid}'; the same reply pasted around reads as a bot"); break
    return hE + E + tE, hW + W, hC + tC, False

def run_replies(replies, cfg, history):
    results, worst = [], 0
    for r in replies:
        E, W, C, bad = check_reply(r, cfg, history, replies)
        worst = max(worst, 2 if bad else (1 if E else 0))
        results.append({"id": r.get("id"), "verdict": "BLOCKED" if bad else ("FAIL" if E else "PASS"), "errors": E, "warnings": W, "not_run": C})
    return results, worst

def print_results(res):
    for r in res:
        print(f"{r['verdict']:8} {r['id']}")
        for e in r["errors"]: print(f"   ✗ {e}")
        for w in r["warnings"]: print(f"   ! {w}")
        for c in r.get("not_run", []): print(f"   - {c}")

def week_plan(ms, replies, cfg):
    terms = set(cfg.get("product_terms", []))
    for m in ms: terms |= set(G.product_terms(m, cfg.get("products"), (cfg.get("products", {}).get(m.get("product") or "") or {}).get("terms", [])))
    days = sorted(m["date"] for m in ms if m.get("date"))
    return {"week_of": days[0] if days else None, "product_terms": sorted(terms), "lang": next((m["lang"] for m in ms if m.get("lang")), "en"),
            "native_topic": "available" if any(m.get("topic") for m in ms) else "unavailable",
            "posts": [{"id": m.get("id"), "day": m.get("date"), "time": m.get("time", ""), "type": m.get("type"),
                       **({"topic": m["topic"]} if m.get("topic") else {}),
                       "source": m.get("source", ""), "text": m.get("posts", [])} for m in ms],
            "replies": [{k: r.get(k, "") for k in ("id", "target", "invited", "parent", "text")} for r in replies]}

def cmd_week(ms, cfg, history, replies, plan_out=None):
    if G.FC is None: print("BLOCKED  feed_check.py not found next to post_check.py"); return 2
    print("== posts")
    written = [m for m in ms if m.get("posts")]
    planned = [m.get("id") for m in ms if not m.get("posts")]
    res, pcode = run(written, cfg, history) if written else ([], 0)
    for pid in planned: print(f"NOT_RUN  {pid}  (no text yet: shape pass)")
    print_results(res)
    drafted = [r for r in replies if str(r.get("text", "")).strip()]
    rcode, reply_v = 0, ("NOT_RUN" if replies and len(drafted) < len(replies) else "PASS")
    if drafted:
        print("\n== replies")
        rres, rcode = run_replies(drafted, cfg, history); print_results(rres)
        reply_v = {0: reply_v, 1: "FAIL", 2: "BLOCKED"}[rcode]
    print("\n== week (feed_check)")
    plan = week_plan(ms, replies, cfg)
    if plan_out: Path(plan_out).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    fr = G.FC.check(plan)
    for gid, status, msg in fr["gates"]: print(f"{status:8} {gid:22} {msg}")
    for c in fr["checks"]: print(f"{'check':8} {'HF-DUP-OWN':22} {c}")
    post_v = {0: "PASS", 1: "FAIL", 2: "BLOCKED"}[pcode]
    if planned and post_v == "PASS": post_v = "NOT_RUN"
    order = ["BLOCKED", "FAIL", "NOT_RUN", "PASS"]  # a FAIL outranks NOT_RUN: there is already something to fix
    week_v = min(post_v, reply_v, fr["verdict"], key=order.index)
    media = [x for r in res for x in r.get("not_run", []) if x.startswith("MEDIA")]
    media_v = f"NOT_RUN ({len(media)} post(s) without an image or capture list)" if media else ("PASS" if written else "NOT_RUN")
    print(f"\nPOSTS: {post_v}   REPLIES: {reply_v}   FEED: {fr['verdict']}   WEEK: {week_v}   MEDIA: {media_v}")
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2, "NOT_RUN": 2}[week_v]

# ---------------------------------------------------------------- self-test (generic fixtures only)
B = {"date": "2026-11-28", "lang": "en", "voice": "plain", "persona": "owner", "product_terms": ["Exampleapp"]}
# "plain" is a project-defined tone (threads.json "tones"), so the gate cases don't depend on one catalog tone.
CFG = {"tones": {"plain": {"languages": ["en"], "case": "any", "limits": {"chars": 500, "lines": 8, "emoji_min": 0, "emoji_max": 3},
                           "exclaim_max": 1, "question_max": 1, "ellipsis_max": 0, "allcaps_words_max": 0}}}
S_LIFE = "note 2026-11-26: I spilled coffee on the keyboard during my standup call"
S_PROOF = "dashboard screenshot 2026-11-25: 12 people finished the 7-day streak"
MAT = {"life.md": S_LIFE, "proof.md": S_PROOF, "review.md": "email 2026-11-24: App Review rejected build 1.3 over the login screen",
       "thanks.md": "note 2026-11-20: thinking about thanking people", "dm.md": "dm 2026-11-22: a user said the streak got them back to running",
       "dash.txt": "12 people finished the 7-day streak (my count, 2026-11-25)", "vi.md": "screenshot 2026-11-25: 3 lỗi xuất bài vẫn chưa sửa",
       "ask.md": "how do you keep a habit going on weekends?"}
BIN = {"dash.png": b"\x89PNG fixture", "bare.png": b"\x89PNG fixture"}
OWNER_POSTS = [f"the build is slow again today, number {i} in a row" if i % 3 else f"Shipped a small fix for the export screen {i}"
               for i in range(40)]  # synthetic owner voice: short, no '!', no lists, 0-1 emoji
F = lambda name: {"source_file": f"material/{name}"}
LIFE_OK = "spilled coffee on my keyboard mid standup ☕"
CASES = [  # (name, expected exit code, rule that must appear or None, [manifests])
    ("pass life from a note", 0, None, [dict(B, id="c1", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])]),
    ("pass with no owner card (tone limits)", 0, None, [dict(B, id="c1g", persona="generic", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])]),
    ("block: no source", 2, "PC-SOURCE", [dict(B, id="c2", type="life", source="", **F("life.md"), posts=["a slow morning 🌙"])]),
    ("block: placeholder source", 2, "PC-SOURCE", [dict(B, id="c3", type="life", source="[a relatable moment]", **F("life.md"), posts=["a slow morning 🌙"])]),
    ("block: no source_file", 2, "PC-SOURCE-FILE", [dict(B, id="c4", type="life", source=S_LIFE, posts=[LIFE_OK])]),
    ("block: source_file outside material/", 2, "PC-SOURCE-FILE", [dict(B, id="c5", type="life", source=S_LIFE, source_file="threads.json", posts=[LIFE_OK])]),
    ("block: persona card not found", 2, "PC-INPUT", [dict(B, id="c6", persona="reference:nobody", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])]),
    ("block: missing voice", 2, "PC-VOICE-INPUT", [dict({k: v for k, v in B.items() if k != "voice"}, id="c6v", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])]),
    ("block: unknown voice", 2, "PC-VOICE-INPUT", [dict(B, id="c6u", voice="hype-bro", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])]),
    ("block: a tone with no rules for the language", 2, "PC-VOICE-INPUT", [dict(B, id="c6l", voice="quiet-builder", lang="vi", type="struggle",
        source=MAT["vi.md"], **F("vi.md"), posts=["vẫn còn 3 lỗi xuất bài chưa sửa"])]),
    ("pass a VI struggle in dev-receipt", 0, None, [dict(B, id="c6d", voice="dev-receipt", lang="vi", persona=None, type="struggle",
        source=MAT["vi.md"], **F("vi.md"), posts=["vẫn còn 3 lỗi xuất bài chưa sửa, mai sửa tiếp nhé 🥲"])]),
    ("fail dev-receipt with the wrong pronoun", 1, "TONE-PRONOUN", [dict(B, id="c6p", voice="dev-receipt", lang="vi", persona=None, type="struggle",
        source=MAT["vi.md"], **F("vi.md"), posts=["tui vẫn còn 3 lỗi xuất bài chưa sửa 🥲"])]),
    ("fail a promo tone on a struggle post", 1, "PC-VOICE-TYPE", [dict(B, id="c6g", voice="genz-discovery", lang="vi", persona=None, type="struggle",
        source=MAT["vi.md"], **F("vi.md"), posts=["vẫn còn 3 lỗi xuất bài chưa sửa 🥲"])]),
    ("pass proof with the material's number", 0, None, [dict(B, id="c7", type="proof", source=S_PROOF, **F("proof.md"), posts=["12 people finished the 7-day streak this week"])]),
    ("fail proof with an inflated number", 1, "PC-GROUND-NUM", [dict(B, id="c8", type="proof", source=S_PROOF, **F("proof.md"), posts=["120 people finished the 7-day streak this week"])]),
    ("fail a summary that inflates the material", 1, "PC-GROUND-SRC", [dict(B, id="c9", type="proof", **F("proof.md"),
        source="dashboard screenshot 2026-11-25: 120 people finished the 7-day streak", posts=["120 people finished the 7-day streak this week"])]),
    ("fail post written around the material", 1, "PC-GROUND-WORD", [dict(B, id="c10", type="life", source=S_LIFE, **F("life.md"), posts=["some mornings are just slow and soft 🌙"])]),
    ("fail life that names the product", 1, "PC-TYPE-PRODUCT", [dict(B, id="c11", type="life", source=S_LIFE, **F("life.md"), posts=["spilled coffee on my keyboard, Exampleapp saw it all"])]),
    ("fail struggle with a CTA", 1, "PC-TYPE-CTA", [dict(B, id="c12", type="struggle", source=MAT["review.md"], **F("review.md"),
        posts=["App Review rejected build 1.3 over the login screen, try it before they pull it"])]),
    ("block: community with no user in the source", 2, "PC-TYPE-SOURCE", [dict(B, id="c13", type="community", source=MAT["thanks.md"], **F("thanks.md"), posts=["thank you all 💛"])]),
    ("pass community from a user's dm", 0, None, [dict(B, id="c14", type="community", source=MAT["dm.md"], **F("dm.md"), posts=["a user told me the streak got them back to running 💛"])]),
    ("fail T1 trigger with no number in line 1", 1, "PC-TRIGGER", [dict(B, id="c15", type="proof", trigger="T1", source=S_PROOF, **F("proof.md"),
        posts=["people keep finishing the streak\n12 of them this week"])]),
    ("fail a list the owner never writes", 1, "PC-PERSONA-RARE", [dict(B, id="c16", type="struggle", source=MAT["review.md"], **F("review.md"),
        posts=["App Review rejected build 1.3\n1. login screen\n2. login screen again"])]),
    ("pass screenshot proof with an owner sidecar", 0, None, [dict(B, id="c17", type="proof", **F("dash.png"), media={"kind": "screenshot"}, source=S_PROOF,
        posts=["12 people finished the 7-day streak this week"])]),
    ("fail screenshot proof with a number and no sidecar", 1, "PC-GROUND-NUM", [dict(B, id="c18", type="proof", **F("bare.png"), media={"kind": "screenshot"}, source=S_PROOF,
        posts=["12 people finished the 7-day streak this week"])]),
    ("fail house rules: em dash, hashtag, link in post 1", 1, "THREADS-HASHTAG", [dict(B, id="c19", type="life", source=S_LIFE, **F("life.md"),
        posts=["spilled coffee on my keyboard — #coffeelife example.app"])]),
    ("fail an AI-tone phrase", 1, "AI-TONE-01", [dict(B, id="c20", type="struggle", source=MAT["review.md"], **F("review.md"),
        posts=["App Review rejected build 1.3 over the login screen. Excited to share the fix soon"])]),
    ("fail two posts that open the same way", 1, "PC-OPENER", [
        dict(B, id="c21a", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK]),
        dict(B, id="c21b", type="proof", source=S_PROOF, **F("proof.md"), posts=["spilled coffee on? no. 12 people finished the 7-day streak"])]),
]

def self_test():
    import shutil, tempfile
    tmp = Path(tempfile.mkdtemp(prefix="post-check-")); bad = 0
    try:
        (tmp / "material").mkdir(); (tmp / "personas").mkdir()
        for k, v in MAT.items(): (tmp / "material" / k).write_text(v + "\n", encoding="utf-8")
        for k, v in BIN.items(): (tmp / "material" / k).write_bytes(v)
        (tmp / "threads.json").write_text(json.dumps(CFG), encoding="utf-8")
        card = G.P.card_from(OWNER_POSTS, "owner", "en", "owner", "owner")
        (tmp / "personas" / "owner.json").write_text(json.dumps(card), encoding="utf-8")
        G.configure(tmp, tmp / "material")
        for k in sorted(list(MAT) + list(BIN)):  # the owner logs each file
            G.ledger_append({"file": k, "sha256": G.file_sha(tmp / "material" / k), "kind": "note", "date": "2026-11-26"})
        nv = G.num_values
        for got, want in [(nv("1.234"), {1.234, 1234.0}), (nv("12k"), {12000.0}), (nv("$7.99"), {7.99}), (nv("2am"), {2.0}),
                          (nv("v2"), set()), (nv("12,000"), {12000.0})]:
            if got != want: print(f"BAD num_values {got} != {want}"); bad += 1
        print("ok  number parsing" if not bad else "BAD number parsing")
        for name, want, rule, ms in CASES:
            res, code = run(ms, CFG, [])
            rules = " ".join(e for r in res for e in r["errors"])
            ok = code == want and (rule is None or rule in rules)
            print(f"{'ok ' if ok else 'BAD'} {name}: {[r['verdict'] for r in res]}" + ("" if ok else f"  {[r['errors'] for r in res]}"))
            bad += not ok
        life = dict(B, id="h1", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])
        d0 = dt.date.fromisoformat(B["date"])
        for ago, want in ((40, 0), (10, 1)):
            hist = [{"id": f"old{ago}", "date": d0 - dt.timedelta(days=ago), "g": set(), "opener": G.opener(LIFE_OK)}]
            res, code = run([life], CFG, hist)
            ok = code == want and (want == 0 or "PC-OPENER" in " ".join(res[0]["errors"]))
            print(f"{'ok ' if ok else 'BAD'} opener in history {ago} days ago: {res[0]['verdict']}"); bad += not ok
        res, _ = run([dict(B, id="g", persona=None, type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])], CFG, [])
        ok = any("PC-PERSONA-RARE: NOT_RUN" in c for c in res[0]["not_run"]) and any("TONE-MOVES" in c for c in res[0]["not_run"])
        print(f"{'ok ' if ok else 'BAD'} no owner card: tone limits, habit checks and moves NOT_RUN"); bad += not ok
        cfg = {"tones": {"plain": dict(CFG["tones"]["plain"], exclaim_max=0)}, "banned_patterns": [["\\bgame on\\b", "house ban"]]}
        bc = {"banned_patterns": [["spill", "word ban"]], "banned_sets": {"claims": [["cures", "claim", "X-CLAIM"]]},
              "products": {"a": {"banned_sets": ["claims"]}, "b": {}}}
        ok = (G.ban_errors("it cures spills", bc, "a") == ["X-CLAIM: 'cures' (claim)"]
              and G.ban_errors("it cures a spill", bc, "b") == ["THREADS-BAN: 'spill' (word ban)"])
        print(f"{'ok ' if ok else 'BAD'} project bans: word-bounded, per-product sets, own rule IDs"); bad += not ok
        ok = (G.ban_errors("a catalog of apps", {"banned_patterns": [["cat|dog", "pets"]]}, None) == []
              and G.ban_errors("風邪が治る薬", {"banned_patterns": [["治る", "claim"]]}, None) == ["THREADS-BAN: '治る' (claim)"]
              and any(e.startswith("AI-TONE-JA") for e in G.lexicon_errors("これは画期的なアプリです"))
              and any(e.startswith("AI-TONE-JA") for e in G.lexicon_errors("No.1アプリ")))
        print(f"{'ok ' if ok else 'BAD'} bans: an alternation is bounded whole; Japanese text is never blocked by a word edge"); bad += not ok
        ok = (any("最強" in e for e in G.lexicon_errors("iOS最強アプリ")) and G.ban_errors("procures it", {"banned_patterns": [["(cures|heals)", "c"]]}, None) == []
              and G.mentions("exampleappは便利です", ["Exampleapp"]) == ["Exampleapp"] and G.mentions("メモ帳を作りました", ["メモ帳"]) == ["メモ帳"]
              and not any(e.startswith("PC-DISCLOSE") for e in G.lexicon_errors("mọi người chỉnh lại màu giúp mình")))
        print(f"{'ok ' if ok else 'BAD'} word edges: Latin next to Japanese, product names before particles, (group) patterns, VI chỉ vs chỉnh"); bad += not ok
        res, code = run([dict(B, id="v", type="life", source=S_LIFE, **F("life.md"), posts=["game on, spilled coffee on my keyboard!"])], cfg, [])
        errs = " ".join(res[0]["errors"]); ok = code == 1 and "TONE-PUNCT" in errs and "THREADS-BAN" in errs
        print(f"{'ok ' if ok else 'BAD'} project tone limits and bans apply"); bad += not ok
        # the same note in three tones: each passes its own tone and fails another, with the rule named
        three = {"cozy-maker": "spilled coffee on my keyboard mid standup ☕",
                 "quiet-builder": "Spilled coffee on the keyboard during standup. Nobody on the call said a word.",
                 "lowercase-storyteller": "just spilled coffee all over my keyboard during my standup call. everyone saw!"}
        for written, text in three.items():
            row = {}
            for tone in three:
                r, c = run([dict(B, id=f"{written}>{tone}", voice=tone, persona=None, type="life", source=S_LIFE, **F("life.md"), posts=[text])], {}, [])
                row[tone] = (c, [e.split(":")[0] for e in r[0]["errors"]])
            ok = row[written][0] == 0 and any(c == 1 and any(x.startswith("TONE-") for x in e) for t, (c, e) in row.items() if t != written)
            print(f"{'ok ' if ok else 'BAD'} written as {written}: " + ", ".join(f"{t} {'PASS' if c == 0 else '/'.join(sorted(set(e))) or c}" for t, (c, e) in row.items()))
            bad += not ok
        prod = {"products": {"exampleapp": {"name": "Exampleapp", "voices": ["cozy-maker", "quiet-builder"], "by_type": {"proof": "quiet-builder"}}}}
        cases = [("a tone the product doesn't use", dict(B, voice="lowercase-storyteller", posts=[three["lowercase-storyteller"]], type="life", source=S_LIFE, **F("life.md")), 1),
                 ("a tone pinned for proof posts", dict(B, voice="cozy-maker", posts=["12 people finished the 7-day streak this week 🐈"], type="proof", source=S_PROOF, **F("proof.md")), 1),
                 ("the product's primary tone", dict(B, voice="cozy-maker", posts=[three["cozy-maker"]], type="life", source=S_LIFE, **F("life.md")), 0)]
        for name, m, want in cases:
            r, c = run([dict(m, id="p", product="exampleapp", persona=None)], prod, [])
            ok = c == want and (want == 0 or any("PC-VOICE-PRODUCT" in e for e in r[0]["errors"]))
            print(f"{'ok ' if ok else 'BAD'} product map, {name}: {r[0]['verdict']}"); bad += not ok
        mix = [dict(B, id=f"m{i}", product="exampleapp", voice=v, persona=None, type="life", source=S_LIFE, **F("life.md"), posts=[t])
               for i, (v, t) in enumerate(three.items())]
        prod3 = {"products": {"exampleapp": {"name": "Exampleapp", "voices": list(three)}}}
        r, c = run(mix, prod3, [])
        ok = c == 1 and all(any("PC-VOICE-MIX" in e for e in x["errors"]) for x in r)
        print(f"{'ok ' if ok else 'BAD'} three tones on one product in a batch: {[x['verdict'] for x in r]}"); bad += not ok
        # ledger: an unlogged file, an edited file, and an edited ledger all BLOCK
        life = dict(B, id="L", type="life", source=S_LIFE, **F("life.md"), posts=[LIFE_OK])
        (tmp / "material" / "agent.md").write_text(S_LIFE + "\n", encoding="utf-8")
        for name, m, setup, undo in [
            ("a file nobody logged", dict(life, source_file="material/agent.md"), None, None),
            ("a logged file edited later", life, lambda: (tmp / "material" / "life.md").write_text(S_LIFE + " twice\n", encoding="utf-8"),
             lambda: (tmp / "material" / "life.md").write_text(S_LIFE + "\n", encoding="utf-8")),
            ("an edited ledger entry", life, lambda: (tmp / "material" / "ledger.jsonl").write_text(
                (tmp / "material" / "ledger.jsonl").read_text().replace('"date": "2026-11-26"', '"date": "2026-11-01"', 1)), None)]:
            if setup: setup()
            r, c = run([m], CFG, [])
            ok = c == 2 and "PC-SOURCE-FILE" in " ".join(r[0]["errors"])
            print(f"{'ok ' if ok else 'BAD'} ledger blocks {name}: {r[0]['verdict']}" + ("" if ok else f" {r[0]['errors']}")); bad += not ok
            if undo: undo()
        lines = (tmp / "material" / "ledger.jsonl").read_text().replace('"date": "2026-11-01"', '"date": "2026-11-26"', 1)
        (tmp / "material" / "ledger.jsonl").write_text(lines)
        # replies
        R = {"date": "2026-11-28", "lang": "en", "voice": "plain", "product_terms": ["Exampleapp"]}
        PARENT = "Third rejection from App Review this month, this time for the login screen. Anyone else?"
        rcases = [
            ("a reply that engages the parent", 0, None, dict(R, id="r1", target="stranger", parent=PARENT, text="login screen rejections got me twice, a demo account fixed it")),
            ("an uninvited plug", 1, "REPLY-PLUG", dict(R, id="r2", target="stranger", parent=PARENT, text="rough one, Exampleapp never got rejected for login")),
            ("an invited plug that leads with the product", 1, "REPLY-ENGAGE-FIRST", dict(R, id="r3", target="stranger", invited=True, parent=PARENT, text="Exampleapp, and the login screen passed")),
            ("a reply that ignores the parent", 1, "REPLY-PARENT", dict(R, id="r4", target="stranger", parent=PARENT, text="spent the whole weekend repainting the hallway in a new colour")),
            ("a link under a stranger's post", 1, "REPLY-LINK", dict(R, id="r5", target="stranger", parent=PARENT, text="login screen rejections are the worst, see example.app/guide")),
            ("a number with no material", 1, "REPLY-GROUND", dict(R, id="r6", target="stranger", parent=PARENT, text="login screen got me 4 times before it passed")),
            ("a number from the material", 0, None, dict(R, id="r7", target="stranger", parent=PARENT, source_file="material/proof.md", text="login screen hell. still, 12 people finished my 7-day streak this week")),
            ("a parent's own number", 0, None, dict(R, id="r8", target="stranger", parent="12 rejections in a row, I'm done", text="12 rejections is brutal, what did they flag")),
        ]
        for name, want, rule, r in rcases:
            res, code = run_replies([r], CFG, [])
            ok = code == want and (rule is None or rule in " ".join(res[0]["errors"]))
            print(f"{'ok ' if ok else 'BAD'} reply: {name}: {res[0]['verdict']}" + ("" if ok else f" {res[0]['errors']}")); bad += not ok
        same = "login screen rejections got me twice, a demo account fixed it"
        res, code = run_replies([dict(rcases[0][3], id="d1"), dict(rcases[0][3], id="d2", parent="App Review flagged my login screen again", text=same + "!")], CFG, [])
        ok = code == 1 and "REPLY-DUP" in " ".join(res[1]["errors"])
        print(f"{'ok ' if ok else 'BAD'} reply: the same reply pasted twice: {[x['verdict'] for x in res]}"); bad += not ok
        # ask posts (an owner-logged question) and attached images (assets.json rows, captions)
        S_ASK = "ask 2026-11-26: how do you keep a habit going on weekends?"
        A = dict(B, persona="generic", type="community", source=S_ASK, **F("ask.md"))  # the fixture owner never asks; use tone limits
        for name, want, text in [("ask post", 0, "how do you all keep a habit going on weekends?"),
                                 ("ask post telling an event", 1, "yesterday a user said weekends are hard. how do you keep a habit going?"),
                                 ("ask post quoting someone", 1, '"weekends kill it" they said. how do you keep a habit going on weekends?'),
                                 ("ask post with two questions", 1, "how do you keep a habit going on weekends? holidays?")]:
            r, c = run([dict(A, id="ask", posts=[text])], CFG, [])
            ok = c == want and (want == 0 or any(e.startswith("PC-ASK-NOCLAIM") for e in r[0]["errors"]))
            print(f"{'ok ' if ok else 'BAD'} {name}: {r[0]['verdict']}" + ("" if ok else f" {r[0]['errors']}")); bad += not ok
        (tmp / "assets").mkdir(); shot = tmp / "assets" / "stats.png"; shot.write_bytes(b"\x89PNG stats screen")
        row = {"id": "S1", "path": "assets/stats.png", "kind": "screenshot", "capture": "real", "rights": "owned", "lang": "en",
               "shows": "the stats screen showing a 9-day streak", "proof": "P1", "sha256": G.file_sha(shot)}
        (tmp / "assets.json").write_text(json.dumps({"assets": [row]}), encoding="utf-8")
        MED = {"kind": "screenshot", "file": "assets/stats.png", "asset": "S1", "recipe": "screenshot-plate"}
        C0 = dict(B, type="craft", source=S_PROOF, **F("proof.md"))
        bc = dict(CFG, banned_patterns=[["\\bcures?\\b", "claim", "X-CLAIM"]])
        for name, want, rule, m in [
            ("a number the attached image shows", 0, None, dict(C0, posts=["moved my 9-day streak onto the stats screen"], media=dict(MED, caption="the stats screen, after the move"))),
            ("the same number with no image", 1, "PC-GROUND-NUM", dict(C0, posts=["moved my 9-day streak onto the stats screen"])),
            ("a caption with a number nobody gave", 1, "MEDIA-CAPTION", dict(C0, posts=["moved the streak onto the stats screen"], media=dict(MED, caption="40 people finished it"))),
            ("a caption with an em dash", 1, "MEDIA-CAPTION", dict(C0, posts=["moved the streak onto the stats screen"], media=dict(MED, caption="the stats screen — after"))),
            ("a caption with emoji", 1, "MEDIA-CAPTION", dict(C0, posts=["moved the streak onto the stats screen"], media=dict(MED, caption="the stats screen 🔥"))),
            ("a caption over 70 characters", 1, "MEDIA-CAPTION", dict(C0, posts=["moved the streak onto the stats screen"], media=dict(MED, caption="the stats screen " * 5))),
            ("a caption a project ban catches", 1, "MEDIA-CAPTION", dict(C0, posts=["moved the streak onto the stats screen"], media=dict(MED, caption="the streak that cures slumps"))),
            ("an image whose file changed", 1, "MEDIA-ASSET", dict(C0, posts=["moved the streak onto the stats screen"], media=dict(MED, asset="S1", caption="the stats screen"), _change=True)),
        ]:
            if m.pop("_change", False): shot.write_bytes(b"\x89PNG other screen")
            r, c = run([dict(m, id="img")], bc, [])
            shot.write_bytes(b"\x89PNG stats screen")
            ok = c == want and (rule is None or any(e.startswith(rule) for e in r[0]["errors"]))
            print(f"{'ok ' if ok else 'BAD'} image: {name}: {r[0]['verdict']}" + ("" if ok else f" {r[0]['errors']}")); bad += not ok
        r, c = run([dict(C0, id="nomedia", posts=["moved the streak onto the stats screen"])], CFG, [])
        ok = c == 0 and any(x.startswith("MEDIA: NOT_RUN") for x in r[0]["not_run"])
        print(f"{'ok ' if ok else 'BAD'} image: a craft post with no media step prints MEDIA: NOT_RUN"); bad += not ok
        a = json.dumps(run([c[3][0] for c in CASES], CFG, [])[0], ensure_ascii=False)
        b = json.dumps(run([c[3][0] for c in CASES], CFG, [])[0], ensure_ascii=False)
        print("ok  deterministic re-run" if a == b else "BAD deterministic re-run"); bad += a != b
    finally:
        G.configure(); shutil.rmtree(tmp, ignore_errors=True)
    print("post_check self-test", "ok" if not bad else "FAILED"); return 1 if bad else 0

def load_manifests(files):
    ms = []
    for f in files:
        d = json.loads(Path(f).read_text(encoding="utf-8")); ms.extend(d if isinstance(d, list) else [d])
    return ms

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--project", help="project folder (material/, personas/, threads.json); default: current folder")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("post"); p.add_argument("files", nargs="+"); p.add_argument("--history"); p.add_argument("--json", action="store_true")
    r = sub.add_parser("reply"); r.add_argument("files", nargs="+"); r.add_argument("--history")
    w = sub.add_parser("week"); w.add_argument("files", nargs="+"); w.add_argument("--history"); w.add_argument("--replies"); w.add_argument("--plan-out")
    a = ap.parse_args()
    if a.self_test: sys.exit(self_test())
    if not a.cmd: ap.print_help(); sys.exit(2)
    G.configure(a.project)
    cfg = load_project(G.PROJECT)
    try: ms, hist = load_manifests(a.files), load_history(a.history)
    except (OSError, json.JSONDecodeError, ValueError) as e: print(f"BLOCKED  INPUT  {e}"); sys.exit(2)
    if a.cmd == "post":
        res, code = run(ms, cfg, hist)
        print(json.dumps(res, ensure_ascii=False, indent=1)) if a.json else print_results(res)
        sys.exit(code)
    if a.cmd == "reply":
        res, code = run_replies(ms, cfg, hist); print_results(res); sys.exit(code)
    untyped = [m.get("id") for m in ms if "type" not in m]
    if untyped: print(f"BLOCKED  every draft needs a 'type': {untyped}"); sys.exit(2)
    replies = json.loads(Path(a.replies).read_text(encoding="utf-8")) if a.replies else []
    sys.exit(cmd_week(ms, cfg, hist, replies, a.plan_out))

if __name__ == "__main__":
    main()
