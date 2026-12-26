# Privacy

Metaconcert has no server, no account and no telemetry. Its author receives nothing about you, your text or
your use of it. This page says what it reads, what it leaves on your disk, and what goes out of your machine.

It is written to run only when you ask for it by name.

## What it reads

- **The text you name:** a file, or what you write in the chat.
- **A conversation, only when you ask for one to be examined:** a script on your machine opens the transcript
  Claude Code keeps of that session, in `~/.claude/projects`, and copies what you and the agent said, word for
  word. Tool calls and their results are left out. It opens an earlier session only if you ask for that one.
- **The answers of its own agents,** from the same session's folder, to draw the map.
- **Your repository,** when what you want examined concerns it: one agent checks the facts against the files.

## What it leaves on your disk

| Where | What | Until when |
|---|---|---|
| `~/.metaconcert/tmp/` | working copies, the conversation included | deleted when the map is drawn; if a run stops before that, by the first run more than seven days later |
| `~/.metaconcert/maps/` | the map, a web page that quotes your text | until you delete it |
| `~/.metaconcert/reasoning.md` | one row for each run: date, counts, the map's file name and a neutral word or two; no quotes, no names | until you delete it |
| your browser | the marks you put on a map, by the findings' numbers | until you clear the page's data |

The working copies and the maps are set to be readable by your user only (on Windows, whatever your home folder's
permissions say). The map loads nothing from the network. To delete everything, delete `~/.metaconcert` and clear the
marks from the browser.

The older path, for bugs, writes its record in `.metaconcert/ledger.md`, inside the project you run it in. That
record can describe your code and your problem: keep it out of a public repository.

## What leaves your machine

- **To the model, as with anything in Claude Code:** the text goes to the provider your Claude Code is set up
  with, several times over, because several agents read it. The provider's terms apply, and Claude Code keeps its own
  transcripts of the session and of those agents.
- **To web search and to the pages it opens:** four agents search the web (`mc-critic`, `mc-explorer`, `mc-precedent`,
  `mc-verifier`). They are told never to put in a query a name, a company, a project, an address or a phrase copied from your
  text. **Nothing enforces it:** it is an instruction, not a barrier. If a text must not leave any trace outside, do not
  give it to Metaconcert.

Nobody builds a profile of you, and no run changes how Claude behaves in another session. The rows in
`reasoning.md` are for you, to see whether this is worth it.

## Other people's words

A conversation, an email or a plan often holds things other people told you. They have not agreed to any of this: think
of them before you have it examined, and before you send a map to anybody.

## Questions

Open an [issue](https://github.com/orlodax/metaconcert/issues), without private details: it is public. Changes to this page are
in the [history of the file](https://github.com/orlodax/metaconcert/commits/main/PRIVACY.md).
