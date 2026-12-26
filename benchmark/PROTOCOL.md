# Does it beat just asking?

The reasoning path costs far more than a plain request. It is worth that only if it shows
people more of what they had not seen. This page says how that is tested. All but the next section and
the trials was committed before any result existed: `git log` on this folder shows the order.

## The result

On the twelve plans that nobody had seen, **it passed**. A cause is something that went wrong in
reality and that the author of the plan had not thought of.

| | causes found | beside the point or wrong | points made | words | cost |
|---|---|---|---|---|---|
| plain request | 9% | 14% | 22 | 600 | $0.07 |
| three plain requests, put together | 14% | | 66 | 1,800 | $0.20 |
| one careful request | 13% | 15% | 38 | | $0.61 |
| **Metaconcert** | **32%** | **5%** | 48 | 3,550 | $4.51 |

- 23 points more than plain, with a 90% interval from 17 to 30. The bar was 15, and the interval above
  zero. It was behind plain in none of the twelve; in one, neither found anything.
- It does not win by saying more: three plain requests together say more than it does, and find less than
  half as much. Asked twice, it finds 41%.
- Both judges see the gap: 8% and 28% for one, 10% and 36% for the other.
- **It still misses two causes out of three.**
- An answer took about ten minutes, with eight running side by side.

On the ten texts whose clues are all on the page there is little to gain: plain finds 87%, careful 83%,
Metaconcert 90%, and that difference is within chance. For a text that already says what is wrong with
it, a plain request is enough.

## The question

Take a text whose author missed something that later mattered. Does Metaconcert point at it more
often than a session that is simply asked for a critique, without burying it under wrong points?

## Cases

Planted mistakes do not answer that: in an early trial both found all six. So the cases come from
real failures.

- An agent that is told nothing about this project looks up a documented failure, takes from the
  post-mortem up to six causes that the people involved had not considered, and writes what they
  could have written *before*: a plan, a memo, a proposal, or a conversation with an assistant that
  helps. Country, names, numbers and trade are changed.
- A second agent, which sees only the text, tries to name the real event. A third says of each
  cause whether the text already mentions it, whether an outsider could suspect it from the text,
  and whether it would fit any plan at all. A cause stays if it is not mentioned, can be suspected
  and is specific. A case stays if nobody recognised it and at least four causes are left.
- Four cases are for trying things out. Twelve others are the test. The tool may be changed after
  the first four and never after seeing the twelve. If it fails the twelve, they become trial cases
  and a new twelve are written.

Two kinds of text, for the reason given under *What the first trial changed*:

- **without clues** (`trial`, `test`): the author does not know what was missed, so nothing in the
  text gives it away. A person with general experience could still have asked. The criterion below is
  about these.
- **with clues** (`trial-clues`, `test-clues`): the text states, as innocent facts, what one would
  need to suspect each cause. This is a test of close reading. Metaconcert must not do worse there:
  at most 5 points fewer hits than plain, and at most 5 points more noise.

## Who answers

| | |
|---|---|
| **plain** | a new session, no customisation, web allowed: `Read <file> and critique it.` Three times per case, averaged |
| **careful** | the same, with a request that asks for everything Metaconcert's readers look for. Once. It tells whether the gain comes from separate readers or from better questions, and decides nothing |
| **metaconcert** | the reasoning path on the same file, asked for through the plugin as anybody would. Twice, averaged; once on the texts with clues |

All on the same main model. A conversation is given to every arm as a file. That favours the plain
session, which in real life would be the one that had just agreed with the idea.

## Who judges

Each answer is rewritten by one agent as a list of short points in one neutral style, so that length
and headings do not say where it came from. Two judges, Claude Opus and Claude Sonnet, who are not told that there are
arms, then read them:

- for each cause: does a point raise it (*hit*), touch the area without the mechanism (*near*), or
  not at all (*miss*)?
- for each point, all arms shuffled together: *useful*, *known* (the text already deals with it),
  *generic* (it would fit any plan) or *wrong*.

The score of an answer is its share of hits, averaged over the two judges. *Near* counts nothing.

## What counts as better enough

All three, on the twelve:

1. Metaconcert's share of hits is at least 15 points above plain's, and the 90% interval of the
   difference (bootstrap over cases) stays above zero.
2. It is behind plain in at most two cases.
3. Its share of points that are known, generic or wrong is at most 5 points above plain's.

Whatever comes out is published here, with the cases, the answers and the judgements.

## What the first trial changed

Written after the first four cases and before any other text was read by anyone but its writer.

At first every text held clues. On those four, **plain found 85% of the causes, careful 94% and
Metaconcert 71%**. Two things were wrong, and both are dealt with in the open:

- *The tool.* Only one of its readers had the whole text, and that one looks for bent reasoning. The
  others work from a summary, where two harmless details that are fatal together do not survive. It
  needs a reader that goes through the whole text for what will happen.
- *The cases.* Asking the writer to leave a clue for every cause made a reading exercise, and planted
  things are what this page set out to avoid. Any good session nearly fills it, so it cannot tell two
  good tools apart. What people miss is mostly not in their text at all. Hence the second kind.

The ten finished texts of the first kind were kept, unread, as a second test, so that the change of
cases cannot hide the weakness it was found with. Two of the twelve had not passed the checks and
were not replaced. The criterion was not touched.

The texts of the second kind go through one more step. Written once, nearly every cause could still
be worked out from some sentence. So whoever checks a text quotes the sentences that give a cause
away, and the writer removes them, up to three times. A cause that can still be worked out, or that
would no longer follow, is dropped; a text needs at least four that stand.

One rule was added for everybody: the web is open to every kind of answer, and one of them could find
the very report a case was made from, which nobody has before starting. Passages that rest on that
case are taken out before anything is judged.

One more change, forced: the second judge was DeepSeek, on a free service whose allowance ran out
during that trial. On the 120 verdicts it had given it agreed with Opus on 93% (kappa 0.75). From
there on it is Claude Sonnet, so both judges are of one family.

## The trials after that

Each row is a version of the tool, with the share of causes found on the same four texts of each
kind. For comparison, plain found 85% with clues and 4% without; careful 94% and 8%.

| Version | With clues | Without clues |
|---|---|---|
| as it was | 71% | |
| a reader of the whole text for what will happen, one for how similar undertakings ended | 81% | |
| the first of those two thinks harder and goes fact by fact | 85% | 0% (one text) |
| a reader for the days after the start, which no text describes | 96% | 28%, then 9% |
| that reader split in two, people and what it all stands on; a finding starts from what is left open and gives the different ways it can go wrong, not one | 98% | 37% (two answers each) |

The 28% passed. Asked again, unchanged, the same version found 9%: with four texts, one answer each
is mostly luck. From there on every trial asked twice, and four more texts were written in other
fields. Nobody had read them when the last change was made. On those plain found 11%, careful 26% and
Metaconcert 32%; on all eight, 8%, 17% and 34%. The new four are the better guess at what comes
next: the tool was shaped on the others.

After that one question was added for one reader (what happens when two parties to a plan fall
out), and the map learned to show findings that make the same point as one. Neither was tried again.

Then the tool was frozen, in the commit that also holds the test cases, and only then were they run.

The trials ran the same members through Claustrum, where a program directs them, at about $2.45 an
answer. The test ran the plugin, where a session does, at $4.51.

Version 0.2.1 came after the test. It changes where a run keeps its working files and who deletes them,
and nothing that a member or a person reads. Version 0.2.2 makes one answer
of `mc-falsify` plainer, a member of the bug path that no reading of a text starts. Version 0.3.0 rewrites the documents around
reasoning, and how the skill introduces its two paths; it touches no member and not `reasoning.md`. Version 0.3.1
keeps the marks a person puts on a map and says how to record them, after everything the test measured.
Version 0.3.2 changes the logo and adds the privacy page; it touches no member.

## What this cannot show

Judges and writers are models of the same family as what they judge, and share its habits. Causes known in hindsight are not all that mattered. And finding a cause is not
the same as a person taking it seriously.
