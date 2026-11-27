#!/usr/bin/env python3
"""
render_image.py - deterministic image brief -> post image. Recipe built so far: F1.icon-row.

The image twin of render_copy.py. A brief (written by the owner, by a model, or derived from
an F1 copy brief with --from-copy) names real inputs: icon files, a background plate, and
optional knobs inside fixed bounds. This script draws it. The "handmade" variance (crop offset,
blur, grain, edit badge on/off, label colour) is seeded from sha256(brief id): every brief
looks a little different, and the same brief gives the same bytes on the same Pillow and fonts.

It never edits a screenshot or a number, never generates hands, rooms or people, and never
draws someone else's icon from memory: another app's icon is a file the owner saved from that
app's store page, logged in kit/_others/sources.json. Other formats get a capture checklist.

Usage (paths are relative to the project folder; run there or pass --project):
  python3 render_image.py --from-copy drafts/<f1-copy-brief>.json  # derive + save images/briefs/<id>.json, render
  python3 render_image.py brief.json [--out out.png]               # render a saved image brief
  python3 render_image.py --self-test                              # neutral generated fixtures, rendered twice
Project layout: kit/<product>/icon-1024.png (ours), kit/_others/<slug>.png + sources.json
  {"<slug>": {"source": "<store URL>"}}, kit/_placeholder/ (drafts only), plates/*.jpg|png (own photos).
Needs Pillow (pip install pillow). Without it: BLOCKED, and the self-test reports NOT_RUN.
Exit: 0 ok, 1 self-test mismatch, 2 BLOCKED or NOT_RUN.

Layout (fractions of the canvas, measured from real icon-row posts): canvas 2.29:1, icon step
22.45% W, icon size 36% H, icon top 21% H, label centre 66% H, semibold ~5.5% H, grey edit
badge ~8.7% H on the icon's top-left corner, plate = heavily blurred photo darker toward the
bottom, labels dark on light plates and white with a soft shadow on darker ones.
"""
import argparse, hashlib, json, math, random, sys, unicodedata
from io import BytesIO
from pathlib import Path
try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps
except ImportError:  # only this script needs Pillow; the copy pipeline does not
    Image = None

ROOT = Path.cwd()  # the project folder; main() sets it from --project
W, H = 1600, 700                      # 2.29:1, served at 2x the observed size
FONT_LATIN = "/Library/Fonts/SF-Pro-Text-Semibold.otf"
FONT_CJK = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
FALLBACK_FONT = "/System/Library/Fonts/HelveticaNeue.ttc"

# knob: (min, max) bounds. A brief may pin a knob inside its bounds; otherwise the seed picks it.
KNOBS = {
    "blur": (55, 85),            # plate blur radius px
    "plate_zoom": (1.15, 1.45),  # how far into the photo we crop
    "plate_dx": (-0.12, 0.12),   # crop offset as fraction of plate size
    "plate_dy": (-0.12, 0.12),
    "row_dy": (-0.025, 0.025),   # whole icon row nudged off-centre (real crops are never exact)
    "row_dx": (-0.012, 0.012),
    "vignette": (0.10, 0.22),
    "grain": (2.0, 4.5),
    "badges": (0, 1),            # 1 = edit-mode "-" badges visible (real posts show both)
}
MAX_ICONS = 5
STORE_URL = __import__("re").compile(r"^https://(apps\.apple\.com/\S*/id\d{6,}|play\.google\.com/store/apps/details\?id=[\w.]+)")

class Blocked(Exception):
    pass

def bad(msg):
    raise Blocked(msg)

PALETTES = [  # stand-in plates when plates/ has no photos: warm beige, pink-grey, sage, dusk blue
    ["#E8DED2", "#C9B8A6", "#F2ECE4", "#A99682"],
    ["#9C7F86", "#B79AA0", "#7E6670", "#C8B2B4"],
    ["#D9DED0", "#B7C0A8", "#EEF0E8", "#98A38A"],
    ["#56627A", "#7A86A0", "#3F4A60", "#9AA4BA"],
]
PLATE_EXT = (".jpg", ".jpeg", ".png")

def slug(name):
    s = unicodedata.normalize("NFKD", name.replace("đ", "d").replace("Đ", "D"))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    out = "".join(ch if ch.isalnum() and ch.isascii() else "-" for ch in s)
    while "--" in out: out = out.replace("--", "-")
    return out.strip("-")

def from_copy(copy_path):
    """Copy brief (F1) -> image brief. Fully mechanical: no choices are left to a model."""
    cp = resolve(copy_path)
    if not cp.exists(): bad(f"copy brief not found: {copy_path}")
    c = json.loads(cp.read_text(encoding="utf-8"))
    if c.get("format") != "F1":
        bad(f"format {c.get('format')} has no image recipe built yet (only F1.icon-row); give a capture checklist instead")
    product = c.get("product") or bad("copy brief has no product")
    if not (c.get("slots") or {}).get("items"): bad(f"{copy_path} has no slot values yet: run writer.py pick on it first")
    srcf = ROOT / "kit" / "_others" / "sources.json"
    sources = json.loads(srcf.read_text(encoding="utf-8")) if srcf.exists() else {}
    icons, missing = [], []
    for it in c["slots"]["items"]:
        sl = slug(it["name"]); f = f"kit/_others/{sl}.png"; src = sources.get(sl, {}).get("source")
        if not resolve(f).exists(): missing.append(f"{it['name']}: icon file {f}")
        if not src: missing.append(f"{it['name']}: source for '{sl}' in kit/_others/sources.json")
        ic = {"name": it["name"], "file": f, "source": src}
        if it.get("handle"): ic["handle"] = it["handle"]
        icons.append(ic)
    mine_f = f"kit/{product}/icon-1024.png"
    if not resolve(mine_f).exists(): missing.append(f"{c['slots']['mine']['name']} (ours): icon file {mine_f}")
    icons.append({"name": c["slots"]["mine"]["name"], "file": mine_f, "mine": True})
    if missing: bad("missing inputs, ask the user for them:\n  - " + "\n  - ".join(missing))
    bid = "img-" + c["id"]
    rng = random.Random(seed_of(bid + "|plate"))
    plates = sorted(q for q in (ROOT / "plates").glob("*") if q.suffix.lower() in PLATE_EXT) if (ROOT / "plates").exists() else []
    plate = {"photo": str(rng.choice(plates).relative_to(ROOT))} if plates else {"palette": rng.choice(PALETTES)}
    return {"id": bid, "recipe": "F1.icon-row", "product": product,
            "copy_brief": str(cp.relative_to(ROOT)) if cp.is_relative_to(ROOT) else str(cp),
            "icons": icons, "plate": plate}

def contrast(a, b):
    def lum(c):
        v = [x / 255 for x in c]; v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def seed_of(bid):
    return int(hashlib.sha256(bid.encode("utf-8")).hexdigest(), 16)

def knobs_for(brief):
    rng = random.Random(seed_of(brief["id"] + "|F1.icon-row"))
    out = {}
    for k, (lo, hi) in KNOBS.items():
        v = rng.randint(lo, hi) if isinstance(lo, int) and isinstance(hi, int) else round(rng.uniform(lo, hi), 4)
        pinned = brief.get("knobs", {}).get(k)
        if pinned is not None:
            if not (lo <= pinned <= hi): bad(f"knob {k}={pinned} outside bounds {lo}..{hi}")
            v = pinned
        out[k] = v
    return out, rng

def resolve(p):
    q = Path(p).expanduser()
    return q if q.is_absolute() else (ROOT / q)

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------- plate ----------
def plate_from_photo(path, k):
    im = ImageOps.exif_transpose(Image.open(resolve(path))).convert("RGB")
    z = k["plate_zoom"]
    cw, ch = im.width / z, im.width / z * H / W
    if ch > im.height / z: ch = im.height / z; cw = ch * W / H
    cx = im.width / 2 + k["plate_dx"] * im.width; cy = im.height / 2 + k["plate_dy"] * im.height
    cx = min(max(cx, cw / 2), im.width - cw / 2); cy = min(max(cy, ch / 2), im.height - ch / 2)
    im = im.crop((round(cx - cw / 2), round(cy - ch / 2), round(cx + cw / 2), round(cy + ch / 2))).resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.GaussianBlur(k["blur"]))

def plate_from_palette(colors, k, rng):
    # Stand-in for a blurred photo: large soft blobs of the given colours. A real photo of
    # your own (desk, wallpaper, window) reads more natural; use "photo" when you have one.
    cols = [hexrgb(c) for c in colors]
    im = Image.new("RGB", (W, H), cols[0]); d = ImageDraw.Draw(im)
    for _ in range(9):
        c = cols[rng.randrange(len(cols))]
        r = rng.uniform(0.25, 0.6) * W; x = rng.uniform(-0.1, 1.1) * W; y = rng.uniform(-0.2, 1.2) * H
        d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=c)
    return im.filter(ImageFilter.GaussianBlur(k["blur"] * 1.6))

def vignette(im, strength):
    m = Image.radial_gradient("L").resize((W, int(H * 1.6))).crop((0, int(H * 0.25), W, int(H * 1.25)))
    dark = Image.new("RGB", (W, H), (20, 16, 12))
    return Image.composite(dark, im, m.point(lambda v: int(v * strength)))

# ---------- icon ----------
def squircle_mask(size, n=4.0):
    S = size * 4; m = Image.new("L", (S, S), 0); px = m.load(); a = S / 2
    for y in range(S):
        dy = abs((y + 0.5 - a) / a) ** n
        if dy >= 1: continue
        half = int(a * (1 - dy) ** (1 / n))
        for x in range(int(a - half), int(a + half)): px[x, y] = 255
    return m.resize((size, size), Image.LANCZOS)

def font_for(text, size):
    cjk = any(unicodedata.east_asian_width(ch) in "WF" for ch in text)
    for f in ([FONT_CJK] if cjk else []) + [FONT_LATIN, FALLBACK_FONT]:
        if Path(f).exists(): return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)

def fit_label(draw, text, font, max_w):
    if draw.textlength(text, font=font) <= max_w: return text
    while text and draw.textlength(text + "…", font=font) > max_w: text = text[:-1]
    return text.rstrip() + "…"   # iOS truncates long names the same way

# ---------- render ----------
def validate(b):
    for f in ("id", "recipe", "icons", "plate"):
        if f not in b: bad(f"missing field '{f}'")
    if b["recipe"] != "F1.icon-row": bad(f"recipe {b['recipe']} not built yet (only F1.icon-row)")
    icons = b["icons"]
    if not 2 <= len(icons) <= MAX_ICONS: bad(f"need 2..{MAX_ICONS} icons, got {len(icons)}")
    mine = [i for i, ic in enumerate(icons) if ic.get("mine")]
    if mine != [len(icons) - 1]: bad("exactly one icon must be mine:true, and it must be last")
    for ic in icons:
        if not ic.get("name"): bad("every icon needs a name (the label under it)")
        if not ic.get("file"): bad(f"icon '{ic['name']}' has no file")
        if not resolve(ic["file"]).exists(): bad(f"icon file not found: {ic['file']}")
        if not ic.get("mine"):
            if not ic.get("source"): bad(f"icon '{ic['name']}': say where the icon came from (source)")
            if ic["source"].startswith("PLACEHOLDER") and not ic["file"].startswith("kit/_placeholder/"):
                bad(f"icon '{ic['name']}': PLACEHOLDER source is only allowed for kit/_placeholder/ icons")
            if not STORE_URL.match(ic["source"]) and not ic["source"].startswith("PLACEHOLDER"):
                bad(f"icon '{ic['name']}': source must be the app's store page "
                    "(https://apps.apple.com/.../id<digits> or https://play.google.com/store/apps/details?id=...)")
    cb = b.get("copy_brief")
    if cb and not resolve(cb).exists(): bad(f"copy_brief not found: {cb} (fix the path or drop the field)")
    if cb:   # the image must show the same apps, in the same order, as the post text
        c = json.loads(resolve(cb).read_text(encoding="utf-8"))
        want = [it["name"] for it in c["slots"]["items"]] + [c["slots"]["mine"]["name"]]
        got = [ic["name"] for ic in icons]
        if got != want: bad(f"icons {got} don't match the copy brief list {want}")
    p = b["plate"]
    if not (p.get("photo") or p.get("palette")): bad("plate needs 'photo' (path) or 'palette' (2-4 hex colours)")
    if p.get("photo") and not resolve(p["photo"]).exists(): bad(f"plate photo not found: {p['photo']}")

def render(b):
    validate(b)
    k, rng = knobs_for(b)
    p = b["plate"]
    im = plate_from_photo(p["photo"], k) if p.get("photo") else plate_from_palette(p["palette"], k, rng)
    im = vignette(im, k["vignette"])

    n = len(b["icons"]); step = 0.2245 * W
    size = round(0.36 * H); top = round((0.21 + k["row_dy"]) * H)
    x0 = W / 2 + k["row_dx"] * W - step * (n - 1) / 2
    mask = squircle_mask(size)
    fsize = round(0.055 * H)

    # label colour: dark on light plates, white + shadow on darker ones (both observed)
    band = im.crop((0, int(0.58 * H), W, int(0.74 * H))).resize((1, 1), Image.BOX).getpixel((0, 0))
    dark_ink, light_ink = (58, 56, 54), (255, 255, 255)
    light_plate = contrast(dark_ink, band) >= contrast(light_ink, band)
    label_fill = dark_ink if light_plate else light_ink

    shadow = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(shadow)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    for i, ic in enumerate(b["icons"]):
        cx = x0 + i * step; x = round(cx - size / 2)
        sd.rounded_rectangle((x + 4, top + 14, x + size - 4, top + size + 10), radius=size // 4, fill=70)
        art = ImageOps.fit(Image.open(resolve(ic["file"])).convert("RGBA"), (size, size), Image.LANCZOS)
        art.putalpha(ImageChops.multiply(art.getchannel("A"), mask))
        layer.alpha_composite(art, (x, top))
        if k["badges"]:
            r = round(0.0435 * H); bx, by = x - round(size * 0.035), top - round(size * 0.04)
            ld.ellipse((bx - r, by - r, bx + r, by + r), fill=(168, 164, 160, 225))
            ld.rounded_rectangle((bx - r * 0.5, by - r * 0.09, bx + r * 0.5, by + r * 0.09), radius=2, fill=(40, 40, 40, 255))
        f = font_for(ic["name"], fsize)
        text = fit_label(ld, ic["name"], f, step * 0.92)
        ty = round((0.66 + k["row_dy"]) * H)
        if not light_plate:
            ld.text((cx, ty + 2), text, font=f, fill=(0, 0, 0, 90), anchor="mm")
        ld.text((cx, ty), text, font=f, fill=label_fill + (255,), anchor="mm")
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    im = Image.composite(Image.new("RGB", (W, H), (30, 24, 20)), im, shadow.point(lambda v: v // 2))
    im = im.convert("RGBA"); im.alpha_composite(layer); im = im.convert("RGB")

    # grain: seeded luminance noise, so the plate stops looking like a vector gradient
    nw, nh = W // 2, H // 2
    g = Image.frombytes("L", (nw, nh), bytes(rng.getrandbits(8) for _ in range(nw * nh))).resize((W, H), Image.BILINEAR)
    im = Image.blend(im, Image.merge("RGB", (g, g, g)), k["grain"] / 100)
    meta = {"id": b["id"], "recipe": b["recipe"], "size": [W, H], "knobs": k, "label": "dark" if light_plate else "light",
            "label_contrast": round(contrast(label_fill, band), 2),
            "placeholders": sum(ic["file"].startswith("kit/_placeholder/") for ic in b["icons"])}
    return im, meta

def png_bytes(im):
    buf = BytesIO(); im.save(buf, "PNG", optimize=False); return buf.getvalue()

# ---------------------------------------------------------------- self-test (generated, neutral fixtures)
FIX_COLORS = ["#4C7DFF", "#2BB673", "#F2A93B", "#E8505B"]

def fixture_project(tmp):
    """A throwaway project: four flat icons (colour + white disc), no plates, an F1 copy brief."""
    global ROOT
    ROOT = Path(tmp)
    names = ["Sipwell", "Tidewater", "Glassful"]
    (ROOT / "kit" / "_others").mkdir(parents=True); (ROOT / "kit" / "exampleapp").mkdir(parents=True); (ROOT / "drafts").mkdir()
    for n, col in zip(names + ["exampleapp"], FIX_COLORS):
        im = Image.new("RGBA", (256, 256), hexrgb(col)); d = ImageDraw.Draw(im); d.ellipse((72, 72, 184, 184), fill=(255, 255, 255, 255))
        im.save(ROOT / "kit" / ("exampleapp/icon-1024.png" if n == "exampleapp" else f"_others/{slug(n)}.png"))
    src = {slug(n): {"source": f"https://apps.apple.com/app/id{'0' * 9}{i}"} for i, n in enumerate(names, 1)}  # fixture ids, not real apps
    (ROOT / "kit" / "_others" / "sources.json").write_text(json.dumps(src), encoding="utf-8")
    copy = {"id": "fx-f1", "format": "F1", "product": "exampleapp",
            "slots": {"items": [{"name": n, "does": "x"} for n in names], "mine": {"name": "Exampleapp", "does": "x"}}}
    (ROOT / "drafts" / "fx-f1.json").write_text(json.dumps(copy), encoding="utf-8")
    return ROOT / "drafts" / "fx-f1.json"

def self_test(keep=None):
    if Image is None: print("render_image self-test NOT_RUN: Pillow is not installed (pip install pillow)"); return 2
    import tempfile
    ok, n = 0, 0
    def case(name, cond):
        nonlocal ok, n; n += 1; ok += bool(cond); print(f"{'ok ' if cond else 'BAD'} {name}")
    def blocks(f):
        try: f(); return False
        except Blocked: return True
    with tempfile.TemporaryDirectory() as tmp:
        cp = fixture_project(tmp)
        b = from_copy(str(cp))
        case("from-copy: icons follow the copy list, ours last", [i["name"] for i in b["icons"]] == ["Sipwell", "Tidewater", "Glassful", "Exampleapp"] and b["icons"][-1]["mine"])
        case("from-copy: no plates/ -> seeded palette plate", "palette" in b["plate"])
        case("from-copy: same copy -> same brief", json.dumps(from_copy(str(cp))) == json.dumps(b))
        a, m = render(b); c, _ = render(b)
        ha = hashlib.sha256(png_bytes(a)).hexdigest()
        case("same brief -> same PNG bytes", ha == hashlib.sha256(png_bytes(c)).hexdigest())
        case("another id -> another PNG", ha != hashlib.sha256(png_bytes(render(dict(b, id="img-fx-other"))[0])).hexdigest())
        case(f"size {W}x{H}, label contrast >= 3 ({m['label_contrast']})", a.size == (W, H) and m["label_contrast"] >= 3)
        case("knob outside bounds -> BLOCKED", blocks(lambda: render(dict(b, knobs={"blur": 999}))))
        case("ours not last -> BLOCKED", blocks(lambda: render(dict(b, icons=b["icons"][::-1]))))
        case("source not a store page -> BLOCKED", blocks(lambda: render(dict(b, icons=[dict(b["icons"][0], source="https://example.com/icon.png")] + b["icons"][1:]))))
        case("icons differ from the copy list -> BLOCKED", blocks(lambda: render(dict(b, icons=[b["icons"][1], b["icons"][0]] + b["icons"][2:]))))
        (ROOT / "kit" / "_others" / "glassful.png").unlink()
        case("from-copy with a missing icon -> BLOCKED, names it", blocks(lambda: from_copy(str(cp))))
        case("a copy brief with no slot values yet -> BLOCKED (pick first)", blocks(lambda: (cp.write_text(json.dumps({"id": "x", "format": "F1", "product": "exampleapp"})), from_copy(str(cp)))))
        case("non-F1 copy brief -> BLOCKED (no recipe yet)", blocks(lambda: (cp.write_text(json.dumps({"format": "F2"})), from_copy(str(cp)))))
        if keep: Path(keep).write_bytes(png_bytes(a)); print(f"   fixture PNG -> {keep}")
    print(f"render_image self-test {'ok' if ok == n else 'FAILED'} ({ok}/{n})")
    return 0 if ok == n else 1

def main():
    global ROOT
    ap = argparse.ArgumentParser()
    ap.add_argument("brief", nargs="?"); ap.add_argument("--out"); ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--from-copy", metavar="COPY_BRIEF"); ap.add_argument("--project", default=".")
    a = ap.parse_args()
    if a.self_test: sys.exit(self_test(a.out))
    ROOT = Path(a.project).resolve()
    if Image is None: print("BLOCKED  Pillow is not installed (pip install pillow); the copy pipeline does not need it"); sys.exit(2)
    try:
        if a.from_copy:
            b = from_copy(a.from_copy)
            bp = ROOT / "images" / "briefs" / f"{b['id']}.json"; bp.parent.mkdir(parents=True, exist_ok=True)
            bp.write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"brief  {bp.relative_to(ROOT)}")
        elif a.brief:
            b = json.loads(Path(a.brief).read_text(encoding="utf-8"))
        else:
            ap.error("give a brief.json, --from-copy or --self-test")
        im, meta = render(b)
    except Blocked as e:
        print(f"BLOCKED  {e}"); sys.exit(2)
    out = Path(a.out) if a.out else ROOT / "images" / "out" / f"{b['id']}.png"
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(png_bytes(im))
    print(json.dumps({**meta, "out": str(out), "sha256": hashlib.sha256(png_bytes(im)).hexdigest()}, ensure_ascii=False))

if __name__ == "__main__":
    main()
