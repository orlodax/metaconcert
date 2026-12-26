#!/usr/bin/env python3
"""Turn a reasoning run into a map a person can look at.

  map.py folder    prints a private folder for whatever this run has to save
  map.py collect   writes what the readers returned to one file, for mc-mapper
  map.py draw      merges mc-mapper's map with those texts into one HTML page and
                   prints the written report; then deletes that folder

The texts come verbatim from the members' own transcripts: nobody retypes them.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # this folder is copied by hand into ~/.claude
from conversation import find_transcript, private_folder, rows  # noqa: E402

READERS = {"mc-explorer": None, "mc-premortem": None, "mc-ordinary-day": None, "mc-groundwork": None, "mc-precedent": None, "mc-critic": None, "mc-bias-reader": "bends", "mc-verifier": "facts"}
GROUPS = ("absent", "agent", "touched", "bends", "facts", "other")

# The fixed sentences, shared with Claustrum's own version of this script. `author` replaces the ones that say "you" when the text is somebody else's.
WORDS = json.loads(Path(__file__).with_name("words.json").read_text(encoding="utf-8"))


def final_text(entries):
    said = [b for row in entries if row.get("type") == "assistant" for b in row["message"].get("content") or []]
    handed = [b["input"].get("message", "") for b in said if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"]
    spoken = [b["text"] for b in said if b.get("type") == "text" and b["text"].strip()]
    return (handed or spoken or [""])[-1]


def outputs(session, live):
    """The latest output of each member: since the last split, or ever in a live run."""
    found = []
    for meta in (find_transcript(session).with_suffix("") / "subagents").glob("agent-*.meta.json"):
        kind = json.loads(meta.read_text(encoding="utf-8")).get("agentType", "").rpartition(":")[2]  # a plugin puts its name before
        log = meta.with_name(meta.name.replace(".meta.json", ".jsonl"))
        if kind.startswith("mc-") and log.exists():
            entries = list(rows(log))
            text = final_text(entries)
            if text:
                found.append((entries[0].get("timestamp", ""), kind, text))
    found.sort()
    splits = [when for when, kind, _ in found if kind == "mc-splitter"]
    since = "" if live or not splits else splits[-1]
    return {kind: text for when, kind, text in found if when >= since}


def outputs_from(folder):
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(folder.glob("mc-*.md"))}


ID = r"[A-Z]\d{1,2}"
# **E1. claim** - why, **E1.** **claim**, ### E1. claim, E1) claim; with a dash after the id only where the line is set out as a title.
START = re.compile(rf"^ {{0,3}}(?:[-*+] +)?(?:(?:\#{{1,6}} +)?(\*\*)?({ID})(\*\*)?[.:)](?!\d)|(?:\#{{1,6}} +(\*\*)?|(\*\*))({ID})(\*\*)? *[-–—])(.*)$")
HEADING = re.compile(rf"^ {{0,3}}#{{2,3}} +[*_]*(?!{ID}\b)([^\n:]+?)[*_ ]*(?::(.*))?$")
LABEL = re.compile(rf"^[-+|* #_`]*({ID})[\s*_`.,:|()\[\]–—-]+(absent|touched|covered)\b[\s*_`.,:()\[\]–—-]*(?:by +)?(?:the +)?(human|agent)?", re.I)
CLAIM = re.compile(r"^\W*(K\d{1,3})\b", re.M)
ASIDE = ("FIRST", "DROPPED", "HOLDS", "NOT CHECKED", "WALK", "DAYS", "GROUND")  # sections that name findings and hold none


def something(text):
    return not re.fullmatch(r"\W*(?:(?:none|nothing|n/a|no|nessun[oaie]?|niente|nulla)\b\W*)?", text or "", re.I)


def sections(text):
    """Every section under its heading, upper case; "" is what stands above the first one."""
    result, title = {"": ""}, ""
    for line in text.splitlines():
        hit = HEADING.match(line)
        if hit:
            title = hit[1].strip().upper()
            result[title] = (hit[2] or "").strip()
        else:
            result[title] += "\n" + line
    return {name: body.strip() for name, body in result.items()}


def claim_of(rest, bold):
    """The bold sentence and what follows it; with nothing in bold, the whole line."""
    rest = rest.strip()
    if bold and rest.startswith("**"):
        bold, rest = False, rest[2:].lstrip()
    if not bold and rest.startswith("**"):
        bold, rest = True, rest[2:]
    if bold and "**" in rest:
        claim, _, after = rest.partition("**")
        return claim.strip(), after.strip()
    return rest.strip(" *"), ""


def findings_of(text):
    result = {}
    for title, body in sections(text).items():
        if title in ASIDE:
            if title == "FIRST":
                break
            continue
        key = None
        for line in body.splitlines():
            hit = START.match(line)
            if hit:
                key = hit[2] or hit[6]
                claim, after = claim_of(hit[8], (hit[1] or hit[4] or hit[5]) and not (hit[3] or hit[7]))
                result[key] = {"claim": claim, "text": after, "must": title == "MUST BE TRUE"}
            elif key:
                result[key]["text"] += "\n" + line
    for key, item in list(result.items()):
        text = item["text"].strip()
        if not item["claim"]:  # alone on the line after its number
            claim, _, text = text.partition("\n")
            item["claim"] = claim.strip(" *")
        item["text"] = re.sub(r"^[-–—] *", "", text.strip())
        if not item["claim"]:
            del result[key]
    return result


def garbled(text):
    """True when it names a finding, or starts one, that could not be read."""
    known, parts = findings_of(text), sections(text)
    named = re.findall(rf"\b{ID}\b", parts.get("FIRST", ""))
    letters = {key[0] for key in [*known, *named]}
    bodies = "\n".join(body for title, body in parts.items() if title not in ASIDE)
    started = [key for key in re.findall(rf"^\W*({ID})\b", bodies, re.M) if key[0] in letters]
    return any(key not in known for key in named + started)


def coverage_of(text):
    result, key = {}, None
    for line in text.splitlines():
        hit = LABEL.match(line)
        if hit:
            key = hit[1]
            if key in result and result[key][0] != "covered":
                key = None  # labelled twice: it keeps the label under which the human will look at it again
                continue
            result[key] = (hit[2].lower(), (hit[3] or "-").lower(), "")
        elif re.match(r"^ {0,3}#{1,6} ", line):
            key = None
        elif key:
            result[key] = (*result[key][:2], f"{result[key][2]}\n{line}".strip("\n"))
    return {key: (label, who, proof.strip()) for key, (label, who, proof) in result.items()}


def checkable(split):
    """The numbers of the claims somebody else could settle: against sources, and in a repository. A tag nobody can read counts as the first."""
    text = sections(split).get("CLAIMS", "")
    public, repo = set(), set()
    items = [(hit[1], hit.start()) for hit in CLAIM.finditer(text)] or ([("", 0)] if something(text) else [])
    for n, (claim, start) in enumerate(items):
        tags = " ".join(re.findall(r"\[[^\[\]\n]*\]", text[start:items[n + 1][1] if n + 1 < len(items) else None]))
        if re.search(r"\brepo", tags, re.I):
            repo.add(claim)
        if re.search(r"\bpub", tags, re.I) or not re.search(r"\b(?:repo|aut)", tags, re.I):
            public.add(claim)
    return public, repo


def group(kind, label, who):
    if kind in READERS and READERS[kind]:
        return READERS[kind]
    if label in ("touched", "covered") and who == "agent":
        return "agent"  # only the human's own words cover a point, whatever the label says
    return label if label in ("absent", "touched", "covered") else "other"


def gather(found):
    coverage = coverage_of(found.get("mc-comparer", ""))
    everything, first = {}, []
    for kind in [*(k for k in READERS if k in found), *(k for k in found if k not in READERS)]:
        if kind in ("mc-splitter", "mc-comparer", "mc-mapper"):
            continue
        text, ids = found[kind], {}
        for key, item in findings_of(text).items():
            # Two readers can use the same letter; the comparer's label belongs to the one that used it first.
            ids[key], n = key, 2
            while ids[key] in everything:
                ids[key], n = f"{key}-{n}", n + 1
            label, who, proof = coverage.get(key, ("", "-", "")) if ids[key] == key else ("", "-", "")
            everything[ids[key]] = {**item, "reader": kind, "group": group(kind, label, who), "proof": proof}
        first += [ids[k] for k in re.findall(rf"\b{ID}\b", sections(text).get("FIRST", "")) if k in ids][:1]
    return everything, [k for k in first if everything[k]["group"] != "covered"]


def collect(found):
    split = sections(found.get("mc-splitter", ""))
    blocks = [f"### {name}\n{split[name]}" for name in ("PROBLEM", "IDEA", "STATUS", "REASONS") if split.get(name)]
    everything, _ = gather(found)
    blocks.append("### FINDINGS")
    for key, item in everything.items():
        blocks.append(f"**{key}. {item['claim']}** (reader: {item['reader'][3:]}{', condition' if item['must'] else ''})\n{item['text']}\n{item['proof']}".strip())
    return "\n\n".join(blocks) + "\n"


def drawn(found, everything):
    hit = re.search(r"\{.*\}", found.get("mc-mapper", ""), re.S)
    if not hit:
        sys.exit("mc-mapper returned no map: run it again, or write the report without one")
    plan = json.loads(hit[0])
    steps = {s["id"] for s in plan["steps"]}
    for key, item in everything.items():
        given = plan["findings"].get(key) or {}
        if not given.get("name") or given.get("step") not in steps:
            print(f"warning: the map left out or misplaced {key}", file=sys.stderr)
        item["name"] = given.get("name") or item["claim"]
        item["step"] = given["step"] if given.get("step") in steps else plan["steps"][0]["id"]
    plan["same"] = [p for p in plan.get("same") or [] if len(p) == 2 and all(k in everything for k in p)
                    and everything[p[0]]["reader"] != everything[p[1]]["reader"]]
    return plan


def clean(text):
    """Turn numbers are for the members; on the page the script says who spoke."""
    lines = []
    for line in text.splitlines():
        if line.lstrip().startswith(">"):
            line = line.replace("**", "").replace('\\"', '"')
        else:
            line = re.sub(r"\s*(?:\b(?:in|nel|at|from|da)\s+)?[\[(][UA]\d+[\])]", "", line)
        lines.append(re.sub(r"\b(?:affermazione|claim) K\d+, *", "", line))
    return "\n".join(lines).strip()


def gaps(found, everything, words):
    """What this run could not say: sentences about the whole, sentences for one heading, and whether an empty "not considered" means anything."""
    whole, under = [], {"bends": [], "facts": []}
    add = lambda kind, text: under[READERS[kind]].append(text) if READERS.get(kind) else whole.append(text)
    public, repo = checkable(found.get("mc-splitter", ""))
    split = sections(found.get("mc-splitter", ""))
    for kind in READERS:
        text = found.get(kind, "")
        own, parts, spoiled = [i for i in everything.values() if i["reader"] == kind], sections(text), garbled(text)
        listed = set(re.findall(r"\bK\d{1,3}\b", parts.get("NOT CHECKED", "")))
        left = bool(listed & (public | repo)) if listed else something(parts.get("NOT CHECKED"))
        answered = own or (any(title and title not in ASIDE for title in parts) and not (left and not something(parts.get("HOLDS"))))
        if spoiled:
            add(kind, words["unread"])
        elif kind == "mc-verifier" and not text and split.get("CLAIMS") and not public:
            under["facts"].append(words["norepo" if repo else "uncheckable"])
        elif not answered:
            add(kind, words["missing"][kind])
        elif left:
            under["facts"].append(words["unchecked"])
    blind = [k for k, i in everything.items() if not READERS.get(i["reader"])]
    labelled = coverage_of(found.get("mc-comparer", ""))
    if blind and not any(k in labelled for k in blind):
        whole.append(words["missing"]["mc-comparer"])
    if any(re.match(r"\W*LEAK\b", text) for text in (split.get("LEAK CHECK", ""), found.get("mc-explorer", ""))):
        whole.append(words["leaked"])
    return whole, under, bool(blind) and all(k in labelled for k in blind)


def report(plan, everything, first, words, agent, whole, under, compared):
    name = lambda k: everything[k]["name"]
    out = [f"## Metaconcert · {plan['title']}", "",
           f"**{words['problem']}:** {plan['steps'][0]['text']}", "", f"**{words['idea']}:** {plan['idea']}", ""]
    for text in whole:
        out += [text, ""]
    if first:
        out += [f"**{words['start']}:** " + "; ".join(name(k) for k in first), ""]
    for key in GROUPS:
        members = [k for k, i in everything.items() if i["group"] == key]
        if not members and (key in ("agent", "other") or key in ("absent", "touched") and not compared):
            continue  # an empty "not considered" when nothing was compared would say the opposite of what happened
        out.append(f"### {words[key].format(agent=agent)}")
        out += [f"- **{name(k)}{'' if name(k)[-1] in '?!.' else '.'}** {everything[k]['claim']}" for k in members]
        out += under.get(key) or ([] if members else [words["none"]])
        out.append("")
    for a, b in plan["same"]:
        out += [words["same"].format(a=f"«{name(a)}»", b=f"«{name(b)}»"), ""]
    done = [name(k) for k, i in everything.items() if i["group"] == "covered"]
    if done:
        out += [f"**{words['covered']}:** " + "; ".join(done), ""]
    return "\n".join(out + [words["close"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("folder", "collect", "draw"))
    parser.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID"), help="default: this one")
    parser.add_argument("--from", dest="folder", type=Path, help="read mc-<member>.md files here instead")
    parser.add_argument("--live", action="store_true", help="also use readers that did not run again since the last split")
    parser.add_argument("--not-mine", action="store_true", help="the text was not written by the person reading the map")
    parser.add_argument("--lang", default="en", help="it or en; any other language gets English headings")
    parser.add_argument("--agent-name", default="Claude")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    private = private_folder(os.environ.get("CLAUDE_CODE_SESSION_ID"))
    if args.step == "folder":
        return print(private)
    if not args.folder and not args.session:
        parser.error("no session id: pass --session or --from")
    found = outputs_from(args.folder) if args.folder else outputs(args.session, args.live)
    everything, first = gather(found)
    if not everything:
        sys.exit("no findings to draw")

    if args.step == "collect":
        out = args.out or private / "collected.md"
        out.write_text(collect(found), encoding="utf-8")
        out.chmod(0o600)
        print(f"{out}\n{len(everything)} findings")
        return

    lang = args.lang[:2].lower() if args.lang[:2].lower() in WORDS else "en"
    words = {**WORDS[lang], **(WORDS[lang]["author"] if args.not_mine else {})}
    whole, under, compared = gaps(found, everything, words)
    plan = drawn(found, everything)
    for item in everything.values():
        if item["must"]:
            item["claim"] = f"{words['must']} {item['claim'][:1].lower()}{item['claim'][1:]}"
        item["text"], item["proof"] = clean(item["text"]), clean(item["proof"])
    now, maps = datetime.datetime.now(), Path.home() / ".metaconcert" / "maps"
    names = (f"{now:%Y-%m-%d-%H%M}{n}.html" for n in ("", *(f"-{i}" for i in range(2, 100))))  # never over another map of the same minute
    out = args.out or next(maps / name for name in names if not (maps / name).exists())
    page = {**plan, "map": out.stem, "items": everything, "first": first, "agent": args.agent_name, "lang": lang, "notes": [*whole, *under["bends"], *under["facts"]],
            "titles": {k: words[k].format(agent=args.agent_name) for k in ("left", "right", "covered", *GROUPS, *(("you", "open", "taken") if args.not_mine else ()))}}
    out.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    template = Path(__file__).with_name("map.html").read_text(encoding="utf-8")
    out.write_text(template.replace("__DATA__", json.dumps(page, ensure_ascii=False).replace("<", "\\u003c")), encoding="utf-8")
    out.chmod(0o600)
    print(f"{out}\n")
    print(report(plan, everything, first, words, args.agent_name, whole, under, compared))
    shutil.rmtree(private, ignore_errors=True)


if __name__ == "__main__":
    main()
