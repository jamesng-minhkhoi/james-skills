#!/usr/bin/env python3
"""
media.py - the owner's asset library (assets.json) and the converter that builds it from another manifest.

The media step (writer.py media) attaches one image to a post: the post's own material when it is the
owner's image, else a row from assets.json, else it prints a capture checklist. This module decides
which rows are usable and which fits; it never edits a file, never generates an image, and never
guesses a language or a right. The rules are in ../references/media.md.

assets.json (project file, written by the owner; the converter writes a draft of it):
  {"assets": [{"id", "path" (project-relative), "kind": screenshot|photo|video,
               "capture": real|mock|generated, "rights": owned|licensed|permission|stock,
               "lang": "<code>" | "none" (no words in it), "shows": "<what it shows, in the owner's words>",
               "proof": "<proof row id>" | null, "sha256", "tags": [...], "label": "<the old manifest's name>"}]}
  Any field "UNKNOWN" -> the row is skipped until the owner fills it.

Usage (paths are relative to the project folder; run there or pass --project):
  python3 media.py convert --manifest <their manifest.json> --map <map.json> [--merge assets.json] [--out assets.draft.json]
  python3 media.py verify                        every row: usable, or why not
  python3 media.py --self-test
Exit: 0 ok, 1 self-test failure or unusable rows on verify, 2 bad input.
"""
import argparse, hashlib, json, re, shutil, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNKNOWN = "UNKNOWN"
KINDS = {"screenshot", "photo", "video"}
CAPTURES = {"real", "mock", "generated"}
RIGHTS = {"owned", "licensed", "permission", "stock"}
OWNER_FIELDS = ("lang", "rights", "shows")   # facts only the owner states: the converter never fills them
FIELDS = ("id", "path", "kind", "capture", "rights", "lang", "shows", "proof", "sha256")
POLICY = json.loads((HERE / "post_types.json").read_text(encoding="utf-8"))["media_policy"]
FORMAT_KIND = {"image": {"screenshot", "photo"}, "photos": {"photo", "screenshot"}, "screenshot": {"screenshot"}, "video": {"video"}}
REUSE_DAYS = 14
WORD = re.compile(r"[^\W\d_]{2,}", re.U)   # 2+: most Vietnamese syllables are two letters
STOP = set("the and for with on in to of is it at my we our this that an as be by or from are was your you".split()
           + "và của là có cho với một các những này đó thì mình trong trên đã được khi vì không rất lại nữa cũng như".split())
NO_SHA = {None, "", "0" * 64}

def sha_file(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load(project):
    """(rows, None); ([], None) when there is no assets.json; (None, why) when it can't be read."""
    f = Path(project) / "assets.json"
    if not f.exists(): return [], None
    try: d = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e: return None, f"assets.json is not JSON ({e})"
    rows = d.get("assets") if isinstance(d, dict) else None
    if not isinstance(rows, list): return None, 'assets.json needs {"assets": [rows]}'
    return rows, None

def row_problems(row, project):
    """Why this row can't be post media at all ([] = usable)."""
    out = []
    gaps = [k for k in FIELDS if k not in row or row.get(k) == UNKNOWN]
    if gaps: out.append(f"{', '.join(gaps)} UNKNOWN (the owner fills them in assets.json)")
    if row.get("capture") == "mock": out.append("a design mock, never post media")
    if row.get("capture") == "generated": out.append("AI-generated, never post media")
    for k, allowed in (("kind", KINDS), ("capture", CAPTURES), ("rights", RIGHTS)):
        if row.get(k) not in (UNKNOWN, None) and row.get(k) not in allowed: out.append(f"{k} {row.get(k)!r} is not one of {sorted(allowed)}")
    if not str(row.get("shows") or "").strip(): out.append("shows is empty: say what the image shows")
    p = Path(project) / str(row.get("path") or "")
    if not row.get("path") or not p.is_file(): out.append(f"file {row.get('path')} not found")
    elif row.get("sha256") in NO_SHA:
        out.append(f"sha256 not written yet: the owner runs `shasum -a 256 {row.get('path')}` and puts the hash in the row")
    elif row.get("sha256") != UNKNOWN and sha_file(p) != row["sha256"]:
        out.append("the file changed since the row was written (the owner checks it and updates sha256 and shows)")
    return out

def kinds_for(typ, fmt_kinds=None, ask=False):
    if fmt_kinds is not None: return set().union(*[FORMAT_KIND.get(k, {k}) for k in fmt_kinds]) if fmt_kinds else set()
    return set((POLICY.get(typ) or {}).get("kinds", []))

def fit_problems(row, typ, lang, cfg=None, product=None, fmt_kinds=None, ask=False):
    """Why a usable row doesn't fit this post ([] = fits)."""
    pol = POLICY.get(typ) or {}; out = []
    kinds = kinds_for(typ, fmt_kinds, ask)
    if row.get("kind") not in kinds: out.append(f"a {row.get('kind')} doesn't go on a {typ} post (takes {'/'.join(sorted(kinds)) or 'no media'})")
    if row.get("rights") == "stock" and not pol.get("stock"): out.append(f"a stock photo never goes on a {typ} post: it would pass for the account's own life")
    langs = [lang.split("+")[0]] + list((product or {}).get("media_langs") or [])
    if row.get("lang") not in langs + ["none"]: out.append(f"its words are {row.get('lang')}, the post is {lang} (the owner may list {row.get('lang')} in the product's media_langs)")
    if pol.get("proof") and not row.get("proof"): out.append(f"a {typ} post needs an asset with a proof row")
    return out

def words(text): return {w.lower() for w in WORD.findall(text or "")} - STOP

def choose(rows, m, ground, project, cfg, recent=()):
    """(row, skipped) - the fitting row that best matches the post's material; skipped = [(id, why)].
    Ranked by words shared between the row's shows/tags and the material, then by id hash: never by file order."""
    prod = ((cfg or {}).get("products") or {}).get(m.get("product") or "") or {}
    want = words(ground) | words(re.sub(r"\b20\d\d-\d\d-\d\d\b", " ", m.get("source") or "")) | words(m.get("topic"))
    days = (cfg or {}).get("media", {}).get("reuse_days", REUSE_DAYS)
    used = {r.get("sha256"): r.get("id") for r in rows if r.get("id") in recent and r.get("sha256") not in NO_SHA | {UNKNOWN}}
    fits, skipped = [], []
    for r in rows:
        why = row_problems(r, project) or fit_problems(r, m["type"], m.get("lang", "en"), cfg, prod, m.get("_fmt_kinds"), m.get("_ask"))
        if not why and r.get("id") in recent: why = [f"already used inside {days} days"]
        elif not why and r.get("sha256") in used: why = [f"the same file as {used[r['sha256']]}, used inside {days} days"]
        have = words(r.get("shows")) | words(" ".join(r.get("tags") or []))
        if not why and not (want & have): why = ["shares no word with the material: it would be an unrelated image"]
        if why: skipped.append((r.get("id"), "; ".join(why))); continue
        fits.append((-len(want & have), hashlib.sha256(f"{r['id']}|{m.get('id')}".encode()).hexdigest(), r))
    return (sorted(fits, key=lambda x: x[:2])[0][2] if fits else None), skipped

def capture_list(m, fmt_kinds=None, skipped=()):
    """What the owner captures when no asset fits."""
    kinds = sorted(kinds_for(m["type"], fmt_kinds, m.get("_ask")))
    own = "your own " if not (POLICY.get(m["type"]) or {}).get("stock") else ""
    out = [f"a {' or '.join(kinds)} ({own}capture; no mocks, no AI images) that shows: {m.get('source') or m['type']}",
           f"save it under assets/ and add its row to assets.json (lang, rights, shows, proof, sha256), or log it as material"]
    if (POLICY.get(m["type"]) or {}).get("proof"): out.append("it needs a proof row: the screen must show a shipped, verified feature")
    out += [f"skipped {i}: {why}" for i, why in skipped]
    return out

def recent_assets(drafts_dir, history_path, day, days, exclude_id=None):
    """Asset ids attached to other drafts or approved posts within `days` of `day` (YYYY-MM-DD)."""
    import datetime as dt
    d0, out = dt.date.fromisoformat(day), set()
    recs = []
    for f in sorted(Path(drafts_dir).glob("*.json")) if Path(drafts_dir).exists() else []:
        if f.name.endswith(".candidates.json"): continue
        try: recs.append(json.loads(f.read_text(encoding="utf-8")))
        except json.JSONDecodeError: pass
    if history_path and Path(history_path).exists():
        recs += [json.loads(l) for l in Path(history_path).read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in recs:
        if not isinstance(r, dict) or r.get("id") == exclude_id or not r.get("date"): continue
        a = (r.get("media") or {}).get("asset") or r.get("asset")
        if a and abs((dt.date.fromisoformat(r["date"][:10]) - d0).days) <= days: out.add(a)
    return out

# ---------------------------------------------------------------- converter
def _get(row, spec):
    if isinstance(spec, str): return row.get(spec, UNKNOWN)
    if "const" in spec: return spec["const"]
    v = row.get(spec.get("from"), UNKNOWN)
    if "values" in spec: return spec["values"].get(v, UNKNOWN) if isinstance(v, str) else UNKNOWN
    return v

def convert(manifest, mapping, project, merge=None):
    """Another manifest -> an assets.json draft. Returns (doc, notes). A note starting BLOCKED means nothing usable was written."""
    notes = []
    fields = mapping.get("fields") or {}
    bad = [k for k in OWNER_FIELDS if k in fields]
    if bad: return {"assets": []}, [f"BLOCKED: the map sets {', '.join(bad)}. Only the owner states those, per row in assets.json"]
    rows = manifest if mapping.get("rows") in (None, "") else manifest.get(mapping["rows"])
    if not isinstance(rows, list): return {"assets": []}, [f"BLOCKED: the manifest has no list at {mapping.get('rows')!r}"]
    base = Path(mapping.get("base") or ".")
    skip = tuple(mapping.get("skip_paths") or ())
    old = {r.get("id"): r for r in ((merge or {}).get("assets") or [])}
    out, seen = [], {}
    for src in rows:
        r = {k: UNKNOWN for k in FIELDS}
        for k, spec in fields.items():
            v = _get(src, spec)
            r[k] = v
        if r["path"] not in (UNKNOWN, None, ""):
            if any(str(r["path"]).startswith(x) for x in skip): notes.append(f"{r['id']}: {r['path']} skipped (skip_paths)"); continue
            r["path"] = (base / str(r["path"])).as_posix()
            f = Path(project) / r["path"]
            r["sha256"] = sha_file(f) if f.is_file() else UNKNOWN
            if not f.is_file(): notes.append(f"{r['id']}: file {r['path']} not found")
        for k in ("lang", "rights", "shows"): r[k] = UNKNOWN
        o = old.get(r["id"])
        if o:
            if o.get("sha256") == r["sha256"] and r["sha256"] != UNKNOWN:
                for k in OWNER_FIELDS + ("proof", "capture", "kind"):
                    if o.get(k) not in (None, UNKNOWN) or (k == "proof" and k in o): r[k] = o[k]
            elif r["sha256"] != UNKNOWN:
                for k in ("lang", "rights"): r[k] = o.get(k, UNKNOWN)
                notes.append(f"{r['id']}: the file changed since the owner's row: shows reset to UNKNOWN, look at it again")
        if r["sha256"] != UNKNOWN:
            if r["sha256"] in seen: notes.append(f"{seen[r['sha256']]} and {r['id']} are the same file: keep one row, or the media step may post it twice")
            seen.setdefault(r["sha256"], r["id"])
        out.append(r)
    gaps = sum(any(r.get(k) == UNKNOWN for k in FIELDS) for r in out)
    notes.append(f"{len(out)} rows, {gaps} with UNKNOWN fields: the media step skips those until the owner fills lang, rights and shows")
    return {"_doc": "Draft from media.py convert. The owner opens each file, fills lang, rights and shows, removes mocks they don't need, "
                    "and saves this as assets.json. Rows with UNKNOWN are skipped.", "assets": out}, notes

def cmd_verify(project):
    rows, why = load(project)
    if rows is None: print(f"BLOCKED  {why}"); return 2
    if not rows: print("media: NOT_RUN (no assets.json)"); return 2
    bad = 0
    for r in rows:
        p = row_problems(r, project); bad += bool(p)
        print(f"{'usable ' if not p else 'skipped'}  {r.get('id')}  {r.get('kind')}  {r.get('path')}" + (f"  ({'; '.join(p)})" if p else ""))
    print(f"assets: {len(rows) - bad} usable, {bad} skipped"); return 1 if bad else 0

def _png(path, colour=(40, 90, 160)):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG fixture " + bytes(colour))

def self_test():
    bad = 0
    def ok(cond, name, extra=""):
        nonlocal bad; print(f"{'ok ' if cond else 'BAD'} {name}" + ("" if cond else f"  {extra}")); bad += not cond
    tmp = Path(tempfile.mkdtemp(prefix="media-"))
    try:
        base = tmp / "assets" / "capture"
        for p, c in (("screens/home-01.png", (1, 2, 3)), ("screens/home-02.png", (1, 2, 3)), ("screens/stats-01.png", (9, 9, 9)),
                     ("design-references/mock-01.png", (5, 5, 5))):
            _png(base / p, c)
        manifest = {"generated_at": "2026-11-20", "assets": [
            {"id": "HOM-01", "name": "home top", "screenshot_path": "screens/home-01.png", "proof_id": "P1", "capture_status": "device-captured", "repurpose_tags": ["hero"]},
            {"id": "HOM-02", "name": "home bottom", "screenshot_path": "screens/home-02.png", "proof_id": None, "capture_status": "device-captured", "repurpose_tags": []},
            {"id": "STA-01", "name": "stats", "screenshot_path": "screens/stats-01.png", "proof_id": "P2", "capture_status": "device-captured", "repurpose_tags": ["proof"]},
            {"id": "MOC-01", "name": "mock", "screenshot_path": "design-references/mock-01.png", "proof_id": None, "capture_status": "mock", "repurpose_tags": []},
            {"id": "GONE-1", "name": "gone", "screenshot_path": "screens/missing.png", "proof_id": None, "capture_status": "device-captured", "repurpose_tags": []}]}
        mapping = {"rows": "assets", "base": "assets/capture",
                   "fields": {"id": "id", "path": "screenshot_path", "label": "name", "tags": "repurpose_tags", "proof": "proof_id",
                              "kind": {"const": "screenshot"},
                              "capture": {"from": "capture_status", "values": {"device-captured": "real", "mock": "mock"}}}}
        doc, notes = convert(manifest, mapping, tmp)
        rows = {r["id"]: r for r in doc.get("assets", [])}
        ok(set(rows) == {"HOM-01", "HOM-02", "STA-01", "MOC-01", "GONE-1"}, "convert: one row per manifest row", list(rows))
        h = rows.get("HOM-01", {})
        ok(h.get("path") == "assets/capture/screens/home-01.png" and h.get("kind") == "screenshot" and h.get("capture") == "real"
           and h.get("proof") == "P1" and h.get("tags") == ["hero"] and h.get("label") == "home top",
           "convert: mapped fields land, paths become project-relative", h)
        ok(all(rows[i].get(k) == UNKNOWN for i in rows for k in ("lang", "rights", "shows")),
           "convert: lang, rights and shows are always UNKNOWN (never guessed)", [(i, rows[i].get("lang"), rows[i].get("rights")) for i in rows])
        ok(rows.get("HOM-02", {}).get("proof") is None and rows.get("MOC-01", {}).get("capture") == "mock",
           "convert: a null proof stays null (no proof row); a mock stays a mock")
        ok(h.get("sha256") == hashlib.sha256((base / "screens/home-01.png").read_bytes()).hexdigest()
           and rows.get("GONE-1", {}).get("sha256") == UNKNOWN, "convert: sha256 from the file; a missing file is UNKNOWN")
        ok(any("HOM-01" in n and "HOM-02" in n for n in notes), "convert: two rows with the same bytes are reported", notes)
        _, notes2 = convert(manifest, dict(mapping, fields=dict(mapping["fields"], rights={"const": "owned"})), tmp)
        ok(any(n.startswith("BLOCKED") and "rights" in n for n in notes2), "convert: a map that sets rights/lang/shows is refused", notes2)
        un = dict(mapping, fields=dict(mapping["fields"], capture={"from": "capture_status", "values": {"mock": "mock"}}))
        ok(convert(manifest, un, tmp)[0]["assets"][0].get("capture") == UNKNOWN if convert(manifest, un, tmp)[0].get("assets") else False,
           "convert: an unmapped capture_status is UNKNOWN, not real")
        # the owner completes rows; a re-convert keeps their fields unless the file changed
        filled = json.loads(json.dumps(doc))
        for r in filled.get("assets", []):
            if r["id"] in ("HOM-01", "STA-01"): r.update(lang="en", rights="owned", shows=f"the {r['label']} screen of the app")
        (base / "screens/stats-01.png").write_bytes(b"\x89PNG changed")
        doc3, notes3 = convert(manifest, mapping, tmp, merge=filled)
        r3 = {r["id"]: r for r in doc3.get("assets", [])}
        ok(r3.get("HOM-01", {}).get("shows") == "the home top screen of the app" and r3.get("HOM-01", {}).get("rights") == "owned",
           "convert --merge: the owner's lang/rights/shows survive when the file is unchanged", r3.get("HOM-01"))
        ok(r3.get("STA-01", {}).get("shows") == UNKNOWN and any("STA-01" in n and "changed" in n for n in notes3),
           "convert --merge: a changed file resets shows to UNKNOWN and says so", (r3.get("STA-01"), notes3))
        # usability: UNKNOWN, mocks, generated, stock, language, proof
        (base / "screens/stats-01.png").write_bytes(bytes(b"\x89PNG fixture ") + bytes((9, 9, 9)))
        full = json.loads(json.dumps(filled))
        R = {r["id"]: r for r in full["assets"]}
        ok(row_problems(R["HOM-01"], tmp) == [], "row: a complete real capture is usable", row_problems(R["HOM-01"], tmp))
        ok(any("UNKNOWN" in p for p in row_problems(R["HOM-02"], tmp)), "row: UNKNOWN fields -> skipped until the owner fills them")
        R["MOC-01"].update(lang="en", rights="owned", shows="a design mock")
        ok(any("mock" in p for p in row_problems(R["MOC-01"], tmp)), "row: a design mock is never post media")
        gen = dict(R["HOM-01"], id="GEN-1", capture="generated")
        ok(any("generated" in p for p in row_problems(gen, tmp)), "row: an AI-generated image is never post media")
        ok(any("changed" in p for p in row_problems(dict(R["HOM-01"], sha256="f" * 64), tmp)), "row: a file that changed since the row was written is skipped")
        ok(any("not written yet" in p and "shasum -a 256" in p for p in row_problems(dict(R["HOM-01"], sha256="0" * 64), tmp)),
           "row: a placeholder sha256 says 'not written yet' and names the owner's command, not 'changed'")
        stock = dict(R["HOM-01"], id="STK-1", kind="photo", rights="stock", lang="none", shows="a cup of tea on a sofa arm (stock photo)")
        ok(fit_problems(stock, "life", "vi") and fit_problems(stock, "origin", "vi") and not fit_problems(stock, "opinion", "vi"),
           "fit: a stock photo never goes on a post that implies the account's own life", (fit_problems(stock, "life", "vi"), fit_problems(stock, "opinion", "vi")))
        ok(fit_problems(R["HOM-01"], "craft", "vi") and not fit_problems(R["HOM-01"], "craft", "vi", product={"media_langs": ["vi", "en"]}),
           "fit: an English screen on a vi post only when the product lists en in media_langs")
        ok(not fit_problems(R["HOM-01"], "proof", "en") and fit_problems(dict(R["HOM-01"], proof=None), "proof", "en"),
           "fit: a proof or pitch post needs an asset with a proof row")
        ok(fit_problems(R["HOM-01"], "life", "en"), "fit: a life post takes the owner's photo or video, never an app screenshot")
        ok(fit_problems(R["HOM-01"], "proof", "en", fmt_kinds=["video"]), "fit: a format's media kinds win over the type's")
        m = {"id": "2026-12-02-exampleapp-craft", "date": "2026-12-02", "type": "craft", "lang": "en", "source": "note 2026-11-30: moved the stats screen"}
        R["STA-01"].update(lang="en", rights="owned", shows="the stats screen with the weekly streak chart")
        rows_ok = [R["HOM-01"], R["STA-01"], R["HOM-02"], R["MOC-01"]]
        pick1, skipped = choose(rows_ok, m, "moved the stats screen under the streak chart", tmp, {})
        pick2, _ = choose(list(reversed(rows_ok)), m, "moved the stats screen under the streak chart", tmp, {})
        ok(pick1 and pick1["id"] == "STA-01" and pick2 and pick2["id"] == "STA-01", "choose: the row whose shows/tags match the material, whatever the order",
           (pick1 or {}).get("id"))
        ok({s[0] for s in skipped} >= {"HOM-02", "MOC-01"}, "choose: skipped rows are listed with why", skipped)
        pick3, _ = choose(rows_ok, m, "moved the stats screen under the streak chart", tmp, {}, recent={"STA-01"})
        ok(pick3 and pick3["id"] == "HOM-01", "choose: an asset used inside the reuse window is not picked again", (pick3 or {}).get("id"))
        none, sk = choose([R["HOM-02"], R["MOC-01"]], m, "x", tmp, {})
        cl = capture_list(m, skipped=sk)
        ok(none is None and cl and any("screenshot" in x for x in cl), "capture: no usable asset -> a capture checklist naming the kinds", cl)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("media self-test", "ok" if not bad else "FAILED"); return 1 if bad else 0

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--self-test", action="store_true"); ap.add_argument("--project", default=".")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("convert"); c.add_argument("--manifest", required=True); c.add_argument("--map", required=True)
    c.add_argument("--merge"); c.add_argument("--out", default="assets.draft.json")
    sub.add_parser("verify")
    a = ap.parse_args()
    if a.self_test: sys.exit(self_test())
    project = Path(a.project).resolve()
    if a.cmd == "verify": sys.exit(cmd_verify(project))
    if a.cmd == "convert":
        out = project / a.out
        if out.name == "assets.json": print("BLOCKED  convert never writes assets.json: write a draft, the owner reviews and saves it"); sys.exit(2)
        try:
            man = json.loads(Path(a.manifest).read_text(encoding="utf-8")); mp = json.loads(Path(a.map).read_text(encoding="utf-8"))
            mg = json.loads((project / a.merge).read_text(encoding="utf-8")) if a.merge else None
        except (OSError, json.JSONDecodeError) as e: print(f"BLOCKED  {e}"); sys.exit(2)
        doc, notes = convert(man, mp, project, mg)
        for n in notes: print(n)
        if any(n.startswith("BLOCKED") for n in notes): sys.exit(2)
        out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(f"wrote    {out}"); sys.exit(0)
    ap.print_help(); sys.exit(2)

if __name__ == "__main__":
    main()
