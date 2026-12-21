# Method details

Open this at step 5 (labels), step 6 (effects) or step 8 (results) of the
[content-analytics skill](../SKILL.md).

## Label sets tried, with their checks

From one Threads study (Dec 2026, model `jev-1.13.0`). Pass is 80%+ on the
posts checked, whatever their number (40–60). Treat these as starting
points; rerun the check on every new study.

| Question | Classes | Match with Claude |
| --- | --- | --- |
| Post job | product, maker story, app list, question, tip or take, moment or joke, other | 51/61; 57/61 once moment and joke merged |
| Sells own product (yes/no) | — | 43/50 |
| Reply type (brand replies) | joke, useful answer, support, praise, plug, question | 37/40 |
| Topic (first try) | tip, story, humour, product, question, giveaway, news | 31/52: dropped |
| Picture, from Meta's alt text | icon grid, screens, cards, video, people, meme, photo, none | 19/35: dropped; Claude sorts pictures by eye |
| Subject | kids and parenting, adult life, apps and tech, entertainment, shopping, social issues, other | 50/61 (other merged into adult life) |
| Event tie | holiday or season, sale day, news or trend, own event, none | 55/61 |
| Kids sub-topic | health, food, sleep, learning, behaviour, pregnancy, play, family life | 30/40; 32/40 once family and parent life merged |

Write each class as a plain description, and give an ordered rule list in
the question's focus for borderline posts ("own product first, unless a solo
maker talks about building it").

## Check script shape

```python
gold = json.load(open("calib_claude.json"))      # Claude's blind labels, saved first
model = {d["id"]: d["label"] for d in map(json.loads, open("model.jsonl"))}
pairs = [(gold[c], model[c]) for c in gold if c in model]
match = sum(a == b for a, b in pairs) / len(pairs)
confused = Counter((a, b) for a, b in pairs if a != b).most_common()
```

Save the gold labels before running the model, so the check stays blind.

## Within-account effect

```python
def within(pred, rows, min_acc=5):
    acc = defaultdict(lambda: ([], []))
    for r in rows: acc[r["account"]][0 if pred(r) else 1].append(r["lift"])
    per = [median(y) / median(n) for y, n in acc.values() if len(y) >= 2 and len(n) >= 2]
    if len(per) < min_acc: return {"accounts": len(per), "too_few": True}
    random.seed(1)
    boots = sorted(median(random.choices(per, k=len(per))) for _ in range(2000))
    return {"ratio": median(per), "won": sum(x > 1 for x in per), "accounts": len(per),
            "ci90": (boots[100], boots[1899])}
```

## Reading a result

- Range entirely above 1×: beats the normal post. Below 1.2× call it small, even when the range clears 1×.
- Range entirely below 1×: trails it.
- Range touching 1×: still `inferred`, and weaker; say "at or above 1×" and do not call it a win.
- A huge upper range (e.g. 0.8–47×) means few accounts; report it, don't hide it.
