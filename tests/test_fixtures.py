"""Every fixture is a real (or incident-derived) pane: its process subtree and the expected owner."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from find_agent_pane.core import Proc, Table, classify, resolve_pane  # noqa: E402

FIXTURES = sorted((Path(__file__).parent / "fixtures").glob("*.json"))
TABLE = Table.load()


def load(path):
    d = json.loads(path.read_text())
    procs = {p["pid"]: Proc(p["pid"], p["ppid"], p.get("ucomm", ""), p.get("args", ""),
                            p.get("pgid") or 0, p.get("tpgid") or 0, p.get("stat", ""), p.get("tty", ""))
             for p in d["processes"]}
    root = (d.get("pane") or {}).get("pane_pid")
    if not root or root not in procs:          # non-pane captures: start at the top of the tree
        root = next(p.pid for p in procs.values() if p.ppid not in procs)
    return d, procs, root


@pytest.mark.parametrize("path", FIXTURES, ids=[p.stem for p in FIXTURES])
def test_fixture(path):
    d, procs, root = load(path)
    verdict = resolve_pane(root, procs, TABLE)
    expected = d["expected_family"]
    expected = None if expected in ("shell", "none") else expected
    assert verdict.family == expected, f"{verdict.evidence} | fixture: {d['evidence']}"
    if "expected_owner_pid" in d:
        assert verdict.owner_pid == d["expected_owner_pid"], verdict.evidence


def test_fixture_count():
    assert len(FIXTURES) >= 38


def P(ucomm, args, pid=10, ppid=1):
    return Proc(pid, ppid, ucomm, args)


def test_spoofed_argv0_on_a_shell_is_not_an_agent():
    assert classify(P("bash", "claude --noprofile --norc -i"), TABLE)[0] is None


def test_version_ucomm_defers_to_argv0():
    assert classify(P("2.1.328", "claude --resume x"), TABLE)[0] == "claude"
    assert classify(P("2.1.328", "ugrep -n foo"), TABLE)[0] is None


def test_task_prose_never_identifies():
    assert classify(P("codex", "codex 'ask claude about it'"), TABLE)[0] == "codex"
    assert classify(P("python3", "python3 tool.py --name claude"), TABLE)[0] is None


def test_launcher_unwrap():
    assert classify(P("zsh", "zsh -lic 'ccd --model opus'"), TABLE)[0] == "claude"
    assert classify(P("env", "env FOO=1 BAR=2 codex"), TABLE)[0] == "codex"
    assert classify(P("zsh", "zsh -i"), TABLE)[0] is None


def test_helpers_are_flagged():
    assert classify(P("codex", "codex mcp-server"), TABLE)[1] is True
    assert classify(P("2.1.3", "claude -p hi --output-format stream-json"), TABLE)[1] is True
    assert classify(P("claude", "claude"), TABLE)[1] is False


def test_runtime_entry_scripts():
    assert classify(P("node", "node /x/node_modules/@google/gemini-cli/bundle/gemini.js"), TABLE)[0] == "gemini"
    assert classify(P("node", "node /x/node_modules/@qwen-code/qwen-code/cli-entry.js"), TABLE)[0] == "qwen"
    assert classify(P("node", "node /x/node_modules/@charmland/crush/run-crush.js"), TABLE)[0] == "crush"


def test_session_hint():
    d = {1: P("zsh", "-zsh", 1, 0), 2: P("claude", "claude --resume 9f0c1d2e-aaaa-bbbb-cccc-ddddeeeeffff", 2, 1)}
    assert resolve_pane(1, d, TABLE).session_hint == "9f0c1d2e-aaaa-bbbb-cccc-ddddeeeeffff"


def tree(*rows):
    return {pid: Proc(pid, ppid, ucomm, args, 1, 1, "S+") for pid, ppid, ucomm, args in rows}


def test_a_shell_line_counts_the_agents_it_runs():
    shell = (1, 0, "sh", "sh -c codex & goose & wait")
    both = resolve_pane(1, tree(shell, (2, 1, "codex", "codex"), (3, 1, "goose", "goose")), TABLE)
    assert (both.family, both.candidates) == ("unknown", [(2, "codex"), (3, "goose")])
    twice = resolve_pane(1, tree(shell, (2, 1, "codex", "codex"), (3, 1, "codex", "codex")), TABLE)
    assert twice.family == "unknown"
    left = resolve_pane(1, tree(shell, (3, 1, "goose", "goose")), TABLE)
    assert (left.family, left.owner_pid) == ("goose", 3)


def test_a_launcher_still_stands_for_its_only_agent():
    launcher = (1, 0, "zsh", "zsh -lic 'codex resume 0193c2aa-7f10-7abc-8def-5566778899aa'")
    alone = resolve_pane(1, tree(launcher), TABLE)
    assert (alone.family, alone.owner_pid) == ("codex", 1)
    child = resolve_pane(1, tree(launcher, (2, 1, "codex", "codex")), TABLE)
    assert (child.family, child.owner_pid, child.session_hint) == \
        ("codex", 2, "0193c2aa-7f10-7abc-8def-5566778899aa")
    helper = resolve_pane(1, tree(launcher, (2, 1, "codex", "codex app-server")), TABLE)
    assert (helper.family, helper.owner_pid, helper.headless) == ("codex", 1, False)


def test_the_command_says_why_it_lists_nothing(monkeypatch, capsys):
    from find_agent_pane import cli

    pane = dict(zip(cli.FIELDS, ["%0", "10", "", "/tmp", "t", "s", "0", "0"]), server="default")
    monkeypatch.setattr(cli.shutil, "which", lambda name: "/usr/bin/tmux")
    monkeypatch.setattr(cli, "snapshot", lambda: tree((10, 1, "claude", "claude")))
    monkeypatch.setattr(cli, "panes", lambda prefix, errors=None: [dict(pane)])

    assert cli.main(["--agent", "claude-code", "--json"]) == 0      # an alias is the family
    assert json.loads(capsys.readouterr().out)["family"] == "claude"
    assert cli.main(["--agent", "codex"]) == 0
    assert capsys.readouterr().err == "find-agent-pane: no codex pane among 1 (--all lists every pane)\n"
    with pytest.raises(SystemExit):
        cli.main(["--agent", "claud"])
    assert "unknown agent 'claud'; known: agy, aider" in capsys.readouterr().err

    monkeypatch.setattr(cli, "panes", lambda prefix, errors: errors.append("no server running on /x") or [])
    assert cli.main([]) == 0
    assert capsys.readouterr() == ("", "find-agent-pane: no tmux server to read (no server running on /x)\n")

    monkeypatch.setattr(cli.shutil, "which", lambda name: None)
    assert cli.main([]) == 1
    assert "tmux is not installed" in capsys.readouterr().err
