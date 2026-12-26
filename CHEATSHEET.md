# Metaconcert - Member / Bias Map

Read the Mechanism column, not the names. The mechanism is what does the work;
the member is just where it lives.

## The members

| Member | Shows you | Is denied | Mechanism |
|---|---|---|---|
| **mc-splitter** | nothing directly | the findings | Separates problem, idea, reasons and checkable claims, so nobody has to ask you to; checks that the problem does not give the idea away |
| **mc-explorer** | what else there was to consider | that an idea exists | Works from the problem alone, with no file tools to go and find the rest |
| **mc-critic** | what must be true, and where it breaks | your reasons | Cannot be persuaded by an argument it has not read |
| **mc-precedent** | how similar undertakings ended, and which of their causes yours has no answer to | your reasons, the text | Looks up what happened to others instead of judging the details; every finding comes from a source it opened |
| **mc-premortem** | how it goes badly, step by step | the other readers | Reads the whole text as if it had already failed; walks through each fact and each person, so two harmless details that are fatal together are not lost in a summary |
| **mc-ordinary-day** | what nobody asked the people it needs | the other readers | Goes through an ordinary day with each of them - what they do today, why they would say no, whom they call when stuck - and gives several ways it can go wrong, not one |
| **mc-groundwork** | what it all stands on, and nobody has secured | the other readers | Lists each contract, supplier, place, sum and key person, and asks what happens when it ends, moves, breaks or comes in another size |
| **mc-bias-reader** | where the argument does not follow, or a bias bends it | the other readers | Reads the reasons to see whether they hold; four required parts per mark, and "no marks" is allowed |
| **mc-verifier** | facts that are wrong, and what a plan leaves out | your reasons | Opens the file or the source; memory is not evidence |
| **mc-comparer** | which points you had really missed | the bias marks | Labels each point absent, touched or covered, with a quote as proof; in a conversation, says whether it was you or only the agent |
| **mc-mapper** | the map: your steps, and what touches each | the source | Names each finding and attaches it to a step; adds and drops nothing. The texts are put in by a script, not retyped |

## The older path, for a bug

| Member | Filters | Mechanism | Cost |
|---|---|---|---|
| **mc-observer** | Confirmation bias at source; anchoring; premature closure | Strips causal claims from the report before any member sees them; quarantines rather than deletes, so human-vs-independent divergence stays measurable | Very low |
| **mc-signature** | Anchoring of the forecast on what somebody believes | States the shape of the task from the brief alone, and writes "not stated" where the brief is silent | Very low (Haiku) |
| **mc-cartographer** | Curse of knowledge; fluency illusion; unstated-assumption defects | Forces the system model into an auditable structure with per-item epistemic class; the `[assumed]` list is the externalised knowledge gap | Low |
| **mc-diagnostician** | Confirmation bias; availability; single-hypothesis fixation | Minimum three hypotheses, one located outside the symptom's component, each with a named falsifier; ranked by information-per-cost not by likelihood | Low |
| **mc-historian** | Planning fallacy; optimism bias; scope insensitivity | Reference-class forecasting from actual git history; forbidden from inside-view decomposition; reports distribution plus rework tail | Very low (Haiku) |
| **mc-oracle** | Outcome bias; tests-mirror-implementation; spec ambiguity laundering | Writes criteria blind to the diff; names the plausible wrong implementation; refuses to resolve spec ambiguity silently | Low |
| **mc-falsify** | Confirmation bias at the moment of measurement; p-hacking; outcome-driven reading | Executes one pre-registered test blind to which outcome anyone wants; reports raw observation before interpretation; never says "confirmed", only which branch matched | Low |
| **mc-builder** | Sunk cost; scope creep; inherited rationale | Receives the decision, not the deliberation; halts on map/reality contradiction instead of repairing the map and continuing | Medium |
| **mc-adversary** | Automation bias; IKEA effect; fluency illusion at review | No rationale in context; cannot return a clean verdict without enumerating checks and evidence; verifies by execution not by reading | High (Opus, different family) |
| **Director** | Re-centralisation; consensus pressure; premature synthesis | Enforces the membrane, surfaces divergence unresolved, never forms a view | Free in dispatches, paid in main-session context (carries every artifact at least twice) |

## The four cross-cutting rules

1. **Independent, then compare. Never converge.** Agreement between members that
   shared a frame is an echo. Only agreement between members that could not see
   each other is evidence.
2. **Artifacts cross the membrane, reasoning does not.** Rationale is the vector
   by which one member's blind spot becomes everyone's.
3. **The human reconciles.** Every divergence lands on you, unsmoothed. If the
   workflow ever hands you a tidy consensus, it has failed silently.
4. **Verdicts trace to observations.** On the reasoning path nobody is declared
   right; you mark what you had not seen. On the diagnosis path "who was right" is
   decided at `falsify`
   by a pre-registered test, never at the divergence stop by judgement. Without
   a falsify observation the ledger reads `unresolved` (Modes A and B); a Mode
   C run, having nothing to compare, reads `no-comparison` whether or not
   `falsify` ran. The non-member side is adjudicable only where the compared
   claim - the instinct, or Mode B's prior analysis - coincides with a
   hypothesis the members generated independently.

## Extending

Members are discovered at run time from `.claude/agents/mc-*.md`. Drop in a new
one and it is adopted on the next run - the skill is never edited. See
MEMBER-TEMPLATE.md. Domain is a free string; the shipped members declare `code`,
`any` and `reasoning`.

## Five ceilings

Isolation gives members independent *conversational* context and nothing more.
`SKILL.md` states all five in full.

1. **Shared priors.** Shared weights; isolation decorrelates context, never
   training. Partial lever: run `mc-adversary` on a different model family.
2. **Shared ambient layer.** An identical harness layer in every member,
   ~28,500 tokens against a 257-token prompt in run 001. No lever.
3. **Harness-forwarded parent state.** In run 002 a stale repository-state
   snapshot reached members outside `receives` and outside the director's
   control. The name records its inferred origin - parent-forwarded rather
   than harness-computed is inference, not observation. No lever.
4. **Member tool grants.** Read/Grep/Glob reach quarantine-class material
   sitting anywhere in the working tree, tracked or not - one grep for an
   error string lands a member in the file the quarantine withheld. Lever only
   between runs: keep such material out of the tree.
5. **The director holds everything.** Withholding is mechanical once the
   director has decided to withhold; the deciding is discipline, not
   structure.

Run figures come from `.metaconcert/ledger.md` (runs 001 and 002) — a local
record, gitignored and absent from the repository's commit history, so not
independently checkable from the repo alone.

Member agreement is therefore weaker evidence than member divergence, and
self-reported membrane compliance is not evidence at all. No shipped member can
read its own token count (a borrowed agent's grant may differ - check), so the
only mechanical check is the size of the prompt the director constructed - a
weak proxy, not a measurement of what arrived.

## Honest limits

- The member/bias mapping is **design intent, not measurement**. Biases do not
  partition cleanly; several members touch several. Treat this table as what
  each role was built to resist, not as a proof it does.
- Whether the readers find more than a plain request does was tested
  (`benchmark/PROTOCOL.md`); whether each resists the bias it is named for was not.
- The older path is **untested** but for one easy bug, where a plain request did as
  well for much less (`DIAGNOSIS.md`). Its `ledger` phase exists to change that.
  Until it has thirty entries you have a hypothesis, not a method.
