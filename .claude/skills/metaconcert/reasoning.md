# The reasoning path

For ideas, plans, conversations and texts. It answers two questions about a piece
of reasoning: **what did the author not see**, and **where does the argument
bend**. The author is usually the human you are talking to.

    split -> read (explorer, critic, precedent, premortem, ordinary day, groundwork,
    bias reader, verifier: parallel, blind) -> compare -> draw -> report -> ledger

The two questions need opposite treatment, which is why no single reader answers
both. Whoever reads the reasons follows them, so what is missing only shows up
against someone who never saw them. A bias is in the reasons, so someone has to
read them. And two harmless details that are fatal together do not survive a
summary, so someone has to read the whole text for what will happen, not for what
it argues. What the text never mentions needs readers of its own, who
report only the silences: one asks the people, one looks at what it all stands on.

You are still the DIRECTOR. In a conversation you are also one of the authors
under examination: the agent's turns are yours. Do not defend them, do not answer
the findings, do not add your own.

---

## START WITHOUT ASKING

Nothing here waits for a go-ahead, and the human is never asked to separate the
problem from the idea from the reasons: `mc-splitter` does that. Say in one line
what is being examined, and go. Ask only when you cannot tell WHICH text is meant.

Members: every `mc-*` file whose MEMBRANE says `domain: reasoning`, in the project's
`.claude/agents/` or in the `agents` folder that came with this skill; the project
wins. Installed as a plugin, those are started as `metaconcert:mc-<name>`: use the
name your list of agents shows. `domain: any` members belong to the diagnosis path and do
not run here. A new `domain: reasoning`, `phase: read` member joins on its own.

## 1. THE SOURCE IS A FILE

Members get the source as a path, never as your retelling.

- **This conversation, or text pasted into it** - run
  `python3 <this skill's folder>/scripts/conversation.py`. It writes the turns
  verbatim, `[[U<n>]]` for the human and `[[A<n>]]` for the agent, and prints the
  path; with `--out <file>` it writes in the session's scratch folder, if there is
  one. It still holds what a compaction removed from your context. For pasted
  text, name that text as the `focus`.
- **An earlier conversation** - the same script with `--session <id>`. After a
  `/clear` the current id is a new one: the conversation before it is an earlier one.
- **A text, Markdown or PDF file** - its own path.
- **Word, PowerPoint, an email, an online document** - convert it to text with a
  converter where one exists, in the folder that `map.py folder` prints. If you had to copy
  it out yourself, say so in the report: the copy is not mechanical.
- **Too long to read whole** - bound it, and say to what.

If the script fails, or its turn count is plainly too low, say so and ask for the
file `/export` writes. The transcript's format is internal to Claude Code and can
change. Never write the conversation from memory.

## 2. WHO GETS WHAT

| Member | You pass | Runs when |
|---|---|---|
| `mc-splitter` | path of the source, `focus` if any, `leaked` on a second try | always, first |
| `mc-explorer` | PROBLEM, CONSTRAINTS | always |
| `mc-critic` | KIND, PROBLEM, CONSTRAINTS, IDEA | always |
| `mc-precedent` | KIND, PROBLEM, CONSTRAINTS, IDEA | always |
| `mc-premortem` | path of the source | always |
| `mc-ordinary-day` | path of the source | always |
| `mc-groundwork` | path of the source | always |
| `mc-bias-reader` | path of the source | always |
| `mc-verifier` | CLAIMS, IDEA, repository path if the idea changes this repository | there is a [repo] or [public] claim, or a repository |
| `mc-comparer` | path of the source, the output of the explorer, the critic, the precedent, the premortem, the ordinary day and the groundwork | after those six |
| `mc-mapper` | path of the collected findings | last, when every other member is back |

Every prompt also carries `language`: the one the human is writing in. Copy the
splitter's sections verbatim and send nothing else: not that an idea exists (to
the explorer), not that the author has reasons (to the critic), not what you
expect any of them to find. Of IDEA send the numbered lines only, whatever else
the splitter wrote there. STATUS goes to no reader: whoever knows a proposal came
from an agent, or was never answered, judges the proposer.

Before sending PROBLEM and CONSTRAINTS, read the first word of the splitter's LEAK
CHECK. If it is `LEAK`, dispatch the splitter once more on the same input with
`leaked: yes` and nothing else about it. Still `LEAK`: go on, the report will say it.

A reader not in this table gets what its own `receives` list names, from the
splitter's sections or the source.

Dispatch the readers together, in one message. Start `mc-comparer` as soon as the
six whose output it takes are back; do not wait for the others.

If the splitter returns `NO IDEA`, say in one line that there is nothing to
examine yet, and stop. If a member fails, its part is missing: say which question
went unanswered. Never fill it in yourself.

## 3. THE MAP AND THE REPORT

The human gets a map they can look at and a short report with the same names. The
ids (`E1`, `C2`, turn and claim numbers) are for the members: none reaches the
human, in the report or in anything you say about it.

1. `python3 <this skill's folder>/scripts/map.py collect` takes what the readers
   returned, verbatim, from their own transcripts and prints a path.
2. Dispatch `mc-mapper` with that path (`collected`) and `language`. It names each
   finding and attaches it to the step of the reasoning it touches.
3. `python3 <this skill's folder>/scripts/map.py draw --lang <it|en>` prints the path
   of the page and, under it, the report. Add `--not-mine` when the human did not
   write the text.
4. Show the page with the tool the harness has for showing an HTML file to the
   human; with none, give its path to open in a browser. Never publish it: it holds
   their words. It stays in `~/.metaconcert/maps/` until they delete it.
5. **Paste the printed report as it is**, last thing in your message. It starts with
   the exact line `## Metaconcert ·` and a subject: `conversation.py` removes reports
   from later extractions by that line, so members never read one.

You do not reword, merge, soften, rank, summarise or answer what is printed. One
change, and no other: translate the headings and fixed sentences when the language
is neither Italian nor English.

What it holds: the problem and the idea, which the human corrects by just saying so;
what to start from; then the findings by kind - not considered, said only by the
agent, touched and left there, where the reasoning bends, what does not match the
facts - and what was already dealt with. Said only by the agent means it was on the
human's screen and they never took it up; whether they saw it, only they can say.
Nothing under a heading means these readers found nothing, never that the reasoning
is sound.

The texts, the quotes and the references are in the page. If the human asks for one
here, give it verbatim. The members' other sections (LEAK CHECK, DROPPED, HOLDS)
only on request.

No conclusion of yours, no "overall". If the human then asks what you think, answer
as you would in any conversation, outside the report. The invitation to mark the
findings is printed with it: once, never chase it.

If the script cannot find the members' outputs, save each one as `mc-<member>.md` in
the folder that `map.py folder` prints, and pass `--from <folder>`. If the map cannot be made at
all, write the report by hand in the same order: a short name, the bold sentence,
and the quote.

## 4. LIVE, WHILE CHATTING

"Use metaconcert on what I tell you while we chat" turns it on until the human
turns it off. Say once that it is on, how to stop it, and that every message with
new substance starts several agents.

Answer each message as you normally would. Beside that, in the background:

- **Only when a message carries something new to examine:** a claim, a decision, a
  proposal, a reason. Not a question, a command, an "ok".
- Extract again, then run the splitter with `previous-split` (its own last output)
  and `new-from` (the first turn not yet examined).
- **A reader runs again only when its own input changed**, by the splitter's
  CHANGED section: explorer on PROBLEM, critic and precedent on PROBLEM or IDEA,
  verifier on CLAIMS, bias reader, premortem, ordinary day and groundwork on REASONS or IDEA, with `new-from`. The comparer runs on
  what is new.
- If a new message arrives while a pass is running, let it finish and take
  everything since in the next one. Never two passes at once.

Report when the pass returns, under the same heading, at the end of your message,
and keep it short, with no map: in full, the finding each reader gave under FIRST
unless it is `covered`; of the others, how many and a few words each. The rest on
request. Drop a finding only when one already shown says the same thing. Nothing
new: say nothing about it, or one line if you must send a message.

When the human turns it off, offer the map of the whole once: `collect` and `draw`
with `--live`, which also takes readers that did not run again in the last pass.

## 5. AFTERWARDS

`draw` has deleted the folder with their words. Delete what you saved anywhere else, not
the map. Append one row to
`~/.metaconcert/reasoning.md` (create it with its header if missing). It lives
outside any repository because the material is often private and because members
can read the tree. No quotes, no names: counts, and as subject `map` with the name of the
map's file without `.html`, then a neutral word or two.

    | date | kind | subject | members run | absent / agent only / touched / covered | marks | not matching | leak | not seen | known | beside | changed something | later |

The last five come from the human; `-` until they say. `later` is for when
they come back: the change was right, was wrong, or a problem nobody had raised. **`not seen`
findings that changed something** are the one number that says whether this works.
A run where everything was `known` or `beside the point` is a result too: record it.

**When they mark the findings** - in words, or with the text the map's button copies, in this
chat or in a new one days later:

- Write the numbers in the row of that map, in `not seen`, `known`, `beside` and `changed
  something`, and touch nothing else in the file. The copied text ends with the row and the
  numbers; from words, count them. `changed something` also says how many of those they had not
  seen: `2 (1 not seen)`. Marks sent again for the same map replace the earlier ones.
- No row names that map: use the one of its date, if it is the only one. Otherwise say that there
  is none, and write nothing.
- Say in one line what you recorded. Then go on from the findings they had not seen, or that
  changed something, as in any conversation. Do not argue for the ones they set aside, and do not
  ask about the ones they left unmarked.

## WHAT IT CANNOT DO

- Members are the same kind of model. What none of them can see, no report shows.
  An empty section means these readers found nothing, not that nothing is there.
- No observation settles who is right about an idea, so nobody is declared right.
- The split is a judgement made by a model. If the problem was read wrongly,
  everything the explorer says is about another problem: that is why it is shown
  first.
- Explorer, critic and precedent hold no file tools, so they cannot fetch what was withheld.
  The harness still gives every member the project's instruction files and git
  status; an idea written there reaches them.
- The explorer, the critic, the precedent and the verifier search the web. They are told to keep
  names and private details out of their queries; nothing enforces it.
