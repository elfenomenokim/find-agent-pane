<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/logo.svg" width="96" alt="find-agent-pane logo: four tmux panes, one highlighted">

# find-agent-pane

A command-line tool that lists your tmux panes with the coding agent running in each one.

[한국어](README.ko.md) · Python 3.9+ · no dependencies

[![tests](https://github.com/elfenomenokim/find-agent-pane/actions/workflows/tests.yml/badge.svg)](https://github.com/elfenomenokim/find-agent-pane/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/find-agent-pane)](https://pypi.org/project/find-agent-pane/)
[![license](https://img.shields.io/github/license/elfenomenokim/find-agent-pane)](LICENSE)

[Install](#install) · [Quick start](#quick-start) · [How it decides](#how-it-decides) · [Agents](#agents) · [Reference](#reference)

</div>

14 agents, each identified in a live pane · 52 test panes, 46 of them from real macOS and Linux sessions · one `ps` and one `tmux` call per run

```console
$ find-agent-pane --all-servers
%0   shop:0.0   claude    3203   /tmp/demo/shop    resume=7c1e52d0-3b1
%1   shop:0.1   codex     3205   /tmp/demo/blog    resume=0193c2aa-7f1
%2   shop:0.2   goose     3207   /tmp/demo/notes
%3   shop:1.0   unknown   -      /tmp/demo/shop    2 owners: codex 3209, goose 3211
```

<sub>Stand-in programs in a throwaway tmux server (paths shortened). The last pane runs `sh -c 'codex & goose & wait'`: two agents, so no guess.</sub>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/diagrams/owner.dark.png">
    <img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/diagrams/owner.light.png" width="560" alt="A tmux pane holds a shell and a start script, which are looked through. Below them runs claude, the owner of the pane. Its helper (codex mcp-server), a job it gave (codex exec) and a tool (ugrep) are not counted.">
  </picture>
</p>

## Why

When several coding agents run in tmux, scripts need to know which pane is which: to send a
message to the Codex pane, to resume the right session after a crash, to show a status line. The
obvious check, `ps -t <tty> | grep claude`, breaks the first week:

- a launcher (`zsh -lic my-claude`, `env FOO=1 codex`) hides the real program;
- Claude Code renames its process to its version number, and its children inherit that name;
- an agent's MCP servers and the other agents it starts look like owners;
- some agents re-exec themselves, so the same program appears twice;
- a shell started as `exec -a claude bash` is named claude but is not.

find-agent-pane answers from process evidence alone. It needs no hooks in the agents, no plugin,
and no state file, and it reports `unknown` with the candidates instead of guessing.

| | find-agent-pane | Hook-based indicators ([tmux-agent-indicator](https://github.com/accessd/tmux-agent-indicator), [tmux-agent-status](https://github.com/samleeney/tmux-agent-status)) | Managers ([claude-squad](https://github.com/smtg-ai/claude-squad), [tmux-agent-plane](https://github.com/zazencodes/tmux-agent-plane)) |
|---|---|---|---|
| Panes you started yourself | yes | yes, after installing hooks per agent | no, only panes they launched |
| Needs agent cooperation | no | yes (hooks or plugins) | no |
| Without hooks | process tree with the rules below | `ps -t <tty> \| grep -w name` | n/a |
| Running / waiting state | no | yes | yes |

Use a hook-based indicator if you want running/waiting state. Use find-agent-pane when you need to
know *which agent owns which pane* in panes you did not launch through a manager.

## Install

```sh
uv tool install find-agent-pane     # or: pipx install find-agent-pane
```

`pip install find-agent-pane` works too. Python 3.9 or newer; macOS and Linux.

## Quick start

```sh
find-agent-pane                    # agent panes on the current tmux server
find-agent-pane --all-servers      # every tmux server you run, including -S socket paths
find-agent-pane --agent codex      # only Codex panes (repeatable)
find-agent-pane --all              # include panes with no agent
find-agent-pane --json             # one JSON object per pane, for scripts
```

Send a message to the Codex pane:

```sh
pane=$(find-agent-pane --agent codex --json | head -1 | python3 -c 'import json,sys;print(json.load(sys.stdin)["pane_id"])')
tmux send-keys -t "$pane" 'run the tests' Enter
```

Columns: pane id, `session:window.pane`, agent (`*` marks a headless run such as `claude -p`),
owner pid, working directory, session hint, pane title. `unknown` rows show every candidate.

## How it decides

1. **One snapshot.** `ps -ww -e` and `tmux list-panes -a`, deduplicated across grouped sessions.
2. **Executable identity only.** The process name, then `argv[0]`, then the script a runtime
   (`node`, `bun`, `deno`, `python`) runs. Later arguments are never identity: a Codex prompt that
   mentions Claude stays Codex.
3. **Launchers are unwrapped.** `env A=1 X`, `sh -c X`, `zsh -lic X`. A shell's own `argv[0]` is
   ignored unless it names a program with `-c`, so `exec -a claude bash` is a shell. The agents that
   run below a launcher count, not the first word of its line: `sh -c 'codex & goose'` is two agents.
4. **Version-shaped names defer to `argv[0]`**, because Claude Code renames itself to its version.
5. **Helpers are work, not owners.** Headless flags (`-p`, `--print`), helper subcommands
   (`mcp-server`, `exec`, `app-server`, `run`) and tool runtimes below an agent are ignored. A
   helper alone in a pane is that pane's agent, marked headless.
6. **Outermost owner per branch.** An agent started by another agent's tool call is work.
7. **Same-agent chains collapse.** A shim hands ownership to the real binary (`node … crush` →
   `crush`); a child with the same executable is a clone (Gemini re-execs itself) and the parent
   keeps ownership.
8. **Two owners: the foreground one, or `unknown`.** When exactly one owner is in the foreground
   (`pgid == tpgid`) and the others are stopped, it wins. Otherwise the pane is `unknown` and
   `candidates` lists them all.

## Agents

Every family below was launched in a real tmux pane and its process tree checked.

| Agent | Recognised as |
|---|---|
| Claude Code | `claude` (native binary or `@anthropic-ai/claude-code`) |
| OpenAI Codex | `codex` (npm shim or native binary) |
| Gemini CLI | `node …/@google/gemini-cli/…` |
| Qwen Code | `node …/@qwen-code/qwen-code/…` |
| OpenCode | `opencode` |
| Amp | `amp` |
| Crush | `crush` (through its npm shim) |
| GitHub Copilot CLI | `copilot` (through its npm shim) |
| Cursor CLI | `cursor-agent` |
| Goose | `goose` |
| Aider | `aider` |
| Kimi Code | `kimi`, `kimi-code` |
| Antigravity | `agy`, `antigravity` |
| pi | `pi` |

Add your own agent or launcher alias in `~/.config/find-agent-pane/agents.json` (same shape as
the bundled [agents.json](find_agent_pane/agents.json)), or pass `--agents FILE`:

```json
{"families": {"myagent": {"executables": ["myagent"], "aliases": ["ma"], "entry_patterns": [],
  "helper_flags": ["--batch"], "helper_subcommands": [], "resume_patterns": []}}}
```

## Reference

```
find-agent-pane [--agent NAME]... [--json] [--all] [-L NAME | -S PATH | --all-servers]
                [--agents FILE]... [--version]
```

JSON fields: `pane_id`, `server`, `target`, `family`, `owner_pid`, `headless`, `cwd`,
`session_hint`, `title`, `evidence`, `candidates`.

Python:

```python
from find_agent_pane import Table, resolve_pane
from find_agent_pane.cli import snapshot

verdict = resolve_pane(pane_pid, snapshot(), Table.load())
verdict.family, verdict.owner_pid, verdict.session_hint
```

## Limits

- It says who owns a pane, not whether the agent is working or waiting.
- Panes of a tmux server whose socket file was deleted cannot be listed.
- On Linux and macOS only; tmux must be on `PATH`.
- An agent that is not in the table is not recognised; add it as shown above.

## Contributing

A pane it got wrong is the best contribution: see [CONTRIBUTING.md](CONTRIBUTING.md) for how to
capture it as a fixture.

## License

[MIT](LICENSE)
