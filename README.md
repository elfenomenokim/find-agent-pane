<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/logo.svg" width="96" height="96" alt="Four tmux panes, one highlighted">

# find-agent-pane

**See which coding agent is in each tmux pane.**

[한국어](https://github.com/elfenomenokim/find-agent-pane/blob/main/README.ko.md) · [Install](#install) · [First use](#first-use) · [Reference](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/reference.md)

[![PyPI](https://img.shields.io/pypi/v/find-agent-pane)](https://pypi.org/project/find-agent-pane/)
[![tests](https://github.com/elfenomenokim/find-agent-pane/actions/workflows/tests.yml/badge.svg)](https://github.com/elfenomenokim/find-agent-pane/actions/workflows/tests.yml)
[![license](https://img.shields.io/github/license/elfenomenokim/find-agent-pane)](https://github.com/elfenomenokim/find-agent-pane/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/demo/find-agent-pane-dark.gif">
    <img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/demo/find-agent-pane.gif" width="880" alt="find-agent-pane --all prints one line per pane: claude, codex, unknown where two agents share a pane, and a plain shell">
  </picture>
</p>

With several coding agents in tmux, a script or a person has to know which pane is which. find-agent-pane reads the processes behind each pane and names the agent that runs there.

Use it to:

- send a message to the Codex pane from a script
- find which pane holds a session you started with its ID
- list every agent you left running, across tmux servers

## Why use it

- **Nothing to set up in the agents.** No hooks, no plugin, no state file. Panes you opened yourself count.
- **It looks past the noise.** Start scripts are looked through. An agent's MCP servers, jobs and tools are not counted.
- **It does not guess.** Two agents in one pane show as `unknown`, with both named.
- **Scripts can read it.** `--json` prints one object per pane, and there is a Python function.

It knows Claude Code, Codex, Gemini CLI, Qwen Code, OpenCode, Amp, Crush, GitHub Copilot CLI, Cursor CLI, Goose, Aider, Kimi Code, Antigravity and pi. To see whether an agent is working or waiting, another tool fits better: see the [comparison](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/reference.md#other-tools).

## Install

You need macOS or Linux, tmux and Python 3.9 or newer. Windows itself is not supported.

With [uv](https://docs.astral.sh/uv/getting-started/installation/):

```sh
uv tool install find-agent-pane
```

Or `pipx install find-agent-pane`.

## First use

**1. Run an agent in tmux.** Start a session and your agent as you usually do:

```sh
tmux new -s shop
claude
```

**2. Open another window** with `Ctrl-b c`.

**3. List the panes.**

```sh
find-agent-pane --all
```

After steps 1 and 2 you get two lines, your agent and a `-`. With more agents running it looks like this:

```text
%0   shop:0.0   claude    4970   ~/shop    resume=7c1e52d0-3b1
%1   shop:1.0   codex     4972   ~/blog
%2   shop:2.0   unknown   -      ~/notes   2 owners: codex 4978, goose 4980
%3   shop:3.0   -         -      ~/shop
```

Tabs separate the pane, its place, the agent, its process ID and its folder. `resume=` shows the start of a session ID, only when the agent was started with one. A pane title, if set, comes last. Without `--all` you see agent panes only.

To type a message into the first Codex pane, without pressing Enter:

```sh
pane=$(find-agent-pane --agent codex | head -1 | cut -f1)
[ -n "$pane" ] && tmux send-keys -t "$pane" 'run the tests'
```

Other options: `--all-servers` reads all your tmux servers, `--agent claude` filters, `--json` is for scripts.

## Before you use it

- It tells who is in a pane, not whether the agent is busy or waiting.
- It reads processes on this machine only. An agent over `ssh` or inside a container is not seen.
- `send-keys` types into a live pane. Look at the pane before you press Enter: it may be asking you to approve something.
- A few short command names are read as agents: `cy` (Codex), `ky` (Kimi), `ad` (Antigravity), `ccd` (Claude).
- An agent it does not know shows as `-`, the same as a plain shell. You can [add it](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/reference.md#add-an-agent).
- The output holds folder paths and pane titles. Check it before you paste it in public.

How it decides, every option and the JSON fields are in the [reference](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/reference.md).

[Changelog](https://github.com/elfenomenokim/find-agent-pane/blob/main/CHANGELOG.md) · [Contributing](https://github.com/elfenomenokim/find-agent-pane/blob/main/CONTRIBUTING.md) · [Security](https://github.com/elfenomenokim/find-agent-pane/blob/main/SECURITY.md) · [Report a wrong pane](https://github.com/elfenomenokim/find-agent-pane/issues/new/choose)

---

If it found the pane you were looking for, a [star](https://github.com/elfenomenokim/find-agent-pane) helps others find it.

[MIT licence](https://github.com/elfenomenokim/find-agent-pane/blob/main/LICENSE)
