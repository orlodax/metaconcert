#!/usr/bin/env python3
"""Turn a reasoning run into a map a person can look at.

  map.py collect   writes what the readers returned to one file, for mc-mapper
  map.py draw      merges mc-mapper's map with those texts into one HTML page and
                   prints the written report

The texts come verbatim from the members' own transcripts: nobody retypes them.
"""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True  # this folder is copied by hand into ~/.claude
from conversation import find_transcript, rows  # noqa: E402

READERS = {"mc-explorer": None, "mc-critic": None, "mc-bias-reader": "bends", "mc-verifier": "facts"}
GROUPS = ("absent", "agent", "touched", "bends", "facts", "other")

WORDS = {
    "it": {
        "problem": "Problema", "idea": "Idea", "start": "Parti da", "covered": "Già affrontati",
        "left": "Che cosa non hai visto", "right": "Dove non regge",
        "absent": "Non l'avevi considerato", "agent": "L'ha detto solo {agent}",
        "touched": "L'hai toccato e lasciato lì", "bends": "Il ragionamento si piega",
        "facts": "Non torna con i fatti", "other": "Altri rilievi",
        "must": "Perché l'idea regga:",
        "none": "Questi lettori non hanno trovato niente qui. Non vuol dire che non ci sia niente.",
        "same": "Due lettori che non si vedevano hanno indicato lo stesso punto: {a} e {b}. "
                "Sono modelli simili, quindi conta poco e non è una prova.",
        "close": "Se vuoi, dimmi quali non avevi visto, quali sapevi già, quali sono fuori tema, "
                 "e quali ti hanno fatto cambiare qualcosa: bastano i nomi, o i pulsanti nella mappa.",
        "missing": "Manca una parte: {who} non ha risposto.",
    },
    "en": {
        "problem": "Problem", "idea": "Idea", "start": "Start from", "covered": "Already dealt with",
        "left": "What you did not see", "right": "Where it does not hold",
        "absent": "You had not considered it", "agent": "Only {agent} said it",
        "touched": "You touched it and left it there", "bends": "The reasoning bends",
        "facts": "Does not match the facts", "other": "Other findings",
        "must": "For the idea to hold:",
        "none": "These readers found nothing here. That does not mean nothing is there.",
        "same": "Two readers who could not see each other made the same point: {a} and {b}. "
                "They are similar models, so it counts for a little and proves nothing.",
        "close": "If you like, tell me which you had not seen, which you knew, which are beside the point, "
                 "and which changed something: the names are enough, or the buttons in the map.",
        "missing": "One part is missing: {who} did not answer.",
    },
}

ABOUT_THE_AUTHOR = {  # the text is somebody else's, so nothing on the page says "you"
    "it": {"left": "Che cosa l'autore non ha visto", "absent": "L'autore non l'ha considerato",
           "touched": "L'autore l'ha toccato e lasciato lì"},
    "en": {"left": "What the author did not see", "absent": "The author had not considered it",
           "touched": "The author touched it and left it there"},
}


def final_text(entries):
    said = [b for row in entries if row.get("type") == "assistant" for b in row["message"].get("content") or []]
    handed = [b["input"].get("message", "") for b in said if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback"]
    spoken = [b["text"] for b in said if b.get("type") == "text" and b["text"].strip()]
    return (handed or spoken or [""])[-1]


def outputs(session, live):
    """The latest output of each member: since the last split, or ever in a live run."""
    found = []
    for meta in (find_transcript(session).with_suffix("") / "subagents").glob("agent-*.meta.json"):
        kind = json.loads(meta.read_text(encoding="utf-8")).get("agentType", "")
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


def sections(text):
    parts = re.split(r"^### +(.+?) *$", text, flags=re.M)
    return {parts[i].strip().upper(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def findings_of(text):
    result = {}
    for title, body in sections(text).items():
        starts = list(re.finditer(r"^(?:[-*] )?\*\*([A-Z]\d+)\. *(.+?)\*\*", body, re.M))
        for n, hit in enumerate(starts):
            end = starts[n + 1].start() if n + 1 < len(starts) else len(body)
            rest = body[hit.end():end].strip()
            result[hit[1]] = {"claim": hit[2].strip(), "text": re.sub(r"^[-–—] *", "", rest),
                              "must": title == "MUST BE TRUE"}
    return result


def coverage_of(text):
    result = {}
    body = sections(text).get("COVERAGE", "")
    heads = list(re.finditer(r"^#### +(.+)$", body, re.M))
    for n, head in enumerate(heads):
        words = re.sub(r"[*`,:]", " ", head[1]).split()
        end = heads[n + 1].start() if n + 1 < len(heads) else len(body)
        if len(words) > 1:
            result[words[0].rstrip(".")] = (words[1].lower(), (words[2:] or ["-"])[0].lower(), body[head.end():end].strip())
    return result


def group(kind, label, who):
    if kind in READERS and READERS[kind]:
        return READERS[kind]
    if label == "touched":
        return "agent" if who == "agent" else "touched"
    return label if label in ("absent", "covered") else "other"


def gather(found):
    coverage = coverage_of(found.get("mc-comparer", ""))
    everything, first = {}, []
    for kind, text in found.items():
        if kind in ("mc-splitter", "mc-comparer", "mc-mapper"):
            continue
        for key, item in findings_of(text).items():
            label, who, proof = coverage.get(key, ("", "-", ""))
            everything[key] = {**item, "group": group(kind, label, who), "proof": proof}
        first += [k for k in re.findall(r"\b[A-Z]\d+\b", sections(text).get("FIRST", "")) if k in everything][:1]
    return everything, [k for k in first if everything[k]["group"] != "covered"]


def collect(found):
    split = sections(found.get("mc-splitter", ""))
    blocks = [f"### {name}\n{split[name]}" for name in ("PROBLEM", "IDEA", "STATUS", "REASONS") if split.get(name)]
    everything, _ = gather(found)
    blocks.append("### FINDINGS")
    for kind, text in found.items():
        for key in findings_of(text) if kind not in ("mc-splitter", "mc-comparer", "mc-mapper") else ():
            item = everything[key]
            blocks.append(f"**{key}. {item['claim']}** (reader: {kind[3:]}{', condition' if item['must'] else ''})\n{item['text']}\n{item['proof']}".strip())
    return "\n\n".join(blocks) + "\n"


def drawn(found, everything):
    text = sections(found.get("mc-mapper", "")).get("MAP", "")
    hit = re.search(r"\{.*\}", text, re.S)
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
    plan["same"] = [p for p in plan.get("same") or [] if len(p) == 2 and all(k in everything for k in p)]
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


def report(plan, everything, first, words, agent):
    name = lambda k: everything[k]["name"]
    out = [f"## Metaconcert · {plan['title']}", "",
           f"**{words['problem']}:** {plan['steps'][0]['text']}", "", f"**{words['idea']}:** {plan['idea']}", ""]
    if first:
        out += [f"**{words['start']}:** " + "; ".join(name(k) for k in first), ""]
    for key in GROUPS:
        members = [k for k, i in everything.items() if i["group"] == key]
        if key in ("agent", "other") and not members:
            continue
        out.append(f"### {words[key].format(agent=agent)}")
        out += [f"- **{name(k)}{'' if name(k)[-1] in '?!.' else '.'}** {everything[k]['claim']}" for k in members] or [words["none"]]
        out.append("")
    for a, b in plan["same"]:
        out += [words["same"].format(a=f"«{name(a)}»", b=f"«{name(b)}»"), ""]
    done = [name(k) for k, i in everything.items() if i["group"] == "covered"]
    if done:
        out += [f"**{words['covered']}:** " + "; ".join(done), ""]
    return "\n".join(out + [words["close"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("collect", "draw"))
    parser.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID"), help="default: this one")
    parser.add_argument("--from", dest="folder", type=Path, help="read mc-<member>.md files here instead")
    parser.add_argument("--live", action="store_true", help="also use readers that did not run again since the last split")
    parser.add_argument("--not-mine", action="store_true", help="the text was not written by the person reading the map")
    parser.add_argument("--lang", default="en", help="it or en; any other language gets English headings")
    parser.add_argument("--agent-name", default="Claude")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not args.folder and not args.session:
        parser.error("no session id: pass --session or --from")
    found = outputs_from(args.folder) if args.folder else outputs(args.session, args.live)
    everything, first = gather(found)
    if not everything:
        sys.exit("no findings to draw")

    if args.step == "collect":
        out = args.out or Path(tempfile.mkdtemp(prefix="metaconcert-")) / "collected.md"
        out.write_text(collect(found), encoding="utf-8")
        out.chmod(0o600)
        print(f"{out}\n{len(everything)} findings")
        return

    lang = args.lang[:2].lower() if args.lang[:2].lower() in WORDS else "en"
    words = {**WORDS[lang], **(ABOUT_THE_AUTHOR[lang] if args.not_mine else {})}
    plan = drawn(found, everything)
    for item in everything.values():
        if item["must"]:
            item["claim"] = f"{words['must']} {item['claim'][:1].lower()}{item['claim'][1:]}"
        item["text"], item["proof"] = clean(item["text"]), clean(item["proof"])
    page = {**plan, "items": everything, "first": first, "agent": args.agent_name, "lang": lang,
            "titles": {k: words[k].format(agent=args.agent_name) for k in ("left", "right", "covered", *GROUPS)}}
    now = datetime.datetime.now()
    out = args.out or Path.home() / ".metaconcert" / "maps" / f"{now:%Y-%m-%d-%H%M}.html"
    out.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    template = Path(__file__).with_name("map.html").read_text(encoding="utf-8")
    out.write_text(template.replace("__DATA__", json.dumps(page, ensure_ascii=False).replace("<", "\\u003c")), encoding="utf-8")
    out.chmod(0o600)
    print(f"{out}\n")
    for kind in READERS:
        if kind not in found:
            print(words["missing"].format(who=kind) + "\n")
    print(report(plan, everything, first, words, args.agent_name))


if __name__ == "__main__":
    main()
