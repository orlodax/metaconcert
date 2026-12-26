# Metaconcert

Give it an idea, a plan, a conversation or any text. It shows you what you did not
see, and where your reasoning bends.

![The map of an invented plan: its steps in the middle, what the author had not seen on one side, where it does not hold on the other](docs/map.png)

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

Four channels carry your bias into agentic work:

1. **Specification** — you encode the diagnosis, not the symptom. *"Fix the race
   condition in the pool"* has already committed the agent to your hypothesis.
2. **Omission** — what is obvious to you goes unsaid, and the gap is filled with
   the modal pattern from training. Fails silently: no error, just plausible
   wrongness shaped like the average of the internet.
3. **Evaluation** — you become a monitor rather than an operator, reviewing
   maximally fluent artifacts. The role humans perform worst, handed the most
   convincing possible input.
4. **Persistence** — in a human team, bad framings decay because people forget
   and re-derive. In a session, your opening frame is literally in the context,
   re-read every turn. It cannot decay.

Metaconcert restores friction by construction between members, and by
discipline at the director: once the director decides to withhold something,
the withholding is mechanical — the deciding never is, and that weaker second
guarantee is named here rather than hidden.

## Two paths, one command

What bias damages first is the forming of an idea, not the fixing of a bug. So
`/metaconcert` takes both, and decides which one it is looking at.

**The reasoning path** - ideas, plans, conversations, any text. It shows you what
you did not see and where your argument bends:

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
mark it, and copy your marks back into the chat. The page stays on your machine, in
`~/.metaconcert/maps/`.

It is described in `.claude/skills/metaconcert/reasoning.md`.

**The diagnosis path** - something is broken and nobody knows why. It is the
original protocol, and the rest of this file is about it.

## The mechanism it rests on

A subagent gets a **fresh conversational context**, and what the parent puts in
the prompt string is the parent's deliberate channel into it. That makes every
handoff **a membrane whose permeability you specify** for the material the
parent composes.

It does not make the member's context empty. Alongside your prompt sits an
**ambient layer** — harness instructions, tool definitions, environment and
project files — measured at roughly 28,500 tokens against a 257-token prompt in
this project's own first run (`ledger.md`, run 001 — a local record, gitignored
and absent from the repository's own commit history, so this figure is not
independently checkable from the repo alone). That layer is not suppressible and
should not be: it is what makes a member a capable agent rather than a bare
completion.

So the guarantee is narrower than it first looks, and worth stating exactly:
**exclusion is structural for the material the director composes and chooses to
withhold; exclusion of everything else is not.** Run 002 located the edge of
that scope: a stale snapshot of repository state reached members outside the
prompt string entirely, and the director cannot suppress it (`ledger.md`, run
002 — same uncheckable-from-repo caveat as above). That it was the parent
session's state forwarded down, rather than harness-computed, is inference;
that it arrived outside the director's reach is not.

An earlier version of this README claimed the prompt string was the only
channel into a member's context. That was false, and the project's own protocol
is what caught it — see `ledger.md`, run 001 (same caveat).

## The shape

A director — a skill running in your main session — enforces a protocol and is
forbidden from forming a view. Members are subagents, each denied something
specific, each producing a fixed-format artifact.

    intake → map → hypothesise → [DIVERGENCE STOP] → falsify →
    specify → [OPEN QUESTIONS STOP] → build → attack → [RECONCILE STOP] → ledger

Three rules do the work:

1. **Independent, then compare. Never converge.** Agreement between members that
   shared a frame is an echo. Only agreement between members that could not see
   each other is evidence.
2. **Artifacts cross the membrane, reasoning does not.** Rationale is the vector
   by which one member's blind spot becomes everyone's.
3. **The human reconciles.** Divergence is surfaced unresolved. If the workflow
   ever hands you a tidy consensus, it has failed silently.

## The number

**Divergence rate**: how often an independently derived diagnosis disagreed with
the belief quarantined at intake — and how often the independent one was right.
The human's side of that second question is adjudicable only when the
quarantined instinct coincides with a hypothesis the members generated
independently; otherwise the ledger records the divergence and leaves
adjudication open.

That number is normally unobtainable. You type your instinct into the prompt and
destroy the measurement before anything can be compared against it. Metaconcert
holds the instinct back so the comparison survives.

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
    /metaconcert i keep getting a 500 on retry uploads, only under load
    /metaconcert work on issues/backend-defects.md
    /metaconcert item 42 of issues/backend-defects.md

No required format, and asking for it by name in a sentence works too. On the
diagnosis path the director resolves the reference, echoes back what it resolved
to, and waits before spending anything. The reasoning path starts at once.

The reasoning path needs Python 3, to copy the conversation out of Claude Code's
own transcript word for word instead of having the agent retell it.

## Read next

- `benchmark/PROTOCOL.md` — how the reasoning path was tested against a plain request,
  fixed before any result; cases, answers and judgements are beside it
- `docs/index.html` — maps of an invented plan and of well-known texts, from a speech nobody quarrels with today to
  two that still do; open it in a browser
- `manual.html` — every step of a diagnosis, from the clean session to the ledger
  entry, with diagrams; open it in a browser
- `CHEATSHEET.md` — which member controls for which failure mode, and the honest
  limits of that mapping
- `INTEGRATION.md` — how to run it, when not to, and how to borrow the agents a
  repository already has
- `CLAUSTRUM.md` — the design for running both paths as a Claustrum command, where a
  program and not an agent decides what each member receives
- `MEMBER-TEMPLATE.md` — adding a member or a domain without editing the skill

## When not to use it

Almost always, for the diagnosis path. It costs many multiples of a normal
session in tokens and in attention.
Architect/builder/tester exists to divide labour and optimises for
information flowing *freely* downward — which is correct, and which Metaconcert
deliberately breaks. It does not replace that pattern; it is `git bisect` for
reasoning. Reach for it when the cheap loop has already failed twice, or when a
silent error would be expensive.

Run it as your default and you will hate it inside a week, abandon it, and lose
the data. That is the realistic failure mode — not that it does not work.

The reasoning path has no stops and asks nothing, so it costs tokens rather than
attention: one agent to split, up to eight to read, one to compare, one to draw. Use it
when being wrong would cost more than that. Live, it does this again for every message
that adds something, rerunning only the readers whose part changed.

## Honest limits

- **The bias reader can invent.** A bias name can be pinned to any sentence. Every
  mark therefore needs an exact quote, what is missing, what would change, and the
  innocent reading; and "no marks" is a valid result. That narrows the problem, it
  does not remove it.
- **The test of the reasoning path was made by models.** Agents wrote the plans from documented
  failures, and models of the same family judged the answers. It says that Metaconcert points at more of
  what went wrong, not that a person who reads it decides better.
- **It says a lot.** About fifty findings for a page of plan. The map puts first the ones to start from
  and folds those that say the same; reading the rest is still work.
- The member/bias mapping is **design intent, not measurement**. Biases do not
  partition cleanly.
- **Five ceilings on independence, not two.** Shared priors — isolation
  decorrelates *context*, never *priors*. An identical ambient layer in every
  member. Harness-forwarded parent-session state: run 002 saw a stale
  repository-state snapshot reach members outside the director's control — the
  name records its origin as inferred, not observed
  (`ledger.md` — same uncheckable-from-repo caveat as above). Member tool
  grants, which reach quarantine-class material sitting anywhere in the working
  tree, tracked or not. A director that holds everything: withholding is
  mechanical once decided, and the deciding is discipline, not structure. Only
  the first has a lever inside a run — the `attack` phase on a
  different model family, and it is partial; the fourth has one only between
  runs, by keeping such material out of the tree. `SKILL.md` states all five in
  full.
- **Member self-report is not verification.** Convergent membrane reports from
  members sharing an ambient layer and identical reporting instructions are one
  measurement taken N times. No shipped member can read its own token count
  either (a borrowed agent's grant may differ — check), so the only mechanical
  check is the size of the prompt the director built — a weak proxy, not a
  measurement of what arrived.
- **Invocation is selected on failure.** The protocol is reached for only after
  the cheap loop has already failed — so every run is drawn from problems
  pre-selected for the human's instinct having been wrong. That inflates both
  the measured divergence rate and the member-win rate. The control arm in the
  pilot design corrects for it only partially.
- **No efficacy data exists for the diagnosis path.** The ledger is how that changes. Until it has
  thirty entries with a control arm, this is a hypothesis with good ergonomics.

## Licence

MIT. See `LICENSE`.

## Name

Julian May's metaconcert: independently operant minds fused under a director. In
those books the coordinator is the failure point — a corrupt director turns the
whole apparatus into an amplifier for one mind's intent. Hence a director here
that enforces protocol and is forbidden from having a view.
