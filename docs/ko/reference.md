# find-agent-pane 레퍼런스

[README](https://github.com/elfenomenokim/find-agent-pane/blob/main/README.ko.md) · [English](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/reference.md)

## 판별 방법

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/diagrams/owner.ko.dark.png">
    <img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/diagrams/owner.ko.light.png" width="560" alt="tmux 창 안의 셸과 실행 스크립트는 지나쳐 봅니다. 그 아래에서 도는 claude가 창의 주인이고, 주인이 띄운 보조, 작업, 도구는 세지 않습니다.">
  </picture>
</p>

1. **한 번에 읽기.** `ps -ww -e`와 `tmux list-panes -a`를 한 번씩 읽고, 묶음 세션 중복은 지웁니다.
2. **실행 파일로만 판별.** 프로세스 이름, 그다음 `argv[0]`, 그다음 런타임(`node`, `bun`, `deno`,
   `python`)이 실행하는 스크립트를 봅니다. 뒤에 오는 인자는 근거가 아닙니다. Claude를 언급하는
   Codex 프롬프트도 Codex입니다.
3. **실행기 벗기기.** `env A=1 X`, `sh -c X`, `zsh -lic X`. 셸의 `argv[0]`은 `-c`로 프로그램을
   지정할 때만 봅니다. 그래서 `exec -a claude bash`는 셸입니다. 실행기 줄의 첫 낱말이 아니라 그 아래에서
   도는 에이전트를 셉니다. `sh -c 'codex & goose'`는 에이전트가 둘입니다.
4. **버전 숫자 이름은 `argv[0]`을 따릅니다.** Claude Code가 자기 이름을 버전으로 바꾸기 때문입니다.
5. **보조 프로세스는 작업.** 에이전트 아래의 일회성 플래그(`-p`, `--print`), 보조 명령(`mcp-server`,
   `exec`, `app-server`, `run`), 도구 런타임은 제외합니다. 창에 보조 실행만 있으면 그것이 그 창의
   에이전트이고, 일회성 실행으로 표시합니다.
6. **가지마다 가장 바깥 주인.** 다른 에이전트가 도구 호출로 띄운 에이전트는 작업입니다.
7. **같은 에이전트 사슬 정리.** 감싼 실행기는 실제 프로그램에 주인 자리를 넘깁니다(`node … crush`
   → `crush`). 실행 파일이 같은 자식은 복제(Gemini는 자기를 다시 띄움)라서 부모가 주인입니다.
8. **주인이 둘이면 앞쪽 하나, 아니면 `unknown`.** 주인 하나만 앞에서 실행 중(`pgid == tpgid`)이고
   나머지가 모두 멈춰 있으면 그 하나를 고릅니다. 그 밖에는 `unknown`이고 `candidates`에
   모두 나옵니다.

## 에이전트

아래 에이전트는 모두 실제 tmux 창에서 띄워 프로세스 트리를 확인했습니다.

| 에이전트 | 알아보는 방법 |
|---|---|
| Claude Code | `claude` (네이티브 실행 파일 또는 `@anthropic-ai/claude-code`) |
| OpenAI Codex | `codex` (npm 실행기 또는 네이티브 실행 파일) |
| Gemini CLI | `node …/@google/gemini-cli/…` |
| Qwen Code | `node …/@qwen-code/qwen-code/…` |
| OpenCode | `opencode` |
| Amp | `amp` |
| Crush | `crush` (npm 실행기를 거침) |
| GitHub Copilot CLI | `copilot` (npm 실행기를 거침) |
| Cursor CLI | `cursor-agent` |
| Goose | `goose` |
| Aider | `aider` |
| Kimi Code | `kimi`, `kimi-code` |
| Antigravity | `agy`, `antigravity` |
| pi | `pi` |

## 에이전트 추가

직접 쓰는 에이전트나 실행기 별칭은 `~/.config/find-agent-pane/agents.json`에 넣거나
`--agents FILE`로 넘기면 됩니다. 형식은 기본 [agents.json](https://github.com/elfenomenokim/find-agent-pane/blob/main/find_agent_pane/agents.json)과 같습니다.

```json
{"families": {"myagent": {"executables": ["myagent"], "aliases": ["ma"], "entry_patterns": [],
  "helper_flags": ["--batch"], "helper_subcommands": [], "resume_patterns": []}}}
```

기본 표는 다음 짧은 이름도 에이전트로 읽습니다. `ccd`, `mccd`, `ccdo`, `ccds`, `ccdf`,
`ccsd`(Claude), `cy`, `gcy`, `gcy2`(Codex), `ky`, `mky`(Kimi), `ad`, `agy2`, `ad2`(Antigravity).
같은 이름의 다른 프로그램을 쓰면 그 에이전트로 나옵니다.

## 참고

```
find-agent-pane [--agent NAME]... [--json] [--all] [-L NAME | -S PATH | --all-servers]
                [--agents FILE]... [--version]
```

JSON 필드: `pane_id`, `server`, `target`, `family`, `owner_pid`, `headless`, `cwd`,
`session_hint`, `title`, `evidence`, `candidates`.

Python에서:

```python
from find_agent_pane import Table, resolve_pane
from find_agent_pane.cli import snapshot

verdict = resolve_pane(pane_pid, snapshot(), Table.load())
verdict.family, verdict.owner_pid, verdict.session_hint
```

`--agent`에는 에이전트 이름이나 실행 명령 이름(`claude-code`는 `claude`), `unknown`을 줍니다.
나온 것이 없으면 이유를 stderr에 한 줄로 알려 줍니다. `--json`일 때는 아무것도 출력하지 않습니다.

## 한계

- 창의 주인은 알려 주지만, 에이전트가 일하는 중인지 기다리는 중인지는 모릅니다.
- 이 컴퓨터의 프로세스만 읽습니다. `ssh` 너머나 컨테이너 안의 에이전트는 보이지 않습니다.
- 소켓 파일이 지워진 tmux 서버의 창은 읽을 수 없습니다.
- macOS와 Linux만 지원하고, `PATH`에 tmux가 있어야 합니다.
- 표에 없는 에이전트는 알아보지 못합니다. 위처럼 직접 추가하세요.
- 일반 출력은 빈 칸을 생략합니다. 창 ID 말고 다른 값이 필요하면 `--json`을 쓰세요.

## 다른 도구

| | find-agent-pane | 훅 기반 표시기 ([tmux-agent-indicator](https://github.com/accessd/tmux-agent-indicator), [tmux-agent-status](https://github.com/samleeney/tmux-agent-status)) | 관리 도구 ([claude-squad](https://github.com/smtg-ai/claude-squad)) |
|---|---|---|---|
| 직접 띄운 창 | 됨 | 됨, 훅을 설치한 뒤 | 자기가 띄운 세션을 다루는 도구 |
| 에이전트 협조 필요 | 아니오 | 훅이나 플러그인 | 아니오 |
| 실행 중·대기 상태 | 모름 | 앎 | 앎 |

에이전트가 일하는 중인지 보려면 훅 기반 표시기를, 한곳에서 띄우고 검토하려면 관리 도구를,
어느 창에 어느 에이전트가 있는지 알려면 find-agent-pane을 쓰세요.
