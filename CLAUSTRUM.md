# Metaconcert as a Claustrum command

A design, not a description of something that exists. Written 2026-12-25 against Claustrum 0.7.0
(`78e992a`). It replaces the conclusions of Claustrum's `docs/metaconcert-on-claustrum.html`
(2026-10-25), written when only the diagnosis path existed. When the release is ready, this page
moves there and that note goes. Steps 1 to 3 of the order of work below are built, and have been
run live, on a branch.

`reasoning` is what the command is for. `diagnosis` is the older path, kept because it works: on the one
bug tried both ways a plain request did as well for much less (`DIAGNOSIS.md`).

## What it is

One command, both paths:

    claustrum metaconcert reasoning <file>     an idea, a plan, a conversation, any text
    claustrum metaconcert diagnosis <file>     the older path: something is broken and the cause is unknown
    claustrum metaconcert answer <run>         continue a run that stopped to ask

In a chat, `/metaconcert` keeps choosing the path by its present rule and calls the command. In a
terminal the person names it: a program that guessed would guess wrong in silence.

**The program is the director.** Nothing that talks, chooses or summarises holds everything any more.
It takes named pieces from one member and hands them to the next.

The October note kept the director in the chat because the diagnosis stops for a human three times,
and a coordinator agent started in the background has nobody to ask, so it would choose by itself. A
program does not choose. It writes what it has, exits, and goes on when the answer comes. Claustrum
already works this way for a single role: `needs_input`, exit code 7, `jobs answer`, one answer per
question.

## The two paths

    reasoning    split -> explorer, critic, precedent, premortem, ordinary day, groundwork,
                 bias reader, verifier -> compare -> draw -> report

    diagnosis    [start] -> intake -> map -> hypotheses, forecast -> [divergence] -> test
                 -> criteria -> [open questions] -> build -> attack -> [reconcile] -> ledger

Brackets are pauses. The reasoning path has none.

| Pause | What the person sees | What they answer |
|---|---|---|
| start | members, missing phases, which company's model each member runs on, uncommitted changes the members will not see | go or not; a hunch about the cause; an estimate of the cost. "I don't know" is complete for both |
| divergence | the independent hypotheses beside the hunch, or beside the diagnosis already in the file; the assumptions; forecast beside estimate | which hypothesis to test, or none; which one, if any, says the same as the hunch |
| open questions | the criteria and what the specification leaves open | the answers. Last stop before files change |
| reconcile | criteria beside findings; separately, how the map differed from the code | nothing is required |

A pause also happens when the run cannot go on as planned:

- the tested hypothesis dies: back to divergence with the ones left, never a new ranking;
- the test cannot run as written: the person accepts a run without evidence, or asks for another
  test, and the member asked for it is not told that hypothesis was chosen;
- the builder finds the map wrong: back to the map, and the decision is made again.

Pauses show each hypothesis by its one-line statement, never `H2`: codes are for members.

While a run is paused no process is alive. `answer` can come a day later or from another chat.

## What a member receives

Each `mc-*` file already declares `receives`, `never` and `produces`. The program reads them and
builds the message from `receives` only.

- **Named pieces.** A piece is a section of a member's output, cut at its heading and copied as is. A
  heading the member's file does not declare goes to nobody, and so does what follows a line that only
  looks like a heading. An answer whose sections cannot be told apart for sure is refused whole. A
  member whose pieces are not named like its headings says which is which in a `sections` line.
  There is no code path that adds a sentence, so there is nothing to forget to leave out.
- **Held pieces** (`quarantine`, `human-estimate`, `model-delta`) are stored apart. No member can be
  given one, whatever its file says. A member that asks for one, or whose `receives` and `never`
  overlap, is refused before the run starts.
- **A check on the way out.** Before a message leaves it is searched for long passages copied from
  what is withheld. This catches copies, not paraphrases, and the receipt says so. On the diagnosis
  path the person must be able to look and go on: an error message quoted both as a fact and inside a
  hunch is a copy too.
- **A receipt per member:** which pieces it got, their size and hash, model, time, cost.

The director's remaining judgements, and what happens to each:

| Today the director | In the command |
|---|---|
| derives `task-signature` from the symptom brief | a small new member, `mc-signature`, which receives that brief and nothing else |
| picks the "relevant sections" of the map for `spec` | the whole map, plus the decision, each under a line naming its origin |
| reads the splitter's LEAK CHECK | its first word is `LEAK` or `CLEAR`. `LEAK`, or a passage of the idea copied into the problem, means one more try with the piece `leaked`; then the report says it |
| relabels the test so that nobody knows which hypothesis it is for | only the test and its outcomes are sent. The diagnostician writes outcomes as `P` and `Q` from the start |
| works out who was right | fixed rules, below |
| decides whether the verifier needs the repository | it gets the one the person names with `--repo`. With none, claims tagged `[repo]` are reported as not checked, and the verifier runs only if one is tagged `[public]` |

**Who was right**, in the ledger: `no-comparison` with no hunch and no earlier diagnosis;
`unresolved` when no test ran; `agreed` when the person said the hunch and the first hypothesis are
the same cause, and a test ran; one side `was right` only if its own hypothesis was tested and stood
and the other's was tested and died; otherwise `diverged`.

## A sealed start

Measured 2026-12-25 with Claude Code 2.1.358 and Haiku, asking each run about text it could only
know if it had been given it. "Today" is the set of options Claustrum 0.7.0 uses for a read-only role,
typed by hand; the row on reading outside was measured on a run that lacked only `--restricted`.

| | Today | Sealed |
|---|---|---|
| The person's own instruction file | reaches the member | does not |
| Git status and recent commits | reach the member | do not |
| Tools offered | 30 | the ones in the member's file |
| Reading outside its folder | allowed | refused |
| The account's email address | reaches the member | still does: Claude Code has no documented way to turn it off |
| Text around the message | about 69,500 tokens | about 2,300 |

So process isolation alone does not seal a member. The options that do: `--system-prompt-file` in
place of the appended one, `--safe-mode`, `--restricted`, `--strict-mcp-config`,
`--tools <the member's own>`, and a private folder holding only the files it may read.

- `--safe-mode` alone still lets a member read any file on the machine; `--restricted` is what stops it.
- `--setting-sources project` does not help: the personal file still arrived when the project sits
  under the home folder.
- A member with a shell (`mc-historian`, `mc-falsify`, `mc-builder`, `mc-adversary`) can read whatever
  the user can. Sealing removes what is handed to it, not what it can go and find.
- The run is checked, not trusted: Claude Code lists at the start what it loaded, and a member that was
  given more than its own tools is refused afterwards, answer included.
- Web search, web pages, a shell and edits inside the member's own folder all work sealed (measured
  2026-12-26).
- Sealing also removes the repository's own rules, which the builder needs. They become an explicit
  piece, `conventions`. `ApiHouseRules` already reads them for the `api` backend; that reading has to be
  taken out of it so that both can use it.
- **Only Claude is sealed in the first version.** opencode has its own instruction files and has not
  been measured. Until it is, a member set to run there is refused, not run half open.

## Where things live

- **Run folder:** `~/.claustrum/metaconcert/<run>/`, readable only by its owner: the source, the
  pieces, the held pieces apart, the jobs, the pause and its answers. Not the ordinary job store,
  which keeps the last 200 jobs with their full text.
- **After a reasoning run** the folder is deleted, except a receipt with no quotes. The map goes to
  `~/.metaconcert/maps/`, the row to `~/.metaconcert/reasoning.md`, as now. `--keep` keeps the rest.
- **After a diagnosis** the folder stays until `claustrum metaconcert forget <run>`; the ledger is
  `.metaconcert/ledger.md` in the repository, as now.
- **The code under diagnosis:** one worktree, cut from one commit, used by every member that reads or
  changes code. The person's own checkout is never touched, and the result is a branch.

**Members** come from this repository. A pinned copy is built into the binary, with the commit it came
from. `--members <folder>` uses another, such as a checkout of this repository. Members found in the
repository under examination join only a diagnosis, where the start pause names them and their origin;
the reasoning path has no such pause, so there they need `--members`.

**The map** keeps one template: `map.html` and its fixed sentences, `words.json`, ship with the members. The
collecting and drawing now in `map.py` is rewritten inside the binary, which cannot count on Python.

**Another company's model** for a member is a setting the person makes, never a default: it sends that
company the text the member receives.

## In a chat

The skill copies the conversation to a file, runs the command, and shows the map and the report as
printed. At a pause it asks the questions with the host's own picker and passes the answers on. A
diagnosis still wants a clean session: the program is blind to the chat, the person reading it is not.

**Live** belongs to the reasoning path and comes too. The chat calls
`claustrum metaconcert reasoning <file> --since <run>` when a message brings something new; the
splitter says which parts changed and only the readers of those parts run again. These runs keep
their folder until the person turns it off.

## Changes to Claustrum

- `Claustrum.Core`: a resolved role can be sealed and carry an exact tool list; `ClaudeBackend` turns
  that into the options above; the other backends refuse it.
- `src/Claustrum/Metaconcert/`: reading member files, the store of pieces, composing messages, the two
  paths, saving and continuing a run, the map.
- `Runner` runs each member as it runs any role, in the run's own folder. No report block is asked
  for: a role without one is already supported.
- `docs/PLAN.md` lists `mc-*` roles and a pipeline orchestrator as not in v1: this changes the first
  and adds one fixed pipeline, not a general one.

## Changes here

- `mc-splitter`: first word of LEAK CHECK, and `leaked` among what it receives (done).
- `mc-signature`, new. `mc-diagnostician`: outcomes as `P`
  and `Q`, each `kills` or `stands`. `mc-falsify`: first word of BRANCH MATCHED. `mc-builder`: a line
  saying whether the map was wrong, and `conventions` among what it receives (done).
- `mc-precedent`, `mc-premortem`, `mc-ordinary-day`, `mc-groundwork`, new, after the first trial against a plain
  request (`benchmark/PROTOCOL.md`). A member may ask for an `effort` (done).
- `/metaconcert` in Claude Code keeps working without Claustrum, unchanged, until the two have been
  compared on the same inputs. Whether the skill then always goes through Claustrum is decided on
  that comparison.

## Order of work

One release, with both paths in it. Inside it:

1. **Sealed start and pieces.** Done when the questions in the table above, asked through Claustrum,
   get the sealed answers, and a marker planted in a withheld piece appears in no message.
2. **Reasoning path.** Done when the same document, run both ways, gives a complete map from each.
3. **Diagnosis path.** Done when an invented bug with a known cause goes through every pause, each
   answered by a new process; a second answer to the same pause is refused; a run killed halfway
   continues; the message `mc-falsify` gets names no hypothesis.
4. **Live**, then the skill that calls the command.

Later: other companies' models, once their start is sealed and measured; the MCP tools, for chats with
no shell.

## What it will not fix

- Members are still models of one kind until another company's is set.
- The split and the quarantine are still a model's judgement. The program notices a copied passage,
  not a paraphrase that gives the answer away; a careful director might.
- A sealed member says nothing about whether the method works. That stays unmeasured, and only the
  ledgers can tell.
