#!/usr/bin/env python3
"""
post_gates.py - gates that keep a typed Threads post true to its material, its type and its voice card.

Library used by post_check.py (and by project lints that add their own voice rules). Nothing
here writes or rewrites text; no model calls; same input -> same verdict.

Gates (rule IDs):
  PC-INPUT        unknown type/trigger, persona card missing                       -> BLOCKED
  PC-SOURCE       source empty, a placeholder, or lacks a material word + date      -> BLOCKED (regex shared with feed_check.py)
  PC-SOURCE-FILE  source_file missing, outside material/, or not found              -> BLOCKED
                  Grounding reads that file, so a summary in 'source' can't carry a number the material doesn't have.
                  An image grounds its numbers in an owner-written sidecar (same name, .txt or .md); without one,
                  any number in the post FAILs.
  PC-TYPE-SOURCE  a community post whose source names no user/message/review        -> BLOCKED
  PC-GROUND-SRC   a number in the 'source' summary that is not in the file            -> FAIL
  PC-GROUND-NUM   a number in the post that is not in the material                   -> FAIL
  PC-GROUND-WORD  the post shares no content word or number with the material        -> FAIL
  PC-TYPE-*       product / link / CTA / digit / length / format rules per type      -> FAIL
  PC-PERSONA-*    over the card's ceiling (chars p90 x1.4, lines p90 +1, emoji p90 +1; house max wins),
                  or a feature the card never shows in 30+ posts                     -> FAIL (NOT_RUN if card < 30 posts;
                  the generic card has limits only, so its habit checks are NOT_RUN)
  PC-TRIGGER      the chosen trigger's line-1 shape is missing                       -> FAIL (T4 is NOT_RUN: judged)
Batch gates (batch_check):
  PC-OPENER       the same first three words as another post in the batch or in history within 30 days -> FAIL
  PC-PERSONA-RATE 5+ posts on one card whose lowercase-start / end-period / '!' rate drifts > 35 points -> FAIL

Tone gates (tone_errors; rules from tones.json, narrowed by the project's threads.json):
  TONE-PUNCT / CAPS / EMOJI / CASE / PRONOUN / ADDRESS / SLANG / PALETTE                 -> FAIL
  TONE-MOVES      the tone's writer moves                                               -> NOT_RUN (judged)
  PC-VOICE-MIX    more than 2 tones for one product in a batch                          -> FAIL

Project layout (configure(project_dir), default: the current directory):
  <project>/material/   the owner's material (or THREADS_MATERIAL=/path). Agents never edit what is there.
  <project>/personas/   voice cards: owner.json, plus any reference cards the project keeps privately.

What this cannot do: prove a moment happened, or that the owner wrote the material file.
"""
import hashlib, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import persona_card as P  # noqa: E402
try:
    import feed_check as FC  # one source regex for posts and week plans
except ImportError:
    FC = None

TYPES = json.loads((HERE / "post_types.json").read_text(encoding="utf-8"))
TONES = json.loads((HERE / "tones.json").read_text(encoding="utf-8"))["tones"]
_F = json.loads((HERE / "formats.json").read_text(encoding="utf-8"))
FORMATS, MEDIA_KINDS = _F["formats"], _F["media_kinds"]
LEXICON = {k: v for k, v in json.loads((HERE / "lexicon.json").read_text(encoding="utf-8")).items() if not k.startswith("_") and k != "version"}
ITEM_RE = re.compile(r"^\s*\d+[.)]\s")
TEXT_EXT = {".md", ".txt", ".json", ".csv", ".eml", ""}

def configure(project=None, material=None):
    """Point the gates at a project. material defaults to THREADS_MATERIAL, then <project>/material."""
    global PROJECT, PDIR, MATERIAL, BASE_DIR
    PROJECT = Path(project or os.getcwd()).resolve()
    PDIR = PROJECT / "personas"
    MATERIAL = Path(material or os.environ.get("THREADS_MATERIAL") or PROJECT / "material").resolve()
    BASE_DIR = MATERIAL.parent      # relative source_file paths ("material/<file>") resolve here

configure()
GROUP = {t: g for g, ts in TYPES["groups"].items() for t in ts}
NUM_RE = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)*)(\s?[kKmM](?![^\W\d_]))?")  # "2am" -> 2, "12k" -> 12000, "5kg" -> 5, "v2" skipped
LINK_RE = P.LINK_RE
HANDLE_RE = re.compile(r"(?<![\w.])@[\w.]+")
WORD_RE = re.compile(r"[^\W\d_]+", re.U)
STOP = set("""the and for with that this from have has had was were are but not you your our out all just get got its it's
into over then than they them their there what when will would about after again been being some more most very can could
day today week month year note photo screenshot message email chat number dashboard video recording voice call review decision owner
của là và có không được này cho một những với rồi nha nhé thì mà cũng đã đang sẽ các như khi lại hơn làm hôm nay mình tui""".split())
RARE = 0.0           # a feature the person never used in 30+ posts is one they don't use (1 use in 37 still fired on real posts)
# Per-post ceilings sit above the card's p90 on purpose: p90 itself fails 1 real post in 10 by construction.
# Calibrated with a back-test on real posts (it lives with the project's research data, not in this skill) so a held-out real post passes its own card about 9 times in 10.
LEN_X, LINES_PLUS, EMOJI_PLUS = 1.4, 1, 1

def ceilings(card, voice_emoji_max=None):
    if card.get("limits"): c = dict(card["limits"])  # the generic card: house limits, nothing measured
    else:
        pp = card["per_post"]
        c = {"chars": max(int(pp["chars"]["p90"] * LEN_X), 60), "lines": pp["lines"]["p90"] + LINES_PLUS,
             "emoji": max(pp["emoji"]["p90"], 1) + EMOJI_PLUS}
    if voice_emoji_max is not None: c["emoji"] = min(c["emoji"], voice_emoji_max)  # house voice wins
    return c
RATE_DRIFT = 0.35

def num_values(text):
    vals = set()
    for m in NUM_RE.finditer(text):
        raw, suf = m.group(1), (m.group(2) or "").strip().lower()
        s = raw.replace(",", "")
        # 1.234 used as a thousands separator (VN/DE) when there are exactly 3 digits after the dot
        candidates = {s}
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", raw): candidates.add(raw.replace(".", ""))
        for c in candidates:
            try: v = float(c)
            except ValueError: continue
            v *= {"k": 1e3, "m": 1e6}.get(suf, 1)
            vals.add(round(v, 4))
    return vals

def post_numbers(posts, fmt):
    out = []
    for i, p in enumerate(posts):
        body = HANDLE_RE.sub(" ", LINK_RE.sub(" ", p))
        body = re.sub(r"^\s*\d+[.)]\s", " ", body, flags=re.M)        # list markers
        if fmt == "F1" and i == 0: body = re.sub(r"^\s*\d+", " ", body)  # "3 small apps" counts the list
        for m in NUM_RE.finditer(body):
            out.append((m.group(0).strip(), num_values(m.group(0))))
    return out

CJK_CHARS = "\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\uff66-\uff9f"
CJK = re.compile(f"[{CJK_CHARS}]+")
EDGE = f"[^\\W{CJK_CHARS}]"   # a word character that marks a word edge: Japanese and Chinese have no spaces, so they never do

def edge_wrap(core, first, last):
    """core with word edges on each side whose own character is not Japanese/Chinese: 'spill' never fires inside
    'spilled', while '最強' still fires in 'iOS最強アプリ' and 'No.1' in 'No.1アプリ'."""
    left = f"(?<!{EDGE})" if first and not CJK.match(first) else ""
    right = f"(?!{EDGE})" if last and not CJK.match(last) else ""
    return f"{left}(?:{core}){right}"

def literal_re(s): return edge_wrap(re.escape(s), s[:1], s[-1:])

def content_tokens(text):
    t = HANDLE_RE.sub(" ", LINK_RE.sub(" ", text.lower()))
    out = {w for w in WORD_RE.findall(CJK.sub(" ", t)) if len(w) >= 3 and w not in STOP}
    for run in CJK.findall(t):  # Japanese has no spaces: use character pairs
        out |= {run[i:i + 2] for i in range(len(run) - 1)}
    return out

def product_terms(m, products=None, extra=()):
    """Names the product goes by: the manifest's product_terms, the project's, and products[product].name if given."""
    terms = list(m.get("product_terms") or []) + list(extra)
    prod = (products or {}).get(m.get("product") or "", {})
    if isinstance(prod, dict) and prod.get("name"): terms.append(prod["name"])
    return sorted({t for t in terms if t})

def mentions(text, terms):
    return [t for t in terms if re.search(literal_re(t.lower()), text.lower())]

def load_card(ref):
    if not ref: return None, "missing 'persona' (use 'owner', 'generic', 'reference:<name>' or a card path)"
    if ref == "generic": return P.GENERIC, None
    if ref.startswith("reference:"): f = PDIR / f"{ref.split(':', 1)[1].lstrip('@')}.json"
    elif ref.endswith(".json"): f = Path(ref) if Path(ref).is_absolute() else PROJECT / ref
    else: f = PDIR / f"{ref}.json"
    if not f.exists(): return None, f"persona card not found: {f}"
    return json.loads(f.read_text(encoding="utf-8")), None

def source_weak(s):
    if FC is None: return "cannot import feed_check.py (source rules owner) from " + str(HERE)
    s = s or ""
    if FC.EMPTY_SOURCE.search(s) or not FC.SOURCE_KIND.search(s) or not FC.SOURCE_DATE.search(s):
        return "needs a material word (note, photo, screenshot, message, review, dashboard, decision...) and a YYYY-MM-DD date, written by the owner"
    return None

def type_errors(typ, posts, terms, lang, media_kind=None, fmt_key=None):
    """PC-TYPE-* rules for one post. Shared by check() and a project's back-test."""
    T = TYPES["types"][typ]; E = []; full = "\n".join(posts)
    err = lambda r, x: E.append(f"{r}: {x}")
    hit = mentions(full, terms)
    if T["product_mention"] == "forbidden" and hit: err("PC-TYPE-PRODUCT", f"a {typ} post never names the product ({hit[0]})")
    if T["product_mention"] == "required" and terms and not hit: err("PC-TYPE-PRODUCT", f"a pitch names the product ({terms})")
    links = [i for i, p in enumerate(posts, 1) if LINK_RE.search(p)]
    if T["link"] == "forbidden" and links: err("PC-TYPE-LINK", f"a {typ} post carries no link (post {links[0]})")
    if T["link"] == "post2_only" and 1 in links: err("PC-TYPE-LINK", "link only in post 2")
    if T["cta"] == "forbidden":
        for pat in TYPES["cta_patterns"].get(lang.split("+")[0], []) + TYPES["cta_patterns"]["en"]:
            mm = re.search(pat, full, re.I)
            if mm: err("PC-TYPE-CTA", f"'{mm.group(0)}': a {typ} post asks for nothing"); break
    if T.get("digit_required") and not re.search(r"\d", LINK_RE.sub("", full)) and media_kind != "screenshot":
        err("PC-TYPE-DIGIT", "a proof post shows a real number (or a screenshot)")
    if len(posts[0]) > T["chars_max"]: err("PC-TYPE-LEN", f"post 1 is {len(posts[0])} chars; a {typ} post stays under {T['chars_max']}")
    allowed = T["formats"]
    if fmt_key not in allowed and not (fmt_key and fmt_key.split("/")[0] in allowed):
        err("PC-TYPE-FORMAT", f"{fmt_key} is not a format for {typ} (allowed: {['none' if x is None else x for x in allowed]})")
    return E

def persona_errors(posts, card, fmt_key=None, voice_emoji_max=None):
    """PC-PERSONA-* per-post rules. The format spec owns shape when a format is set. Returns (errors, NOT_RUN notes)."""
    E = []; err = lambda r, x: E.append(f"{r}: {x}")
    rates = card.get("rates") or {}
    notes = [] if card.get("rates") else [f"PC-PERSONA-RARE: NOT_RUN ({card['source']} has no measured habits; build an owner card)"]
    if not card.get("gates_active"):
        return [], [f"PC-PERSONA: NOT_RUN (card has {card['n_posts']} posts; needs {P.MIN_POSTS})"]
    cap = ceilings(card, voice_emoji_max)
    for i, p in enumerate(posts, 1):
        f = P.post_features(p, card.get("acronyms", ()))
        if not fmt_key:
            if f["chars"] > cap["chars"]: err("PC-PERSONA-LEN", f"post {i} is {f['chars']} chars; this voice tops out near {cap['chars']}")
            if f["lines"] > cap["lines"]: err("PC-PERSONA-LINES", f"post {i} has {f['lines']} lines; this voice tops out at {cap['lines']}")
        if f["emoji"] > cap["emoji"]: err("PC-PERSONA-EMOJI", f"post {i} has {f['emoji']} emoji; max {cap['emoji']} for this voice (house voice wins)")
        for k, label in (("exclaim", "'!'"), ("question", "'?'"), ("allcaps", "an ALLCAPS word"), ("list", "a list")):
            if fmt_key and k == "list": continue
            if rates.get(k) is not None and rates[k] <= RARE and f[k]:
                err("PC-PERSONA-RARE", f"post {i} uses {label}; this voice does in {rates[k]:.0%} of posts")
    return E, notes

# ---------------------------------------------------------------- material ledger
# material/ledger.jsonl: one line per file the owner logged (writer.py material add|adopt), hash-chained.
# The gate reads only logged, unchanged files. This makes tampering visible; it cannot stop an agent with a
# shell from logging a file itself, so the writer step forbids running material add/adopt and approve.
LEDGER_NAME = "ledger.jsonl"

def file_sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def _entry_hash(e):
    return hashlib.sha256(json.dumps({k: v for k, v in e.items() if k != "hash"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def ledger_read():
    """(entries, None) or (None, reason). Verifies the whole chain."""
    f = MATERIAL / LEDGER_NAME
    if not f.exists(): return None, "no material/ledger.jsonl: the owner logs material with 'writer.py material add' (or 'adopt')"
    rows, prev = [], ""
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip(): continue
        try: e = json.loads(line)
        except json.JSONDecodeError: return None, f"material/ledger.jsonl line {i} is not JSON"
        if e.get("prev") != prev or e.get("hash") != _entry_hash(e):
            return None, f"material/ledger.jsonl entry {i} was edited or reordered (hash chain broken); the owner checks it and runs 'writer.py material verify'"
        prev = e["hash"]; rows.append(e)
    return rows, None

def ledger_append(entry):
    rows, why = ledger_read()
    if rows is None and (MATERIAL / LEDGER_NAME).exists(): raise SystemExit(f"BLOCKED  {why}")
    rows = rows or []
    e = dict(entry, n=len(rows) + 1, prev=rows[-1]["hash"] if rows else "")
    e["hash"] = _entry_hash(e)
    with (MATERIAL / LEDGER_NAME).open("a", encoding="utf-8") as fh: fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    return e

def ledger_entry(path):
    """(entry, None) when the file is logged and unchanged; (None, reason) otherwise."""
    rows, why = ledger_read()
    if rows is None: return None, why
    rel = Path(path).resolve().relative_to(MATERIAL.resolve()).as_posix()
    hits = [e for e in rows if e.get("file") == rel]
    if not hits: return None, f"material/{rel} is not in the ledger: only the owner logs material ('writer.py material add')"
    if hits[-1].get("retired"): return None, f"material/{rel} was retired by the owner ({hits[-1].get('reason', 'no reason')}); use its new version"
    if hits[-1]["sha256"] != file_sha(path): return None, f"material/{rel} changed after the owner logged it"
    return hits[-1], None

def read_material(sf):
    """(text, None) for a logged text file under material/; (None, None) for a logged image there; (None, reason) to BLOCK."""
    if not sf: return None, "missing. Point source_file at the owner's file in material/ (the owner logs it with 'writer.py material add')"
    p = Path(sf); p = (p if p.is_absolute() else BASE_DIR / p).resolve()
    if MATERIAL.resolve() not in p.parents: return None, f"'{sf}' is not under material/"
    if p.name == LEDGER_NAME: return None, "the ledger is not material"
    if not p.is_file(): return None, f"'{sf}' not found"
    _, why = ledger_entry(p)
    if why: return None, why
    if p.suffix.lower() not in TEXT_EXT:  # a screenshot or photo: the owner states its numbers in a sidecar
        side = next((q for q in (p.with_suffix(".txt"), p.with_suffix(".md")) if q.is_file()), None)
        if not side: return None, None
        _, why = ledger_entry(side)
        if why: return None, f"sidecar: {why}"
        return side.read_text(encoding="utf-8", errors="replace"), None
    return p.read_text(encoding="utf-8", errors="replace"), None

def asset_shows(aid):
    """(shows, None) for a usable assets.json row; (None, why) otherwise. The manifest's own copy is never trusted."""
    import media as MD
    rows, why = MD.load(PROJECT)
    if rows is None: return None, why
    row = next((r for r in rows if r.get("id") == aid), None)
    if not row: return None, f"asset {aid} is not in assets.json"
    probs = MD.row_problems(row, PROJECT)
    if probs: return None, f"asset {aid}: {'; '.join(probs)}"
    return row["shows"], None

# ---------------------------------------------------------------- tones (who is speaking)
TONE_KEYS = {"self_marker", "feature_bullet", "emoji_position", "palette", "emoji_max", "emoji_min", "exclaim_max", "question_max", "allcaps_words_max", "address", "address_banned",
             "pronoun_first", "pronoun_first_banned", "teencode_banned"}

def resolve_tone(name, overrides=None):
    """The catalog tone, narrowed or extended by the project's threads.json "tones": {name: {...}}.
    A project may also define a tone of its own there (it then needs languages, case and limits)."""
    base = TONES.get(name); extra = (overrides or {}).get(name)
    if base is None and extra is None: return None
    t = json.loads(json.dumps(base or {}))
    for k, v in (extra or {}).items():
        if k in ("emoji_max", "emoji_min") : t.setdefault("limits", {})[k] = v
        elif k == "limits": t.setdefault("limits", {}).update(v)
        else: t[k] = v
    return t

def tone_card(name, t):
    """Per-post ceilings from the tone when the owner has no measured card. Rates are unknown: habit checks NOT_RUN."""
    L = t["limits"]
    return {"id": f"tone:{name}", "kind": "tone", "source": f"tone {name}", "lang": "+".join(t["languages"]), "n_posts": None,
            "gates_active": True, "limits": {"chars": L["chars"], "lines": L["lines"], "emoji": L["emoji_max"]}, "rates": None}

TOKEN_RE = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?", re.U)
def _has(phrase, text):
    return re.search(literal_re(phrase.lower()), text) is not None

def tone_errors(posts, t, name, lang, caps_exempt=(), fmt_key=None):
    """TONE-* rules for one manifest. Returns (errors, NOT_RUN notes)."""
    E = []; err = lambda r, x: E.append(f"{r}: {x}")
    L = t["limits"]; full = "\n".join(posts)
    exempt = {w.upper() for w in caps_exempt} | P.ACRONYMS
    for i, p in enumerate(posts, 1):
        body = HANDLE_RE.sub(" ", LINK_RE.sub(" ", p))
        ex = p.count("!") + p.count("！"); q = p.count("?") + p.count("？"); el = len(re.findall(r"\.\.\.|…", p))
        if ex > t["exclaim_max"]: err("TONE-PUNCT", f"post {i} has {ex} '!' ({name} allows {t['exclaim_max']})")
        if q > t["question_max"]: err("TONE-PUNCT", f"post {i} has {q} '?' ({name} allows {t['question_max']})")
        if el > t.get("ellipsis_max", 0): err("TONE-PUNCT", f"post {i} has {el} ellipsis ({name} allows {t.get('ellipsis_max', 0)})")
        caps = [w for w in re.findall(r"[A-Za-zÀ-ỹĐđ]{3,}", body) if w.isupper() and w.upper() not in exempt]
        if len(caps) > t.get("allcaps_words_max", 0): err("TONE-CAPS", f"post {i} ALLCAPS {caps[:3]} ({name} allows {t.get('allcaps_words_max', 0)})")
        pal = t.get("palette")
        if pal:
            ok = {e.replace("\ufe0f", "") for e in pal}
            voice_lines = "\n".join(l for l in p.split("\n") if not ITEM_RE.match(l))  # list items describe other people's apps
            off = [e for e in P.EMOJI_RE.findall(voice_lines) if e.replace("\ufe0f", "") not in ok]
            if off: err("TONE-PALETTE", f"post {i} emoji {off[0]} is not in the project's {name} palette")
    n1 = len(P.EMOJI_RE.findall(posts[0]))
    emin = L.get("emoji_min", 0) if fmt_key else 0  # a texture post may carry no emoji; a format post opens with the tone's minimum
    if not emin <= n1 <= L["emoji_max"]:
        err("TONE-EMOJI", f"post 1 has {n1} emoji; {name} uses {emin}-{L['emoji_max']}")
    first = next((c for c in posts[0] if c.isalpha()), "")
    if first and P.LATIN.match(first):
        if t.get("case") == "lower" and first.isupper() and not _proper_start(posts[0], caps_exempt):
            err("TONE-CASE", f"{name} writes in lowercase; post 1 starts with '{first}'")
        lead = next((c for c in posts[0] if c.isalnum()), "")
        if t.get("case") == "sentence" and first.islower() and not lead.isdigit():  # "12 people ..." is sentence case
            err("TONE-CASE", f"{name} writes sentence case; post 1 starts lowercase")
    low = HANDLE_RE.sub(" ", LINK_RE.sub(" ", full.lower()))
    for a in t.get("address_banned", {}).get(lang, []):
        if _has(a, low): err("TONE-ADDRESS", f"'{a}' is not how {name} talks to readers")
    scrub = low
    for a in t.get("address", {}).get(lang, []): scrub = re.sub(literal_re(a), " ", scrub)
    toks = set(TOKEN_RE.findall(scrub))
    for pr in t.get("pronoun_first_banned", {}).get(lang, []):
        if (" " in pr and _has(pr, scrub)) or (" " not in pr and pr in toks):
            err("TONE-PRONOUN", f"'{pr}' breaks {name} (uses {t.get('pronoun_first', {}).get(lang)})")
    used = [pr for pr in t.get("pronoun_first", {}).get(lang, []) if pr in toks]
    if lang == "vi" and len(used) > 1: err("TONE-PRONOUN", f"mixes first-person pronouns {used}; pick one")
    for w in t.get("teencode_banned", []):
        if _has(w, low): err("TONE-SLANG", f"'{w}' is banned for {name}")
    C = [f"TONE-MOVES {name}: NOT_RUN (judged: {'; '.join(t.get('moves', []))})"]
    if t.get("gate_separates") is False:
        C.append(f"TONE-FIT {name}: NOT_RUN (these rules don't tell {name} apart from other tones on real posts; judge the voice)")
    return E, C

def format_types(f, sub=None):
    """Post types that may carry this format, in post_types.json order (the same rule PC-TYPE-FORMAT applies)."""
    key = f"{f}/{sub}" if sub else f
    return [t for t, T in TYPES["types"].items() if key in T["formats"] or f in T["formats"]]

def format_spec(m):
    """(format spec, subtype spec or None, error). A manifest with no 'format' is a texture post: (None, None, None)."""
    fid = m.get("format")
    if not fid: return None, None, None
    F = FORMATS.get(fid)
    if not F: return None, None, f"FMT-INPUT: unknown format {fid!r} (formats: {list(FORMATS)})"
    if "subtypes" in F:
        sub = F["subtypes"].get(m.get("subtype") or "")
        if not sub: return None, None, f"FMT-INPUT: {fid} needs a subtype in {list(F['subtypes'])}"
        return F, sub, None
    return F, None, None

def format_errors(m, posts, t, name, lang):
    """FMT-* rules: the format's mechanics (formats.json) with the tone's markers. (errors, NOT_RUN notes)."""
    F, sub, why = format_spec(m)
    if why: return [why], []
    if F is None: return [], []
    E = []; err = lambda r, x: E.append(f"{r}: {x}")
    fid = m["format"]; label = fid + (f"/{m['subtype']}" if sub else "")
    if name not in F["voices"]: err("FMT-TONE", f"{fid} is specified for {F['voices']}, not {name}")
    lo, hi = (F["posts"], F["posts"]) if isinstance(F["posts"], int) else F["posts"]
    if not lo <= len(posts) <= hi: err("FMT-POSTS", f"{label} needs {lo}-{hi} posts, got {len(posts)}")
    p1, p2 = sub or F.get("post1", {}), F.get("post2", {})
    def shape(p, spec, where):
        if "chars" in spec:
            a, b = spec["chars"][lang] if isinstance(spec["chars"], dict) else spec["chars"]
            if not a <= len(p) <= b: err("FMT-SHAPE", f"{where} is {len(p)} chars; {label} wants {a}-{b}")
        if "lines" in spec:
            a, b = spec["lines"]; n = len([l for l in p.split("\n") if l.strip()])
            if not a <= n <= b: err("FMT-SHAPE", f"{where} has {n} lines; {label} wants {a}-{b}")
    shape(posts[0], p1, "post 1")
    if len(posts) > 1 and p2: shape(posts[1], p2, "post 2")
    topic_rule = (sub or {}).get("topic", F.get("topic"))
    if topic_rule == "required" and not m.get("topic"): err("FMT-TOPIC", f"{label} needs a native Topic")
    exq = p1.get("question_exact")
    if exq is not None and posts[0].count("?") + posts[0].count("？") != exq: err("FMT-STRUCT", f"post 1 must have exactly {exq} question mark")
    if t.get("emoji_position") == "end" and P.EMOJI_RE.search(posts[0]) and not P.EMOJI_RE.search(posts[0].rstrip()[-3:]):
        err("TONE-EMOJI", f"{name} puts post 1's emoji at the end")
    sm = (t.get("self_marker") or {})
    if "must_match" in p1:
        pat = p1["must_match"].get(lang) if isinstance(p1["must_match"], dict) else p1["must_match"]
        if pat and not re.search(pat, posts[0]): err("FMT-STRUCT", f"post 1 must match /{pat}/")
    if p1.get("must_match_digit") and not re.search(r"\d", posts[0]): err("FMT-STRUCT", "post 1 needs a real number")
    if p1.get("must_contain_self_marker"):
        mk = sm.get(lang)
        if not mk: return E + [f"FMT-INPUT: {name} has no self_marker for '{lang}'; the project sets it under threads.json tones"], []
        if mk not in posts[0]: err("FMT-STRUCT", f"post 1 must carry the self-marker '{mk}'")
    if "feature_bullets" in p1:
        fb = t.get("feature_bullet") or "+ "
        n = sum(1 for l in posts[0].split("\n") if l.strip().startswith(fb.strip()) and l.strip())
        a, b = p1["feature_bullets"]
        if not a <= n <= b: err("FMT-STRUCT", f"post 1 needs {a}-{b} feature lines starting '{fb}', got {n}")
    if len(posts) > 1 and "numbered_items" in p2:
        items = [l for l in posts[1].split("\n") if ITEM_RE.match(l)]
        a, b = p2["numbered_items"]
        if not a <= len(items) <= b: err("FMT-STRUCT", f"post 2 needs {a}-{b} numbered items, got {len(items)}")
        elif F.get("list_size_options") and len(items) - 1 not in F["list_size_options"]:
            err("FMT-STRUCT", f"{label} lists {F['list_size_options']} other apps before the owner's, got {len(items) - 1}")
        nums = [int(re.match(r"^\s*(\d+)", l).group(1)) for l in items]
        if nums != list(range(1, len(nums) + 1)): err("FMT-STRUCT", f"post 2 numbering must run 1..n, got {nums}")
        for l in items:
            if len(l) > p2.get("item_chars_max", 999): err("FMT-STRUCT", f"list item over {p2['item_chars_max']} chars: '{l[:40]}…'")
        mk = (sm.get("item") or {}).get(lang)
        if p2.get("last_item_contains_item_marker") and items:
            if not mk: return E + [f"FMT-INPUT: {name} has no self_marker.item for '{lang}'; set it under threads.json tones"], []
            if mk.lower() not in items[-1].lower(): err("FMT-STRUCT", f"the last item must be the owner's and say '{mk}'")
        m1 = re.match(r"^\s*(\d+)", posts[0])
        if m1 and items and int(m1.group(1)) + 1 != len(items): err("FMT-STRUCT", f"post 1 promises {m1.group(1)} + the owner's, post 2 lists {len(items)}")
    if len(posts) > 1 and p2.get("link_required") and not LINK_RE.search(posts[1]): err("FMT-STRUCT", "post 2 must carry the link")
    if (sub or {}).get("post2_price_required") and (len(posts) < 2 or not re.search(r"\d|free|miễn phí|mua 1 lần|one[- ]time|買い切り|無料", posts[1], re.I)):
        err("FMT-STRUCT", "a tour states the price terms in post 2")
    med = m.get("media") or {}
    if med.get("kind") and med["kind"] not in MEDIA_KINDS: err("FMT-MEDIA", f"unknown media.kind {med['kind']!r} (use {MEDIA_KINDS})")
    kinds = (sub or {}).get("media", F.get("media", {}).get("kinds", []))
    req = bool(kinds) if sub else F.get("media", {}).get("required", bool(kinds))
    if req and med.get("kind") not in kinds: err("FMT-MEDIA", f"{label} needs media.kind in {kinds}, got {med.get('kind')}")
    if F.get("media", {}).get("proof_required") and not med.get("proof"): err("FMT-MEDIA", "a receipt states in media.proof which real number the screenshot shows")
    return E, [f"FMT-MEDIA-FILE {label}: NOT_RUN (render_image.py checks the image; other recipes are judged)"] if req else []

def bounded(pat):
    """A pattern with word edges (edge_wrap), so 'cat|dog' or '(cat|dog)' never fires inside 'catalog'. Left as is when it
    carries its own anchor (^, \\b, (?...) or starts with a symbol (e.g. a backreference pattern)."""
    if pat.startswith(("^", "\\b", "(?")): return pat
    first = pat.lstrip("(")[:1]
    if not first.isalnum(): return pat
    return edge_wrap(pat, first, pat.rstrip(")?*+")[-1:])

def project_bans(cfg, product):
    """[(regex, why, rule)] from threads.json: "banned_patterns" for every product, plus the named
    "banned_sets" a product lists (products.<p>.banned_sets, e.g. a claims set). A third element names
    the project's own rule ID; the default is THREADS-BAN."""
    prod = ((cfg.get("products") or {}).get(product or "") or {})
    rows = list(cfg.get("banned_patterns") or [])
    for name in prod.get("banned_sets") or []: rows += (cfg.get("banned_sets") or {}).get(name, [])
    return [(r[0], r[1] if len(r) > 1 else "project ban", r[2] if len(r) > 2 else "THREADS-BAN") for r in rows]

def ban_errors(text, cfg, product):
    E = []
    for pat, why, rule in project_bans(cfg, product):
        mm = re.search(bounded(pat), text, re.I | re.M)
        if mm: E.append(f"{rule}: '{mm.group(0)}' ({why})")
    return E

def lexicon_errors(text):
    """Generic lexicons (lexicon.json): AI-TONE-VI, AI-TONE-JA, THREADS-HYPE, PC-DISCLOSE."""
    E = []
    for rid, pats in LEXICON.items():
        for pat in pats:
            mm = re.search(bounded(pat), text, re.I | re.M)
            if mm: E.append(f"{rid}: '{mm.group(0)}'" + (" claims someone else found the owner's own product" if rid == "PC-DISCLOSE" else ""))
    return E

def _proper_start(text, names):
    w = (TOKEN_RE.findall(text) or [""])[0]
    return w.upper() in P.ACRONYMS or w.lower() in {n.lower() for n in names}

def check(m, posts, fmt_key, products=None, voice_emoji_max=None, extra_terms=(), fallback_card=None):
    """Per-manifest gates. Returns (errors, warnings, checks, blocked)."""
    E, W, C = [], [], []
    err = lambda r, x: E.append(f"{r}: {x}")
    typ = m.get("type")
    if typ not in TYPES["types"]: return [f"PC-INPUT: unknown type '{typ}' (use {list(TYPES['types'])})"], [], [], True
    T = TYPES["types"][typ]
    trig = m.get("trigger")
    if trig and trig not in TYPES["triggers"]: return [f"PC-INPUT: unknown trigger '{trig}' (use {list(TYPES['triggers'])})"], [], [], True
    ref = m.get("persona")
    card, why = (fallback_card, None) if fallback_card and ref in (None, "", "generic") else load_card(ref)
    if not card: return [f"PC-INPUT: {why}"], [], [], True
    src = m.get("source") or ""
    weak = source_weak(src)
    if weak: return [f"PC-SOURCE: {weak}. Do not invent one."], [], [], True
    if T.get("source_must_match") and not re.search(T["source_must_match"], src, re.I):
        return [f"PC-TYPE-SOURCE: a {typ} post needs a source naming the user, message, review or comment it is about"], [], [], True
    ground, why = read_material(m.get("source_file"))
    if why: return [f"PC-SOURCE-FILE: {why}"], [], [], True
    no_side = ground is None
    if no_side:
        # an image with no owner-written sidecar: words may come from the summary, numbers may not
        ground = FC.SOURCE_DATE.sub(" ", src) if FC else src
        stem = Path(m["source_file"]).with_suffix(".txt").name
        if any(v for _, v in post_numbers(posts, (fmt_key or "").split("/")[0])):
            E.append(f"PC-GROUND-NUM: the material is an image with no sidecar; add material/{stem} stating the number in your words")
    else:
        for raw, vals in post_numbers([FC.SOURCE_DATE.sub(" ", src)], None):
            if vals and not (vals & num_values(ground)):
                E.append(f"PC-GROUND-SRC: the source summary says '{raw}', the material file doesn't")
    if card["kind"] == "reference":
        W.append(f"PC-PERSONA-REF: voice borrowed from {card['source']} (mechanics only). Build the owner's card from their own posts for a voice that is theirs.")
    if card["kind"] in ("generic", "tone"):
        W.append(f"PC-PERSONA-{card['kind'].upper()}: limits from {card['source']} only. Build personas/owner.json from 30+ of the owner's posts (persona_card.py build) so the voice is theirs.")

    full = "\n".join(posts); lang = m.get("lang", "en")
    # an attached asset's "shows" line is the owner's words too (assets.json, re-checked here)
    if (m.get("media") or {}).get("asset"):
        shows, why = asset_shows(m["media"]["asset"])
        if why: err("MEDIA-ASSET", why)
        else: ground = f"{ground}\n{shows}"
    if FC is not None and FC.is_ask(src):
        E += [f"PC-ASK-NOCLAIM: {x}" for x in FC.ask_errors(posts, lang, ground)]
    # ---- grounding
    sv = num_values(ground)
    for raw, vals in ([] if no_side else post_numbers(posts, (fmt_key or "").split("/")[0])):
        if vals and not (vals & sv): err("PC-GROUND-NUM", f"'{raw}' is not in the material. Numbers come from the owner's material only")
    shared = content_tokens(full) & content_tokens(ground)
    if not shared and not (num_values(full) & sv):
        err("PC-GROUND-WORD", "the post shares no word or number with its source; write from the source, not around it")

    E += type_errors(typ, posts, product_terms(m, products, extra_terms), lang, (m.get("media") or {}).get("kind"), fmt_key)
    pe, pc = persona_errors(posts, card, fmt_key, voice_emoji_max)
    E += pe; C += pc

    # ---- trigger (line 1 shape)
    if trig:
        chk = TYPES["triggers"][trig]["check"]; l1 = posts[0].split("\n")[0]
        if chk is None: C.append(f"PC-TRIGGER {trig}: NOT_RUN (judged, not checkable)")
        elif chk == "line1_digit" and not re.search(r"\d", l1): err("PC-TRIGGER", f"{trig} needs a real number in line 1")
        elif chk == "line1_person" and not re.search(r"(?i)\b(i|i'm|i've|my|we|our|mình|tui|tôi|em|tớ)\b|私|わたし|僕|@\w", l1):
            err("PC-TRIGGER", f"{trig} needs a someone in line 1: a first-person word (I, my, we, mình, tui) or an @handle. Names aren't detected")
        elif chk == "line1_address" and not re.search(r"(?i)\b(you|look|watch|see|mọi người|mn|xem|nè)\b|見て", l1):
            err("PC-TRIGGER", f"{trig} invites the reader in line 1 (look/watch/you)")
        elif chk == "media_and_short" and (not (m.get("media") or {}).get("kind") or len(posts[0]) > 60):
            err("PC-TRIGGER", f"{trig} leads with media and keeps post 1 under 60 chars")
        elif chk == "line1_complete" and (len(l1) > 140 or re.search(r"[:…,]\s*$|\.\.\.\s*$", l1)):
            err("PC-TRIGGER", f"{trig}: line 1 must stand alone (under 140 chars, not ending on ':' ',' or '…')")
    return E, W, C, False

def opener(text):
    words = re.findall(r"[^\W_]+", text.lower())
    return " ".join(words[:3]) if len(words) >= 3 else None

def batch_check(manifests, history_openers, window_days=30):
    """Batch gates over typed manifests. history_openers: [(id, opener, date)]. Returns {manifest id: [errors]}."""
    import datetime as dt
    out = {}
    typed = [m for m in manifests if m.get("type") and m.get("posts")]
    seen = {}
    for m in typed:
        o = opener(m["posts"][0])
        if not o: continue
        try: day = dt.date.fromisoformat(m.get("date", ""))
        except ValueError: day = None
        clash = seen.get(o) or next((h for h, ho, hd in history_openers
                                     if ho == o and h != m["id"] and (day is None or hd is None or abs((day - hd).days) <= window_days)), None)
        if clash: out.setdefault(m["id"], []).append(f"PC-OPENER: post 1 opens like '{clash}' ('{o}'); vary how posts start")
        seen.setdefault(o, m["id"])
    by = {}
    for m in typed: by.setdefault(m.get("persona"), []).append(m)
    for ref, ms in by.items():
        if len(ms) < 5: continue
        card, _ = load_card(ref)
        if not card or not card.get("gates_active") or not card.get("rates"): continue
        F = [P.post_features(m["posts"][0], card.get("acronyms", ())) for m in ms]
        for k in ("starts_lowercase", "ends_period", "exclaim"):
            vals = [f[k] for f in F if f[k] is not None]
            if not vals or card["rates"].get(k) is None: continue
            r = sum(vals) / len(vals)
            if abs(r - card["rates"][k]) > RATE_DRIFT:
                for m in ms: out.setdefault(m["id"], []).append(
                    f"PC-PERSONA-RATE: {k} in {r:.0%} of this batch vs {card['rates'][k]:.0%} for the voice; mix it as the person does")
                break
    # PC-VOICE-MIX: one account sounds like one person. A product gets at most 2 tones in a batch
    # (a primary, plus a second speaker such as a mascot or a narrow post type).
    tones_by = {}
    for m in typed: tones_by.setdefault(m.get("product") or "", {}).setdefault(m.get("voice"), []).append(m["id"])
    for prod, vs in tones_by.items():
        vs = {v: ids for v, ids in vs.items() if v}
        if len(vs) > 2:
            for ids in vs.values():
                for i in ids: out.setdefault(i, []).append(
                    f"PC-VOICE-MIX: {len(vs)} tones for {prod or 'one account'} in one batch ({sorted(vs)}); keep a primary and at most one more")
    return out
