# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses `MAJOR.MINOR.PATCH`.

## [0.1.2] - 2026-12-26

### Fixed

- With no tmux server, no matching pane or a mistyped `--agent`, the command printed nothing.
  It now says why on stderr; an unknown `--agent` name is an error that lists the known ones.
- `--agent` accepts a command name of an agent (`claude-code` means `claude`).
- Without tmux installed it printed a traceback; it now says tmux is missing.
- A missing `--agents` file was ignored, and a broken one printed a traceback; both are reported.

### Changed

- A process listed as `pi --import=...` (a wrapper around Pi) is read as `pi`.
- README rewritten around one example with a recorded demo; the rules, the agent table and the
  comparison moved to `docs/reference.md` and `docs/ko/reference.md`. The `send-keys` example no
  longer types into the current pane when no Codex pane exists.

## [0.1.1] - 2026-12-24

### Fixed

- A pane whose shell line starts several agents (`sh -c 'codex & goose & wait'`) was reported as the first one. The
  search stopped at the shell, because its line names an agent. It now looks below the launcher: two live agents are
  `unknown` with both as candidates, and when only the second one is left, that one owns the pane.

## [0.1.0] - 2026-11-21

### Added

- `find-agent-pane` CLI and `find_agent_pane` module: one `ps` snapshot and one `tmux list-panes`,
  owner per pane by executable identity, launcher unwrap, helper and clone exclusion, outermost
  owner per branch, job-control tie-break, `unknown` with evidence.
- Agent table (`agents.json`) for claude, codex, kimi, agy, pi, gemini, qwen, opencode, amp, crush,
  copilot, cursor-agent, goose and aider, each measured in a live pane; extensible with `--agents`
  or `~/.config/find-agent-pane/agents.json`.
- `--all-servers` reads every tmux server of the user, including servers on `-S` paths.
- 51 fixtures from real panes on macOS and Linux plus incident-derived cases.
