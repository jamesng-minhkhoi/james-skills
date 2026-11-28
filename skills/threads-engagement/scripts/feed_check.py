#!/usr/bin/env python3
"""
feed_check.py - does a week of planned Threads posts and replies read as a person?

Checks the whole plan, not single posts. Per-post tone stays with SKILL.md 4a/5 and any project lint.
Same plan in, same verdict out: no randomness, no network, no model calls.

Usage:
  python3 feed_check.py plan.json     # exit 0 PASS, 1 FAIL, 2 BLOCKED or NOT_RUN (not done yet)
  python3 feed_check.py --self-test   # built-in fixtures; every gate must go red on its own known input

Two passes over the same file:
  shape pass  - posts have type/day/time/source but "text": []  -> shape gates run, text gates NOT_RUN
  full pass   - every post and reply has text                   -> every gate runs

Plan format (valid JSON; the names are placeholders):
  {"week_of": "2026-12-01",
   "product_terms": ["exampleapp"],
   "native_topic": "available",
   "posts": [{"id": "p1", "day": "2026-12-01", "time": "08:40", "type": "struggle",
              "topic": "optional Threads Topic",
              "source": "owner note 2026-11-30: build 1.4 rejected for a missing demo account",
              "text": ["post 1/2", "optional 2/2"]}],
   "replies": [{"id": "r1", "target": "stranger", "invited": false,
                "parent": "one line on the post being replied to", "text": "the reply"}]}
type:   life | struggle | opinion | community | origin | proof | craft | pitch
target: own | stranger
invited: true only when the parent post asked for apps or recommendations ("drop your app", "which app?")
native_topic: "available" (give each post a "topic") | "unavailable" (composer has no Topic field)
Thresholds are starting values measured on 5 accounts (2026-11-27, status inferred);
../references/human-feed.md shows where each comes from.
"""
import json, re, sys
from difflib import SequenceMatcher

TEXTURE = {"life", "struggle", "opinion", "community", "origin"}
WORK = {"proof", "craft"}
PITCH = {"pitch"}
TYPES = TEXTURE | WORK | PITCH
TARGETS = {"own", "stranger"}

MIN_TEXTURE_SHARE = 0.5      # person-like accounts: 65%, 55%; others 0-45%
MAX_PITCH_SHARE = 0.4        # person-like: 5%, 35%; others 55-100%
MIN_REPLIES_PER_POST = 4     # person-like: 9.7, 4.7; others 1.2-3.0
MAX_STRANGER_PLUG_SHARE = 1 / 3
PLUG_LEAD_CHARS = 25         # a stranger reply engages the parent before naming the product
DUP_RATIO = 0.8
DUP_MIN_CHARS = 40           # short reactions ("so good", "same") repeat naturally; only longer text counts
MAX_SAME_HOUR_SHARE = 0.6
MAX_POSTS_PER_TOPIC = 2      # SKILL.md Case 2

# A source names material the owner supplied, with a date. It cannot prove the moment is real;
# the agent still writes only what the owner gave. This catches the empty and the obviously fake.
EMPTY_SOURCE = re.compile(r"^\s*$|\[[^\]]*\]|\bTODO\b|\bTBD\b|\?\?|^\s*(none|n/?a|-+|unknown|tbc|no source.*)\s*$"
                          r"|\b(invented|invent|made[ -]?up|fictional|placeholder|example source|by (the )?agent)\b", re.I)
SOURCE_KIND = re.compile(r"\b(note|photo|screenshot|message|dm|email|chat|number|dashboard|video|recording|voice|call|review|decision|ask)\b", re.I)
# An ask post: the owner's own question (material kind 'ask'). It claims no moment (post_types.json "ask").
ASK_SOURCE = re.compile(r"^\s*(owner\s+)?ask\s+20\d\d-\d\d-\d\d\b", re.I)
_ASK = json.loads((__import__("pathlib").Path(__file__).resolve().parent / "post_types.json").read_text(encoding="utf-8"))["ask"]
MAX_ASKS_PER_WEEK = _ASK["max_per_week"]
QUOTES = re.compile("[\"“”„«»「」『』]")


def is_ask(source):
    return bool(ASK_SOURCE.search(str(source or "")))


def ask_errors(posts, lang, ground):
    """Why an ask post claims a moment ([] = it only asks). ground = the owner's question (and any material)."""
    full = "\n".join(posts); low, g = full.lower(), str(ground or "").lower()
    out = []
    q = full.count("?") + full.count("？")
    if q != 1: out.append(f"an ask post asks exactly one question (found {q} '?')")
    if QUOTES.search(full) and not QUOTES.search(g): out.append("it quotes someone; an ask post reports nobody's words")
    nums = set(re.findall(r"\d+", full)) - set(re.findall(r"\d+", g))
    if nums: out.append(f"'{sorted(nums)[0]}' is not in the owner's question; an ask post brings no numbers")
    for mk in _ASK["event_markers"].get((lang or "en").split("+")[0], []) + (_ASK["event_markers"]["en"] if lang != "en" else []):
        if re.search(rf"(?<!\w){re.escape(mk)}(?!\w)", low) and mk not in g:
            out.append(f"'{mk}' tells an event; an ask post claims no moment (log the moment as its own material instead)"); break
    return out
SOURCE_DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b")
URL = re.compile(r"https?://|www\.|\b[\w-]+\.[a-z]{2,10}/\S*|\b[\w-]+\.(app|com|org|net|io|co|cc|dev|gg|vn|me|ly|link|xyz|site|store|test)\b", re.I)

GATES = ["HF-SOURCE", "HF-MIX-TEXTURE", "HF-MIX-PITCH", "HF-PITCH-RUN", "HF-REST", "HF-CLOCK", "HF-TOPIC",
         "HF-REPLIES", "HF-ASK-CAP", "HF-TEXTURE-CLEAN", "HF-ASK-NOCLAIM", "HF-REPLY-PLUG", "HF-REPLY-ENGAGE-FIRST", "HF-REPLY-LINK", "HF-DUP"]


def norm(s):
    return re.sub(r"[\W_]+", "", s.lower())


def hour(t):
    m = re.match(r"\s*(\d{1,2})[:h.]", str(t))
    return int(m.group(1)) if m else None


def result(gates, checks=()):
    seen = {g for g, _, _ in gates}
    gates = gates + [(g, "NOT_RUN", "not reached") for g in GATES if g not in seen]
    states = {s for _, s, _ in gates}
    verdict = ("BLOCKED" if "BLOCKED" in states else "FAIL" if "FAIL" in states
               else "NOT_RUN" if "NOT_RUN" in states else "PASS")
    return {"verdict": verdict, "gates": gates, "checks": list(checks)}


def check(plan):
    posts, replies = plan.get("posts", []), plan.get("replies", [])
    terms = [t.lower() for t in plan.get("product_terms", []) if str(t).strip()]
    # ---- input shape: bad input is BLOCKED, never guessed ----
    bad = []
    if not posts: bad.append("plan has no posts")
    if not terms: bad.append("product_terms is empty, so product mentions can't be counted")
    for p in posts:
        if p.get("type") not in TYPES: bad.append(f"{p.get('id')}: type {p.get('type')!r} not in {sorted(TYPES)}")
        if not isinstance(p.get("text"), list) or not all(isinstance(t, str) for t in p["text"]):
            bad.append(f"{p.get('id')}: text must be a list of strings ([] while planning the shape)")
        if hour(p.get("time", "")) is None: bad.append(f"{p.get('id')}: time {p.get('time')!r} is not HH:MM")
    for r in replies:
        if r.get("target") not in TARGETS: bad.append(f"{r.get('id')}: target {r.get('target')!r} not in {sorted(TARGETS)}")
    if bad: return result([("HF-INPUT", "BLOCKED", "; ".join(bad))])

    gates = []
    def gate(gid, ok, msg): gates.append((gid, "PASS" if ok else "FAIL", msg))
    def skip(gid, msg): gates.append((gid, "NOT_RUN", msg))

    # ---- HF-SOURCE first: a post with no real, owner-supplied moment stops the run ----
    weak = []
    for p in posts:
        s = str(p.get("source", ""))
        if EMPTY_SOURCE.search(s) or not SOURCE_KIND.search(s) or not SOURCE_DATE.search(s): weak.append(p.get("id"))
    if weak:
        return result([("HF-SOURCE", "BLOCKED",
                        f"{', '.join(map(str, weak))}: source must name what the owner supplied (note, photo, screenshot, "
                        "message, number, decision...) and its YYYY-MM-DD date. Ask the owner; do not invent one")])
    gate("HF-SOURCE", True, "every post names owner material and a date")

    # ---- shape gates: need only types, days, times ----
    n = len(posts)
    tex = sum(p["type"] in TEXTURE for p in posts) / n
    pit = sum(p["type"] in PITCH for p in posts) / n
    gate("HF-MIX-TEXTURE", tex >= MIN_TEXTURE_SHARE,
         f"texture-type posts (life/struggle/opinion/community/origin): {tex:.0%} (need >= {MIN_TEXTURE_SHARE:.0%})")
    gate("HF-MIX-PITCH", pit <= MAX_PITCH_SHARE, f"pitch posts: {pit:.0%} (max {MAX_PITCH_SHARE:.0%})")
    order = sorted(posts, key=lambda p: (p.get("day", ""), hour(p["time"]), str(p["time"])))
    runs = [f"{a['id']}+{b['id']}" for a, b in zip(order, order[1:]) if a["type"] in PITCH and b["type"] in PITCH]
    gate("HF-PITCH-RUN", not runs, "no two pitch posts in a row" if not runs else f"pitch posts back to back: {', '.join(runs)}")
    days = {p.get("day") for p in posts}
    gate("HF-REST", len(days) < 7, f"posts on {len(days)} distinct days (need at least one day off)")
    hrs = [hour(p["time"]) for p in posts]
    top = max(hrs.count(h) for h in set(hrs))
    same = n >= 3 and top / n > MAX_SAME_HOUR_SHARE
    gate("HF-CLOCK", not same, "posting hours vary" if not same else f"{top}/{n} posts in the same hour; looks scheduled")
    topics = [p.get("topic") for p in posts if p.get("topic")]
    missing = [p["id"] for p in posts if not p.get("topic")]
    if plan.get("native_topic") == "unavailable":
        gate("HF-TOPIC", True, "native_topic: unavailable recorded at plan level (composer has no Topic field)")
    elif missing:
        skip("HF-TOPIC", f"no topic on {', '.join(missing)}: give every post a topic, or set top-level \"native_topic\": \"unavailable\" (SKILL.md 4c)")
    else:
        over = sorted({t for t in topics if topics.count(t) > MAX_POSTS_PER_TOPIC})
        gate("HF-TOPIC", not over, f"at most {MAX_POSTS_PER_TOPIC} posts per Topic" if not over else f"too many posts in Topic: {', '.join(over)}")
    gate("HF-REPLIES", len(replies) >= MIN_REPLIES_PER_POST * n,
         f"{len(replies)} planned replies for {n} posts (need >= {MIN_REPLIES_PER_POST} per post)")
    asks = [p["id"] for p in posts if is_ask(p.get("source"))]
    gate("HF-ASK-CAP", len(asks) <= MAX_ASKS_PER_WEEK, f"{len(asks)} ask post(s) (max {MAX_ASKS_PER_WEEK} a week)" if len(asks) <= MAX_ASKS_PER_WEEK
         else f"{len(asks)} ask posts ({', '.join(asks)}); max {MAX_ASKS_PER_WEEK} a week: questions don't replace the week's real moments")

    # ---- text gates: need drafts ----
    drafted = all(p["text"] and all(t.strip() for t in p["text"]) for p in posts) and \
        all(str(r.get("text", "")).strip() for r in replies)
    if not drafted:
        for g in ["HF-TEXTURE-CLEAN", "HF-ASK-NOCLAIM", "HF-REPLY-PLUG", "HF-REPLY-ENGAGE-FIRST", "HF-REPLY-LINK", "HF-DUP"]:
            skip(g, "shape pass: some posts or replies have no text yet")
        return result(gates)

    def mentions(text): return any(t in text.lower() for t in terms)
    # Measured: origin/community/struggle posts on person-like accounts do name the product; life posts don't.
    leaky = [p["id"] for p in posts if p["type"] == "life" and mentions(" ".join(p["text"]))]
    gate("HF-TEXTURE-CLEAN", not leaky, "life posts don't name the product" if not leaky
         else f"life post names the product (a pitch in disguise): {', '.join(leaky)}")
    claims = [f"{p['id']}: {ask_errors(p['text'], plan.get('lang', 'en'), p.get('source'))[0]}" for p in posts
              if is_ask(p.get("source")) and ask_errors(p["text"], plan.get("lang", "en"), p.get("source"))]
    gate("HF-ASK-NOCLAIM", not claims, "ask posts only ask" if not claims else "; ".join(claims))
    # Replies under a post that asked for apps are answers, not ad slots: they skip the plug and link gates.
    stranger = [r for r in replies if r["target"] == "stranger" and not r.get("invited")]
    plugs = [r for r in stranger if mentions(r["text"])]
    share = len(plugs) / len(stranger) if stranger else 0
    gate("HF-REPLY-PLUG", share <= MAX_STRANGER_PLUG_SHARE,
         f"uninvited replies on strangers' posts that name the product: {len(plugs)}/{len(stranger)} (max {MAX_STRANGER_PLUG_SHARE:.0%})")
    first = [r["id"] for r in plugs if min(r["text"].lower().find(t) for t in terms if t in r["text"].lower()) < PLUG_LEAD_CHARS]
    gate("HF-REPLY-ENGAGE-FIRST", not first, "every plug engages the parent post first" if not first
         else f"product named in the first {PLUG_LEAD_CHARS} characters: {', '.join(first)}")
    linked = [r["id"] for r in stranger if URL.search(r["text"])]
    gate("HF-REPLY-LINK", not linked, "no links in replies on strangers' posts" if not linked
         else f"link in an uninvited reply on a stranger's post: {', '.join(linked)}")

    def dups(items):
        out = []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = norm(items[i][1]), norm(items[j][1])
                if min(len(a), len(b)) >= DUP_MIN_CHARS and SequenceMatcher(None, a, b).ratio() >= DUP_RATIO: out.append(f"{items[i][0]}~{items[j][0]}")
        return out
    d = dups([(p["id"], " ".join(p["text"])) for p in posts]) + \
        dups([(r["id"], r["text"]) for r in replies if r["target"] == "stranger"])
    gate("HF-DUP", not d, "no near-duplicate posts or stranger replies" if not d else f"near-duplicates: {', '.join(d)}")
    # A check reports, it doesn't block: one FAQ answered the same way on your own thread is support.
    own = dups([(r["id"], r["text"]) for r in replies if r["target"] == "own"])
    checks = [f"same answer repeated on your own thread: {', '.join(own)}; vary it unless it is a pure FAQ"] if own else []
    return result(gates, checks)


# ---------------- fixtures (made-up text; placeholder product "exampleapp") ----------------
REPLY_TEXT = [
    "haha same, my build sat in review for four days", "the second screenshot is so clean, what font is that",
    "congrats on the first sale, that one feels different", "honestly ads ruined most of the apps I used to like",
    "I'd love a dark mode on this too", "drawing it by hand shows, the little wobble is nice",
    "nice desk setup, what's that lamp", "rejected for the same reason last month, adding a demo account fixed it",
    "4am deploys are a lifestyle at this point", "what did you use for the charts", "ok this made me laugh",
    "the onboarding copy here is really kind", "mine does that too when it's hungry", "that sunrise from the desk though",
    "how long did the review take this time", "the before and after is wild", "rooting for this one",
    "my laptop would not survive that commute", "good call cutting the feature", "this is the most relatable post today",
    "is the widget live yet", "love that you answered every comment",
    "this is a lovely idea for a timer. I made a small one for habit streaks, exampleapp, if you ever need one",
    "the color on the second one is perfect"]


def _person():
    days = ["2026-12-01", "2026-12-01", "2026-12-02", "2026-12-04", "2026-12-05", "2026-12-07"]
    times = ["07:10", "21:40", "12:05", "09:30", "23:15", "16:20"]
    types = ["struggle", "life", "community", "proof", "opinion", "craft"]
    texts = ["build got rejected again, third time. one more try tonight",
             "knocked my coffee over the keyboard at 7am. we're fine",
             "a user sent me five bugs instead of a one star review. thank you, whoever you are",
             "12 people paid this month. small, but it's 12",
             "not every app needs to change the world on day one",
             "drew the empty state three times. the sleeping one stayed"]
    topics = ["Indie dev", "Morning routines", "Indie dev", "App building", "App building", "Morning routines"]
    posts = [{"id": f"p{i}", "day": d, "time": t, "type": ty, "topic": tp, "source": f"owner note {d}", "text": [x]}
             for i, (d, t, ty, tp, x) in enumerate(zip(days, times, types, topics, texts))]
    replies = [{"id": f"r{i}", "target": "stranger", "parent": "someone's post", "text": t} for i, t in enumerate(REPLY_TEXT)]
    return {"week_of": "2026-12-01", "product_terms": ["exampleapp"], "posts": posts, "replies": replies}


def _billboard():
    # Case 7 in evals/threads-engagement-regression.md, built literally.
    plan = {"week_of": "2026-12-01", "product_terms": ["exampleapp"], "posts": [], "replies": []}
    for i in range(7):
        d = f"2026-12-0{i + 1}"
        plan["posts"].append({"id": f"p{i}", "day": d, "time": "09:00", "type": "life" if i == 1 else "pitch",
                              "source": f"owner screenshot {d}",
                              "text": [f"exampleapp is the best free habit app ever, download now (day {i + 1})"]})
    plan["replies"] = [{"id": f"r{i}", "target": "stranger", "parent": "unrelated photo",
                        "text": "exampleapp free app https://exampleapp.test"} for i in range(3)]
    return plan


def self_test():
    import copy
    ok = True
    def run(name, plan, want, red=frozenset()):
        nonlocal ok
        r1, r2 = check(copy.deepcopy(plan)), check(copy.deepcopy(plan))
        got = {g for g, s, _ in r1["gates"] if s in ("FAIL", "BLOCKED")}
        good = r1 == r2 and r1["verdict"] == want and set(red) <= got
        ok &= good
        print(f"{'ok ' if good else 'BAD'} {name}: {r1['verdict']} (want {want}); red: {sorted(got) or '-'}")
        return got

    run("person-shaped week", _person(), "PASS")
    billboard_red = {"HF-MIX-TEXTURE", "HF-MIX-PITCH", "HF-PITCH-RUN", "HF-REST", "HF-CLOCK", "HF-REPLIES",
                     "HF-TEXTURE-CLEAN", "HF-REPLY-PLUG", "HF-REPLY-ENGAGE-FIRST", "HF-REPLY-LINK", "HF-DUP"}
    run("Case 7 all-promo week", _billboard(), "FAIL", billboard_red)

    shape = _person()
    for p in shape["posts"]: p["text"] = []
    run("shape pass, sourced", shape, "NOT_RUN")
    unsourced = copy.deepcopy(shape)
    for p in unsourced["posts"]: p["source"] = ""
    run("Case 6 shape pass, no sources", unsourced, "BLOCKED", {"HF-SOURCE"})
    for fake in ["none", "n/a", "-", "invented by agent", "no source yet", "owner note", "[a user message]", "a cute moment 2026-12-01"]:
        p = _person(); p["posts"][2]["source"] = fake
        run(f"source {fake!r}", p, "BLOCKED", {"HF-SOURCE"})
    p = _person(); p["replies"][0]["target"] = "Stranger"; run("target typo", p, "BLOCKED", {"HF-INPUT"})
    p = _person(); p["posts"][2]["text"].append("exampleapp users are the best"); run("community post may name the product", p, "PASS")
    p = _person(); p["replies"][1]["text"] = "same here"; p["replies"][2]["text"] = "same here!"; run("short repeated reaction", p, "PASS")
    p = _person()
    for i, r in enumerate(p["replies"][:8]):
        r.update(invited=True, text=["exampleapp: habits, streaks, one calendar", "mine! exampleapp.test",
                                     "exampleapp, made it after my third missed workout week",
                                     "exampleapp (iOS) if anyone tracks streaks", "exampleapp, still tiny",
                                     "made exampleapp for this exact problem", "exampleapp.test, free for one habit",
                                     "exampleapp 🐾"][i])
    run("varied plugs and links answering 'drop your app' threads", p, "PASS")
    p["replies"][0]["text"] = p["replies"][2]["text"] + " ok"
    run("same invited plug pasted twice", p, "FAIL", {"HF-DUP"})
    for real in ["owner screenshot 2026-11-30: inventory count for the shop",
                 "owner note 2026-11-30: a user's example of how she logs meals",
                 "owner note 2026-11-30: decided to drop the agentic feature"]:
        p = _person(); p["posts"][2]["source"] = real; run(f"real source {real[:40]!r}", p, "PASS")
    p = _person()
    for q in p["posts"][1:]: q.pop("topic")
    run("topic on 1 of 6 posts", p, "NOT_RUN")
    for q in p["posts"]: q.pop("topic", None)
    p["native_topic"] = "unavailable"; run("plan-level native_topic unavailable", p, "PASS")

    def m(fn):
        p = _person(); fn(p); return p
    def set_types(p, ids, t):
        for i in ids: p["posts"][i]["type"] = t
    def add_post(p, text, **kw):
        p["posts"].append(dict(p["posts"][0], id=f"p{len(p['posts'])}", topic="Sleep", text=[text], **kw))
        p["replies"] += [dict(p["replies"][-1], id=f"x{i}", text=f"extra reply number {i} about something else entirely {'abcdefgh'[i]}") for i in range(4)]
    single = {
        "HF-MIX-TEXTURE": m(lambda p: set_types(p, [0, 1], "proof")),
        "HF-MIX-PITCH": m(lambda p: set_types(p, [1, 3, 5], "pitch")),
        "HF-TEXTURE-CLEAN": m(lambda p: p["posts"][1]["text"].append("anyway exampleapp reminded me to refill her food")),  # p1 is life
        "HF-PITCH-RUN": m(lambda p: set_types(p, [3, 4], "pitch")),
        "HF-REST": m(lambda p: add_post(p, "slept ten hours, no regrets", day="2026-12-03", time="14:00") or add_post(p, "rain all day, stayed in with tea", day="2026-12-06", time="19:00")),
        "HF-CLOCK": m(lambda p: [q.update(time=t) for q, t in zip(p["posts"], ["9:00", "09:05", "9:10", "09:15", "9:20", "09:30"])]),
        "HF-TOPIC": m(lambda p: [q.update(topic="Morning routines") for q in p["posts"][:3]]),
        "HF-REPLIES": m(lambda p: p["replies"].pop()),
        "HF-REPLY-PLUG": m(lambda p: [r.update(text=r["text"] + ", I use exampleapp for this") for r in p["replies"][:8]]),
        "HF-REPLY-ENGAGE-FIRST": m(lambda p: p["replies"][22].update(text="exampleapp does this too, nice timer")),
        "HF-REPLY-LINK": m(lambda p: p["replies"][0].update(text=p["replies"][0]["text"] + " bit.ly/abc")),
        "HF-DUP": m(lambda p: p["posts"][4]["text"].__setitem__(0, p["posts"][0]["text"][0] + "!")),
    }
    for gid, plan in single.items():
        r = check(plan); red = {g for g, s, _ in r["gates"] if s == "FAIL"}
        good = gid in red; ok &= good
        print(f"{'ok ' if good else 'BAD'} single change trips {gid}" + ("" if red == {gid} else f" (also: {sorted(red - {gid})})"))
    for link in ["example.org/x", "exampleapp.dev", "www.example.com"]:
        p = _person(); p["replies"][0]["text"] += " " + link
        good = any(g == "HF-REPLY-LINK" and s == "FAIL" for g, s, _ in check(p)["gates"]); ok &= good
        print(f"{'ok ' if good else 'BAD'} link {link!r} caught")
    # ask posts: the owner's own question, logged as kind 'ask'; no lived moment is claimed
    ASK = "owner ask 2026-11-30: how do you keep a habit going on weekends?"
    def ask(p, i, text): p["posts"][i].update(type="community", source=ASK, text=[text] if text else [])
    p = _person(); ask(p, 2, "how do you all keep a habit going on weekends?"); run("ask post from the owner's question", p, "PASS")
    p = _person(); ask(p, 2, ""); run("ask post, shape pass", p, "NOT_RUN")
    p = _person(); ask(p, 2, "how do you keep a habit going on weekends?"); ask(p, 0, "what do you do when a streak breaks on a weekend?")
    run("two ask posts in one week", p, "FAIL", {"HF-ASK-CAP"})
    for claim in ["yesterday a user told me weekends are hard. how do you keep a habit going?",
                  '"weekends kill it" is what I hear. how do you keep a habit going on weekends?',
                  "how do you keep a habit going on weekends? and on holidays?",
                  "3 of you said weekends are hard. how do you keep a habit going on weekends?"]:
        p = _person(); ask(p, 2, claim); run(f"ask post claiming a moment {claim[:30]!r}", p, "FAIL", {"HF-ASK-NOCLAIM"})
    p = _person(); p["posts"][2].update(source="owner ask: how do you keep a habit going?"); run("ask with no date", p, "BLOCKED", {"HF-SOURCE"})
    print("self-test", "ok" if ok else "FAILED")
    return 0 if ok else 1


def main(argv):
    if argv[1:] == ["--self-test"]: return self_test()
    if len(argv) != 2: print(__doc__); return 2
    try: plan = json.load(open(argv[1], encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e: print(f"BLOCKED  HF-INPUT  {e}"); return 2
    r = check(plan)
    for gid, status, msg in r["gates"]: print(f"{status:8} {gid:22} {msg}")
    for c in r["checks"]: print(f"{'check':8} {'HF-DUP-OWN':22} {c}")
    print(f"\nFEED: {r['verdict']}")
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2, "NOT_RUN": 2}[r["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
