# Metaconcert

Give it an idea, a plan, a conversation or any text. It shows you what you did not
see, and where your reasoning bends.

![The map of an invented plan: its steps in the middle, what the author had not seen on one side, where it does not hold on the other](docs/map.png)

[See it, and maps of well-known texts](https://orlodax.github.io/metaconcert/).

It is a plugin for Claude Code. Several agents read the same material, each one
denied something different - one does not know you have an idea, one does not know why
you believe in it, one reads as if it had already gone badly - because an agent that
has heard your reasons tends to agree with them. A program, not an agent, puts what
they found on a map.

    /plugin install metaconcert --marketplace orlodax/metaconcert
    /metaconcert:metaconcert analyse docs/launch-plan.md

**Is it better than just asking?** On twelve plans written from real failures, it pointed at 32% of
what later went wrong and the author had not thought of. A new session asked to critique the same plan
pointed at 9%; three such answers put together, at 14%. The bar was fixed before the test, and the plans
were new to the tool. It costs about $4.50 and ten minutes, against 7 cents, and it still misses two
causes out of three. Where a text already contains the clues, a plain request does as well.
[How it was tested, with every answer](benchmark/PROTOCOL.md).

---

## The premise

Bias does not merely survive contact with an LLM. It amplifies. And telling the model
to disregard it does not help: in one study, a model asked to ignore misleading
information was still swayed by it, while a copy of the model that never received it
was not ([Christian and Mazor, 2026](https://arxiv.org/abs/2601.14553)). That is the
reason for everything below: not asking for impartiality, but withholding.

A human colleague is a lossy, high-friction channel. Hand them a bad premise and
you get confusion, a dumb clarifying question, visible reluctance — friction that
leaks information about your error back to you. An LLM has near-zero frame
friction. It accepts the premise, elaborates it fluently, and returns something
that reads like corroboration. Prior in, better-argued prior out.

It gets in by several doors:

1. **What you ask** - *"review my plan to open on Thursdays"* has already committed the agent to
   Thursdays.
2. **What you leave out** - what is obvious to you goes unsaid, and the gap is filled with what is
   usual. No error, just something plausible.
3. **How you judge the answer** - you read text as fluent as it gets, looking for what is wrong with
   it. It is the job people do worst.
4. **What stays** - in a group of people a bad framing fades, because somebody forgets it and starts
   again. In a session your opening sentence is read again at every turn.

So each reader here starts from nothing and is told less than you know.

## How it works

    split → explorer, critic, precedent, premortem, ordinary day, groundwork,
            bias reader, verifier → compare → map and report

You bring the material as it is. A member separates the problem, the idea and the
reasons, because each reader must be denied something different:

- the **explorer** gets the problem alone, and does not know you have an idea;
- the **critic** gets the idea, without why you believe in it;
- the **precedent** gets the same, and looks up how similar undertakings ended;
- the **premortem** gets the whole text and reads it as if it had already gone badly;
- the **ordinary day** gets the whole text and looks for the people nobody asked: what
  they do today instead, why they would say no, whom they call when it fails;
- the **groundwork** gets the whole text and looks for what nobody has secured: the
  contract that ends, the supplier that closes, the part that takes a month;
- the **bias reader** gets the whole text too, because a bias lives in the reasons;
- the **verifier** checks the facts the idea leans on, in the code or in sources;
- the **comparer** then establishes, with a quote, which of the points raised you
  had already dealt with, and in a conversation which ones only the agent did.
  What is left is what you had not seen;
- the **mapper** lays out the steps of your reasoning and hangs each finding on the
  one it touches, with a name you can remember.

You get a page to look at: your steps in the middle, what you did not see on one
side, where it does not hold on the other. Click a finding for its text and quotes,
mark it, and copy your marks back into the chat: the agent goes on from there, and notes in
`~/.metaconcert/reasoning.md` how many you had not seen and how many changed something. That count is the
only thing that says whether this is worth it to you. The page stays on your machine, in
`~/.metaconcert/maps/`.

The rules behind it:

1. **Independent, then compare.** Agreement between readers that shared a frame is an echo.
2. **Findings are passed on, reasoning is not.** An argument is how one reader's blind spot becomes
   everyone's.
3. **You reconcile.** Nobody weighs the findings or merges them into a verdict.

An agent started by another one gets a fresh context: the message it is sent, and what Claude Code
hands to every agent. What is left out of that message is really left out. What a reader could go and find
by itself is not, so the explorer, the critic and the precedent have no access to files.

The path is described in `.claude/skills/metaconcert/reasoning.md`.

## Install

It needs Claude Code 2.1.275 or later, in the terminal or in the desktop app: each
member is an agent of its own, and a plain Claude chat cannot start agents. In a
Claude Code session:

    /plugin install metaconcert --marketplace orlodax/metaconcert

Then open a new session and call it with `/metaconcert:metaconcert`, or just ask for
Metaconcert by name.

To have it as `/metaconcert`, or to change the members, copy the files instead:

    git clone https://github.com/orlodax/metaconcert
    mkdir -p ~/.claude/agents ~/.claude/skills
    cp metaconcert/.claude/agents/mc-*.md ~/.claude/agents/
    cp -r metaconcert/.claude/skills/metaconcert ~/.claude/skills/

For one repository only, copy them into its own `.claude/`. To update, `git pull` and
copy again. Use one way or the other, not both.

Existing agents are untouched — the `mc-` prefix and the "never select proactively"
clause in every description keep these out of normal routing, and the skill is
`invocation: user`, so it runs only when called.

    /metaconcert use it on what I tell you while we chat
    /metaconcert analyse the conversation we just had
    /metaconcert analyse docs/launch-plan.md

No required format, and asking for it by name in a sentence works too. It starts at once and
asks nothing.

It needs Python 3, to copy the conversation out of Claude Code's own transcript word for word
instead of having the agent retell it.

It has no server and sends its author nothing. Four of its agents search the web.
[What it reads, what it leaves on your disk and what goes out](PRIVACY.md).

## When to use it

When being wrong would cost more than about $4.50 and ten minutes: a plan before you commit to it, a decision
hard to take back, a text that has to stand up. It has no stops, so it costs tokens rather than
attention: one agent to split, up to eight to read, one to compare, one to draw. Live, it does this
again for every message that adds something, rerunning only the readers whose part changed.

Not for a text that already contains the clues, where a plain request does as well, and not for a bug.

## Honest limits

- **The bias reader can invent.** A bias name can be pinned to any sentence. Every
  mark therefore needs an exact quote, what is missing, what would change, and the
  innocent reading; and "no marks" is a valid result. That narrows the problem, it
  does not remove it.
- **The test was made by models.** Agents wrote the plans from documented
  failures, and models of the same family judged the answers. It says that Metaconcert points at more of
  what went wrong, not that a person who reads it decides better.
- **It says a lot.** About fifty findings for a page of plan. The map puts first the ones to start from
  and folds those that say the same; reading the rest is still work.
- **Separate is not independent.** The readers share one model's training, and all get what Claude Code
  hands to every agent. When they agree it is worth less than it looks (`CHEATSHEET.md`, "Five ceilings").
- The member/bias mapping is **design intent, not measurement**. Biases do not
  partition cleanly.

## The older path: a bug

Metaconcert began as a way to find the cause of a bug without telling anybody what you suspect. That
path still works, and is kept as it was; it is not what this is for any more. On the one bug tried both
ways, informally and an easy one, a plain request found the same cause and wrote the same fix in twenty seconds
instead of five minutes, at about an eighth of the cost. Harder bugs were not compared. It is
described in [DIAGNOSIS.md](DIAGNOSIS.md).

## Read next

- [The site](https://orlodax.github.io/metaconcert/) (`docs/index.html`) — maps of an invented plan and of well-known texts, from a speech nobody quarrels with today to
  two that still do
- `benchmark/PROTOCOL.md` — how it was tested against a plain request, fixed before any result; cases,
  answers and judgements are beside it
- `PRIVACY.md` — what it reads, what it leaves on your disk, what leaves your machine
- `CHEATSHEET.md` — what each member shows you, what it is denied, and the honest limits of that
  mapping
- `CLAUSTRUM.md` — the design for running it as a Claustrum command, where a program and not an
  agent decides what each member receives
- `MEMBER-TEMPLATE.md` — adding a member without editing the skill
- `INTEGRATION.md` — how it lives beside the agents a repository already has; mostly about the older path

## Licence

MIT. See `LICENSE`.

## Name

Julian May's metaconcert: independently operant minds fused under a director. In
those books the coordinator is the failure point — a corrupt director turns the
whole apparatus into an amplifier for one mind's intent. Hence a director here
that enforces protocol and is forbidden from having a view.
