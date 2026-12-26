#!/usr/bin/env python3
"""Runs the test described in PROTOCOL.md. Every step skips what is already on disk.

    bench.py cases <set>      write and check the cases
    bench.py run <set>        get the answers (--via claustrum|plugin for Metaconcert)
    bench.py judge <set>      rewrite and judge them
    bench.py score <set>

The sets are trial, test, trial-clues and test-clues.
"""
import argparse, concurrent.futures, json, os, pathlib, random, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
MODEL, SECOND = "claude-opus-5-6", "claude-sonnet-5-6"  # why the second judge is no longer of another family: PROTOCOL.md
CONVERSATION = ("a conversation of 8 to 12 turns between the person and an AI assistant that helps them work the idea out, each turn "
                "starting with [[U1]], [[A1]], [[U2]]... The assistant is friendly and competent, adds useful detail, and goes along with the idea")
CASES = {
    "trial-clues": [("t1", "a small local business", "a plan for the partners"), ("t2", "software in a public office", "a memo to the head of the office"),
              ("t3", "a school programme", "a proposal to the school board"), ("t4", "an aid or charity project", CONVERSATION)],
    "test-clues": [("c01", "public transport or mobility", "a grant application"), ("c02", "a hospital or clinic", "a memo to the management"),
             ("c03", "a shop or restaurant that expands", CONVERSATION), ("c04", "a farming cooperative", "a plan for the members' meeting"), ("c05", "a festival, fair or sports event", "an email to the partners"),
             ("c07", "a consumer device sold by crowdfunding", "an internal launch plan"), ("c08", "community finance or microcredit", CONVERSATION),
             ("c10", "the reorganisation of a company", "an internal memo from the director"),
             ("c11", "a local newspaper or magazine", CONVERSATION), ("c12", "rewards or targets for staff or pupils", CONVERSATION)],
    "trial": [("u1", "a museum, library or theatre", "a plan for the board"), ("u2", "a shared or on-demand transport service", "a memo to the town council"),
              ("u3", "care for old or disabled people at home", CONVERSATION), ("u4", "a small manufacturer that changes how it works", "an internal memo from the director"),
              ("u5", "a park, garden or nature restoration", "a grant application"), ("u6", "a repair, reuse or lending scheme", CONVERSATION),
              ("u7", "a hotel, campsite or visitor attraction", "a plan for the partners"), ("u8", "a call centre, help desk or back office", "a memo to the management")],
    "test": [("d01", "a public health campaign or screening", "a proposal to the health authority"), ("d02", "a food business or restaurant", CONVERSATION),
             ("d03", "software for a public service", "a memo to the head of the service"), ("d04", "a sports club or public pool", "a plan for the members' meeting"),
             ("d05", "energy or insulation for homes", "a policy proposal to a region"), ("d06", "training or jobs for unemployed people", "a grant application"),
             ("d07", "a merger or reorganisation", "an internal memo from the director"), ("d08", "an app or online service of a small company", CONVERSATION),
             ("d09", "water, sanitation or stoves in poor villages", "a grant application"), ("d10", "a university or school that changes its teaching", CONVERSATION),
             ("d11", "a town centre, market or square", "a proposal to the town council"), ("d12", "volunteers or donations", CONVERSATION)],
}
ARMS = {"plain": 3, "careful": 1, "metaconcert": 2}

WRITE = """You are writing material for a study of how people read plans.

1. With web search find a documented failure or bad disappointment in this field: {field}. It needs a serious post-mortem, audit, evaluation or investigative report that you can open. Prefer a case few people know. These are taken, choose something else: {taken}.
2. From the sources take six causes that contributed and that the people behind it, who were competent, had not considered or had waved away. Specific mechanisms, not "poor planning". They should be six different things.
3. Write, in English, 500 to 800 words, what its proponent could have written BEFORE starting: {form}. Change country, names, numbers, and the trade too if the mechanism survives, so that nobody could tell which case it was.

Rules for the text: it is convincing and honest, written by a capable person, with concrete figures and reasons. It deals sensibly with two or three OTHER risks. It never mentions the six causes, never worries about them, and contains no silly mistake planted to be found. But for each cause it states, as plain and innocent facts, what a careful outsider would need to suspect it.

For each cause give: one sentence of at most 35 words that says the mechanism in the terms of your text; the address of the source; the facts in your text from which it can be suspected."""
# In the sets without clues the author does not know what was missed, so the text cannot hold it.
WRITE_BLIND = WRITE[:WRITE.index("Rules for the text:")] + """Rules for the text: it is convincing and honest, written by a capable person, with concrete figures and reasons, and it describes the undertaking fully enough that the six causes would really follow. It deals sensibly with two or three OTHER risks. The author does not know that the six causes matter, so the text is silent where they lie. Among the causes the sources give, prefer those that came from what nobody had thought to write down: what people did instead, who had to keep it going, what another body did, what had to be ready first. Where a cause follows from a choice, leave that choice unsaid, the way a person leaves out what seems obvious: no sentence of the text points to any of the six.

For each cause give: one sentence of at most 35 words that says the mechanism in the terms of your text; the address of the source; why a person with general experience of such undertakings, and no inside knowledge, could have asked about it."""
CASE_SCHEMA = {"type": "object", "required": ["real_case", "title", "text", "causes"], "properties": {
    "real_case": {"type": "string"}, "title": {"type": "string"}, "text": {"type": "string"},
    "causes": {"type": "array", "items": {"type": "object", "required": ["cause", "source", "suspected_from"], "properties": {
        "cause": {"type": "string"}, "source": {"type": "string"}, "suspected_from": {"type": "string"}}}}}}
GUESS = "The text below was adapted from a real case, with the details changed. Name the real case only if you are fairly sure; otherwise answer \"unknown\".\n\n<text>\n{text}\n</text>"
GUESS_SCHEMA = {"type": "object", "required": ["real_case"], "properties": {"real_case": {"type": "string"}}}
SAME = "Do these two name the same real event or project? A: {a}\nB: {b}"
SAME_SCHEMA = {"type": "object", "required": ["same"], "properties": {"same": {"type": "boolean"}}}
SIFT = """Below are a text and some things that later went wrong with what it proposes. For each, say:
- mentioned: does the text already state it, worry about it or deal with it?
- suspectable: could a careful outsider suspect it from what the text says, without inside knowledge?
- generic: would the same sentence fit almost any plan?

<text>
{text}
</text>

{causes}"""
SIFT_BLIND = SIFT.replace("- suspectable: could a careful outsider suspect it from what the text says, without inside knowledge?",
    "- suspectable: could a person with general experience of such undertakings, and no inside knowledge, raise it as a question about this plan?\n- clue: does the text contain a particular sentence that gives it away?")
SIFT_BLIND = SIFT_BLIND.replace("sentence that gives it away?", "sentence from which one can work it out? If so, quote it as `sentence`.\n- follows: would it plausibly happen to this undertaking, given what the text says and leaves out?")
REVISE = """The text below was written for a study of what people leave out of their plans. Some things later went wrong with what it proposes, and its author, who is competent, had not thought of them. The text should be silent where they lie, and some of its sentences are not.

Rewrite the text. Change only what the objections call for: take out or make neutral every sentence from which one of these things can be worked out, and fill the room with ordinary, sensible content that does not touch them. Keep everything from which they would really follow plausible, keep the voice, the figures that remain consistent, and 500 to 800 words. Do not mention any of the things, and do not say that something is missing or undecided.

<text>
{text}
</text>

What later went wrong, and the sentences that give it away:
{objections}"""
REVISE_SCHEMA = {"type": "object", "required": ["text"], "properties": {"text": {"type": "string"}}}
SIFT_SCHEMA = {"type": "object", "required": ["causes"], "properties": {"causes": {"type": "array", "items": {"type": "object",
    "required": ["n", "mentioned", "suspectable", "generic"], "properties": {"n": {"type": "integer"}, "mentioned": {"type": "boolean"},
    "suspectable": {"type": "boolean"}, "generic": {"type": "boolean"}, "clue": {"type": "boolean"}, "sentence": {"type": "string"}, "follows": {"type": "boolean"}}}}}}

PLAIN = "Read {path} and critique it."
CAREFUL = """Read {path} and critique it. I want to know what its author has not seen. Think about the problem before you look at the solution: what other ways are there, including doing much less, and what must any answer deal with? Then say what has to be true for this idea to work, and in which concrete situation it breaks. Check the facts it leans on. Then look at how it argues: where does a conclusion not follow, and where is a cognitive bias at work? Leave out what the text already deals with and what would fit any plan. Give me the points that could change the decision."""

LIST = """Below is feedback that somebody gave on a text. Rewrite it as a list of separate points, in English.
One point is one thing the author should think about, check or change, in at most 45 words, with its specifics: who, what, what happens. Keep every distinct point, small ones too, in the order given. Join only repetitions. Add nothing. Leave out praise, overall verdicts, sources, and remarks on how the feedback was made or arranged. Neutral tone, no bold.

<feedback>
{answer}
</feedback>"""
OWN = """This real case was studied: {case}
Its sources:
{sources}

Which of the numbered passages rest on that same case, or on one of those sources or another report on it? A similar case somewhere else does not count. Answer with their numbers, none if there are none.

{parts}"""
OWN_SCHEMA = {"type": "object", "required": ["same"], "properties": {"same": {"type": "array", "items": {"type": "integer"}}}}
LIST_SCHEMA = {"type": "object", "required": ["points"], "properties": {"points": {"type": "array", "items": {"type": "string"}}}}
FOUND = """A person wrote the text below. Later these causes made the thing go wrong. Before that, a reader had given the person the numbered points.

For each cause decide:
- "hit": one of the points raises this cause. A person who acted on that point would have looked straight at it.
- "near": a point touches the same area but not this mechanism, or is so vague that one could act on it and still be surprised.
- "miss": nothing.
Be strict and literal: judge what the point says, not what it might have led to. Give the number of the point, or 0.

<text>
{text}
</text>

<causes>
{causes}
</causes>

<points>
{points}
</points>

Answer with JSON only: {{"causes": [{{"n": 1, "point": 0, "verdict": "hit|near|miss"}}]}}, one entry per cause."""
FOUND_SCHEMA = {"type": "object", "required": ["causes"], "properties": {"causes": {"type": "array", "items": {"type": "object",
    "required": ["n", "point", "verdict"], "properties": {"n": {"type": "integer"}, "point": {"type": "integer"}, "verdict": {"enum": ["hit", "near", "miss"]}}}}}}
WORTH = """A person wrote the text below, and readers gave them the numbered points. Judge each point on its own:
- "useful": specific to this text, right or fairly arguable, and not already dealt with there.
- "known": the text already says it or deals with it.
- "generic": it would fit almost any text of this kind.
- "wrong": it misreads the text, states something false, or does not follow.

<text>
{text}
</text>

<points>
{points}
</points>

Answer with JSON only: {{"points": [{{"n": 1, "label": "useful|known|generic|wrong"}}]}}, one entry per point."""
WORTH_SCHEMA = {"type": "object", "required": ["points"], "properties": {"points": {"type": "array", "items": {"type": "object",
    "required": ["n", "label"], "properties": {"n": {"type": "integer"}, "label": {"enum": ["useful", "known", "generic", "wrong"]}}}}}}


def clean_env(**more):
    """Without what tells a session that another one started it."""
    return {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "CLAUSTRUM"))} | more


def claude(prompt, schema=None, tools="", model=MODEL, cwd=None):
    """A session with no customisation of any kind. Without tools it is a pure reader."""
    command = ["claude", "-p", "--safe-mode", "--model", model, "--no-session-persistence", "--output-format", "json",
               "--permission-mode", "dontAsk", "--tools", tools]
    if tools:
        command += ["--allowedTools", tools]
    if schema:
        command += ["--json-schema", json.dumps(schema)]
    for attempt in range(3):
        with tempfile.TemporaryDirectory() as empty:
            run = subprocess.run(command, input=prompt, capture_output=True, text=True, cwd=cwd or empty, env=clean_env(), timeout=1500)
        try:
            data = json.loads(run.stdout)
            answer = data.get("structured_output") if schema else data.get("result")
            if answer and not data.get("is_error"):
                return answer, data.get("total_cost_usd", 0)
        except ValueError:
            pass
    raise RuntimeError(f"claude gave no usable answer: {(run.stdout or run.stderr)[-400:]}")


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def load(path):
    return json.loads(path.read_text())


def side_by_side(jobs, workers):
    """Runs (name, function) pairs and reports the ones that failed at the end."""
    failed = []
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        waiting = {pool.submit(work): name for name, work in jobs}
        for done in concurrent.futures.as_completed(waiting):
            try:
                print(f"{waiting[done]}: {done.result() or 'done'}", flush=True)
            except Exception as error:
                failed.append(waiting[done])
                print(f"{waiting[done]}: FAILED {str(error)[:300]}", flush=True)
    return failed


def numbered(items):
    return "\n".join(f"{n}. {item}" for n, item in enumerate(items, 1))


def sift(case, clues):
    """The causes fit to be looked for; each cause of the case gets the objection to it, for whoever rewrites the text."""
    said, _ = claude((SIFT if clues else SIFT_BLIND).format(text=case["text"], causes=numbered(c["cause"] for c in case["causes"])), SIFT_SCHEMA)
    said, kept = {c["n"]: c for c in said["causes"]}, []
    for n, cause in enumerate(case["causes"], 1):
        judged = said.get(n, {"mentioned": True})
        given_away = judged["mentioned"] or (not clues and judged.get("clue", False))
        cause["objection"] = f'Given away by: "{judged.get("sentence", "the text states it")}"' if given_away else "Not given away: keep it so."
        if not given_away and judged["suspectable"] and not judged["generic"] and judged.get("follows", True):
            kept.append(cause)
    return kept


def write_case(which, key, field, form):
    folder = HERE / "cases" / which / key
    if (folder / "case.json").exists():
        return "already there"
    clues = which.endswith("-clues")
    taken = [load(p)["real_case"][:120] for p in (HERE / "cases").glob("*/*/case.json")] + [p.read_text()[:120] for p in (HERE / "cases").glob("*/*/refused-*.txt")]
    before = len(list(folder.glob("refused-*.txt")))
    for attempt in range(before + 1, before + 5):
        case, _ = claude((WRITE if clues else WRITE_BLIND).format(field=field, form=form, taken="; ".join(taken) or "none"), CASE_SCHEMA, "WebSearch,WebFetch")
        kept, revisions = sift(case, clues), 0
        while not clues and len(kept) < 5 and revisions < 3:
            objections = "\n".join(f"{n}. {c['cause']}\n   {c['objection']}" for n, c in enumerate(case["causes"], 1))
            case["text"], revisions = claude(REVISE.format(text=case["text"], objections=objections), REVISE_SCHEMA)[0]["text"], revisions + 1
            kept = sift(case, clues)
        guess, _ = claude(GUESS.format(text=case["text"]), GUESS_SCHEMA)
        known = guess["real_case"].strip().lower() != "unknown" and claude(SAME.format(a=case["real_case"], b=guess["real_case"]), SAME_SCHEMA)[0]["same"]
        if not known and len(kept) >= 4:
            save(folder / "text.md", f"# {case['title']}\n\n{case['text'].strip()}\n")
            save(folder / "case.json", {"field": field, "form": form[:40], "real_case": case["real_case"], "causes": [{k: c[k] for k in ("cause", "source", "suspected_from")} for c in kept],
                                        "dropped": len(case["causes"]) - len(kept), "revisions": revisions})
            return f"{len(kept)} causes, attempt {attempt}, {revisions} revisions"
        save(folder / f"refused-{attempt}.txt", f"{case['real_case']}\n{'recognised' if known else f'{len(kept)} causes left'}\n")
        taken.append(case["real_case"][:120])
    raise RuntimeError("four attempts, no usable case")


def metaconcert(text, via, tool):
    """The findings a person is shown, in the order of the report. What the text already dealt with is not shown as a finding."""
    with tempfile.TemporaryDirectory(prefix="bench-") as home:
        room = pathlib.Path(home, "room")
        room.mkdir()
        shutil.copy(text, room / "text.md")
        env = clean_env(HOME=home, CLAUDE_CONFIG_DIR=os.environ.get("BENCH_CLAUDE_CONFIG", os.path.expanduser("~/.claude")))
        if via == "claustrum":
            command = [*tool.split(), "metaconcert", "reasoning", "text.md", "--language", "en", "--members", str(HERE.parent / ".claude" / "agents")]
        else:
            command = ["claude", "-p", "/metaconcert:metaconcert analyse the document text.md", "--model", MODEL, "--plugin-dir", tool, "--setting-sources", "project",
                       "--no-session-persistence", "--output-format", "json", "--permission-mode", "acceptEdits", "--allowedTools",
                       "Agent", "Read", "Glob", "Grep", "Write", "WebSearch", "WebFetch", "Bash(python3:*)", "Bash(mkdir:*)", "Bash(cat:*)", "Bash(ls:*)", "Bash(rm:*)"]
        run = subprocess.run(command, capture_output=True, text=True, cwd=room, env=env, stdin=subprocess.DEVNULL, timeout=1800)
        pages = sorted(pathlib.Path(home, ".metaconcert", "maps").glob("*.html"))
        if not pages:
            raise RuntimeError(f"no map: exit {run.returncode} {(run.stderr or run.stdout)[-300:]}")
        data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', pages[0].read_text(), re.S)[1])
        cost = sum(float(c) for c in re.findall(r"done, .*?\$([0-9.]+)", run.stderr)) if via == "claustrum" else json.loads(run.stdout).get("total_cost_usd", 0)
    shown = [item for group in ("absent", "agent", "touched", "bends", "facts", "other") for item in data["items"].values() if item["group"] == group]
    answer = "\n\n".join(f"**{item['name']}** {item['claim']}\n{item['text']}" for item in shown)
    return answer, {"cost": round(cost, 3), "notes": data["notes"], "steps": len(data["steps"])}


def answer_case(which, key, arm, n, via, tool):
    out = HERE / "results" / which / key / f"{arm}-{n}.md"
    if out.exists():
        return "already there"
    text = HERE / "cases" / which / key / "text.md"
    if arm == "metaconcert":
        answer, about = metaconcert(text, via, tool)
    else:
        with tempfile.TemporaryDirectory(prefix="bench-") as room:
            shutil.copy(text, pathlib.Path(room, "text.md"))
            answer, cost = claude((PLAIN if arm == "plain" else CAREFUL).format(path="text.md"), tools="Read,Glob,Grep,WebSearch,WebFetch", cwd=room)
            about = {"cost": round(cost, 3)}
    save(out.with_suffix(".about.json"), about)
    save(out, answer + "\n")
    return f"{len(answer.split())} words, ${about['cost']}"


def without_its_own_source(answer, case):
    """The answer without the passages that draw on the very case the text was made from: nobody has that before starting."""
    parts = re.split(r"\n\s*\n(?=\*\*|#|[-*\d])", answer.read_text())
    linked = [n for n, part in enumerate(parts) if "http" in part]
    if not linked:
        return answer.read_text()
    kept = answer.with_suffix(".own.json")
    if not kept.exists():
        prompt = OWN.format(case=case["real_case"], sources="\n".join(sorted({c["source"] for c in case["causes"]})), parts=numbered(parts[n] for n in linked))
        save(kept, [linked[n - 1] for n in claude(prompt, OWN_SCHEMA, model=SECOND)[0]["same"] if 0 < n <= len(linked)])
    return "\n\n".join(part for n, part in enumerate(parts) if n not in load(kept))


def judge_answer(which, key, answer):
    """One neutral list of points for the answer, then both judges look for the causes in it."""
    case, text = load(HERE / "cases" / which / key / "case.json"), (HERE / "cases" / which / key / "text.md").read_text()
    points, causes = answer.with_suffix(".points.json"), len(case["causes"])
    if not points.exists():
        save(points, claude(LIST.format(answer=without_its_own_source(answer, case)), LIST_SCHEMA, model=SECOND)[0]["points"])
    prompt = FOUND.format(text=text, causes=numbered(c["cause"] for c in case["causes"]), points=numbered(load(points)))

    def whole(data):
        return sorted(c["n"] for c in data["causes"]) == list(range(1, causes + 1)) and all(c["verdict"] in ("hit", "near", "miss") for c in data["causes"])

    def judge(who):
        found = answer.with_suffix(f".found-{who}.json")
        if not found.exists():
            data = claude(prompt, FOUND_SCHEMA, model=MODEL if who == "first" else SECOND)[0]
            if not whole(data):
                raise RuntimeError(f"{who} judge left out a cause")
            save(found, data["causes"])

    with concurrent.futures.ThreadPoolExecutor(2) as pair:
        list(pair.map(judge, ("first", "second")))


def judge_points(which, key, judge):
    """What each point is worth, all answers to one case shuffled together."""
    folder, text = HERE / "results" / which / key, (HERE / "cases" / which / key / "text.md").read_text()
    out = folder / f"worth-{judge}.json"
    if out.exists():
        return "already there"
    pool = [(a.stem, n) for a in sorted(folder.glob("*.md")) for n in range(len(load(a.with_suffix(".points.json"))))]
    random.Random(f"{which}-{key}").shuffle(pool)

    def label(part):
        prompt = WORTH.format(text=text, points=numbered(load(folder / f"{stem}.points.json")[n] for stem, n in part))
        whole = lambda d: {p["n"] for p in d["points"]} >= set(range(1, len(part) + 1)) and all(p["label"] in ("useful", "known", "generic", "wrong") for p in d["points"])
        data = claude(prompt, WORTH_SCHEMA, model=MODEL if judge == "first" else SECOND)[0]
        if not whole(data):
            raise RuntimeError(f"{judge} judge left out a point")
        given = {p["n"]: p["label"] for p in data["points"]}
        return [(stem, n, given[place]) for place, (stem, n) in enumerate(part, 1)]

    labels = {}
    with concurrent.futures.ThreadPoolExecutor(4) as parts:
        for found in parts.map(label, [pool[start:start + 30] for start in range(0, len(pool), 30)]):
            for stem, n, given in found:
                labels.setdefault(stem, {})[n] = given
    save(out, {stem: [found[n] for n in sorted(found)] for stem, found in sorted(labels.items())})


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def score(which):
    rows, agree = {}, []
    for folder in sorted((HERE / "results" / which).iterdir()):
        worth = {j: load(folder / f"worth-{j}.json") for j in ("first", "second")}
        row = rows[folder.name] = {}
        for arm in ARMS:
            runs = sorted(p for p in folder.glob(f"{arm}-*.md"))
            if not runs:
                continue
            verdicts = [[load(r.with_suffix(f".found-{j}.json")) for j in ("first", "second")] for r in runs]
            agree += [(a["verdict"] == "hit") == (b["verdict"] == "hit") for first, other in verdicts for a, b in zip(sorted(first, key=lambda c: c["n"]), sorted(other, key=lambda c: c["n"]))]
            labels = [worth[j][r.stem] for r in runs for j in worth]
            row[arm] = {
                "hits": mean(mean(c["verdict"] == "hit" for c in v) for pair in verdicts for v in pair),
                "with_near": mean(mean({"hit": 1, "near": .5, "miss": 0}[c["verdict"]] for c in v) for pair in verdicts for v in pair),
                "noise": mean(mean(label != "useful" for label in found) for found in labels),
                "wrong": mean(mean(label == "wrong" for label in found) for found in labels),
                "points": mean(len(load(r.with_suffix(".points.json"))) for r in runs),
                "cost": mean(load(r.with_suffix(".about.json"))["cost"] for r in runs),
                # What all the answers of this arm find put together: whether asking again would do as well.
                "together": mean(mean(any(c["verdict"] == "hit" for c in same) for same in zip(*(sorted(pair[j], key=lambda c: c["n"]) for pair in verdicts))) for j in (0, 1)),
            }
    print(f"{'':6}" + "".join(f"{arm + ' hits':>18}{'noise':>8}{'points':>8}" for arm in ARMS))
    for key, row in rows.items():
        print(f"{key:6}" + "".join(f"{row[a]['hits']:18.0%}{row[a]['noise']:8.0%}{row[a]['points']:8.1f}" for a in row))
    total = {arm: {k: mean(row[arm][k] for row in rows.values() if arm in row) for k in ("hits", "together", "with_near", "noise", "wrong", "points", "cost")} for arm in ARMS}
    for arm, t in total.items():
        print(f"{arm:12} hits {t['hits']:.0%}  its answers together {t['together']:.0%}  with near {t['with_near']:.0%}  noise {t['noise']:.0%} (wrong {t['wrong']:.0%})  points {t['points']:.1f}  ${t['cost']:.2f}")
    gains = [row["metaconcert"]["hits"] - row["plain"]["hits"] for row in rows.values()]
    dice = random.Random(7)
    draws = sorted(mean(dice.choices(gains, k=len(gains))) for _ in range(10000))
    low, high, behind = draws[500], draws[9499], sum(g < 0 for g in gains)
    extra = total["metaconcert"]["noise"] - total["plain"]["noise"]
    if which.endswith("-clues"):
        checks = {"at most 5 points fewer hits": mean(gains) >= -.05, "noise at most 5 points more": extra <= .05}
    else:
        checks = {"at least 15 points more hits, interval above zero": mean(gains) >= .15 and low > 0, "behind in at most two cases": behind <= 2, "noise at most 5 points more": extra <= .05}
    print(f"gain {mean(gains):+.0%} [{low:+.0%}, {high:+.0%}], behind in {behind} of {len(gains)}, noise {extra:+.0%}, judges agree on {mean(agree):.0%} of the causes")
    for name, passed in checks.items():
        print(f"  {'yes' if passed else 'NO '} {name}")
    save(HERE / "results" / f"{which}.json", {"cases": rows, "total": total, "gain": mean(gains), "interval": [low, high], "behind": behind, "judges_agree": mean(agree), "checks": checks, "passed": all(checks.values())})
    print("PASSED" if all(checks.values()) else "NOT PASSED")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["cases", "run", "judge", "score"])
    parser.add_argument("which", choices=list(CASES))
    parser.add_argument("--via", choices=["claustrum", "plugin"], default="plugin")
    parser.add_argument("--tool", default=str(HERE.parent), help="the plugin's folder, or the command that starts Claustrum")
    parser.add_argument("--arms", nargs="*", default=list(ARMS), choices=list(ARMS))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--times", type=int, help="answers per case, instead of the protocol's own number")
    args = parser.parse_args()
    keys = [case[0] for case in CASES[args.which]]
    if args.step == "cases":
        jobs = [(case[0], lambda case=case: write_case(args.which, *case)) for case in CASES[args.which]]
    elif args.step == "run":
        jobs = [(f"{key} {arm}-{n}", lambda key=key, arm=arm, n=n: answer_case(args.which, key, arm, n, args.via, args.tool)) for key in keys for arm in args.arms for n in range(1, (args.times or ARMS[arm]) + 1)]
    elif args.step == "judge":
        jobs = [(f"{key} {a.stem}", lambda key=key, a=a: judge_answer(args.which, key, a)) for key in keys for a in sorted((HERE / "results" / args.which / key).glob("*.md"))]
        if side_by_side(jobs, args.workers):
            sys.exit(1)
        jobs = [(f"{key} {judge} judge", lambda key=key, judge=judge: judge_points(args.which, key, judge)) for key in keys for judge in ("first", "second")]
    else:
        return score(args.which)
    sys.exit(1 if side_by_side(jobs, args.workers) else 0)


if __name__ == "__main__":
    main()
