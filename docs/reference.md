# find-agent-pane reference

[README](https://github.com/elfenomenokim/find-agent-pane/blob/main/README.md) · [한국어](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/ko/reference.md)

## How it decides

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/diagrams/owner.dark.png">
    <img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/diagrams/owner.light.png" width="560" alt="The shell and start script in a pane are looked through. claude below them owns the pane. Its helper, job and tool are not counted.">
  </picture>
</p>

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

## Add an agent

Add your own agent or launcher alias in `~/.config/find-agent-pane/agents.json` (same shape as
the bundled [agents.json](https://github.com/elfenomenokim/find-agent-pane/blob/main/find_agent_pane/agents.json)), or pass `--agents FILE`:

```json
{"families": {"myagent": {"executables": ["myagent"], "aliases": ["ma"], "entry_patterns": [],
  "helper_flags": ["--batch"], "helper_subcommands": [], "resume_patterns": []}}}
```

The bundled table also reads these short names as agents: `ccd`, `mccd`, `ccdo`, `ccds`,
`ccdf`, `ccsd` (Claude), `cy`, `gcy`, `gcy2` (Codex), `ky`, `mky` (Kimi), `ad`, `agy2`,
`ad2` (Antigravity). A program of yours with one of these names is reported as that agent.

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

`--agent` takes a family name or one of its command names (`claude-code` is `claude`), or
`unknown`. When nothing is listed, a line on stderr says why; `--json` prints nothing then.

## Limits

- It says who owns a pane, not whether the agent is working or waiting.
- It reads the processes of this machine. An agent reached over `ssh`, or running inside a
  container, is not seen.
- Panes of a tmux server whose socket file was deleted cannot be listed.
- macOS and Linux only; `tmux` must be on `PATH`.
- An agent that is not in the table is not recognised; add it as shown above.
- Plain output leaves out empty columns, so scripts that need more than the pane ID should use `--json`.

## Other tools

| | find-agent-pane | Hook-based indicators ([tmux-agent-indicator](https://github.com/accessd/tmux-agent-indicator), [tmux-agent-status](https://github.com/samleeney/tmux-agent-status)) | Managers ([claude-squad](https://github.com/smtg-ai/claude-squad)) |
|---|---|---|---|
| Panes you started yourself | yes | yes, after installing hooks | made for sessions it starts |
| Needs agent cooperation | no | hooks or plugins | no |
| Running or waiting state | no | yes | yes |

Use a hook-based indicator to see whether an agent is working. Use a manager to start and
review agents from one place. Use find-agent-pane to learn which agent is in which pane.
