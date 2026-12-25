<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/logo.svg" width="96" height="96" alt="tmux 창 네 개 중 하나가 강조된 로고">

# find-agent-pane

**tmux pane마다 어떤 코딩 에이전트가 있는지 바로 봅니다.**

[English](https://github.com/elfenomenokim/find-agent-pane/blob/main/README.md) · [설치](#설치) · [처음 쓰기](#처음-쓰기) · [레퍼런스](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/ko/reference.md)

[![PyPI](https://img.shields.io/pypi/v/find-agent-pane)](https://pypi.org/project/find-agent-pane/)
[![tests](https://github.com/elfenomenokim/find-agent-pane/actions/workflows/tests.yml/badge.svg)](https://github.com/elfenomenokim/find-agent-pane/actions/workflows/tests.yml)
[![license](https://img.shields.io/github/license/elfenomenokim/find-agent-pane)](https://github.com/elfenomenokim/find-agent-pane/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/demo/find-agent-pane-dark.gif">
    <img src="https://raw.githubusercontent.com/elfenomenokim/find-agent-pane/main/docs/demo/find-agent-pane.gif" width="880" alt="find-agent-pane --all을 치면 창마다 claude, codex, 둘이라서 unknown, 에이전트 없음이 한 줄씩 나옵니다">
  </picture>
</p>

tmux에 코딩 에이전트를 여러 개 띄워 두면 어느 pane에 무엇이 있는지 헷갈립니다. find-agent-pane은 pane 안에서 도는 프로세스를 읽어 거기 있는 에이전트를 알려 줍니다.

이럴 때 씁니다.

- 스크립트에서 Codex pane을 골라 메시지를 넣을 때
- ID를 지정해 띄운 세션이 어느 pane에 있는지 찾을 때
- 여러 tmux 서버에 띄워 둔 에이전트를 한꺼번에 확인할 때

## 왜 쓰나

- **에이전트에 손댈 것이 없습니다.** 훅, 플러그인, 상태 파일이 필요 없습니다. 직접 연 pane도 그대로 잡힙니다.
- **딸린 프로세스를 걸러 냅니다.** 실행 스크립트 너머의 실제 에이전트를 찾고, 에이전트가 띄운 MCP 서버, 작업, 도구는 세지 않습니다.
- **애매하면 추측하지 않습니다.** 한 pane에 에이전트가 둘이면 `unknown`으로 두고 둘 다 적습니다.
- **스크립트가 읽기 쉽습니다.** `--json`은 pane마다 객체 하나를 냅니다. Python 함수도 있습니다.

Claude Code, Codex, Gemini CLI, Qwen Code, OpenCode, Amp, Crush, GitHub Copilot CLI, Cursor CLI, Goose, Aider, Kimi Code, Antigravity, pi를 알아봅니다. 에이전트가 일하는 중인지 기다리는 중인지 보려면 다른 도구를 쓰세요. [비교](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/ko/reference.md#다른-도구)를 보세요.

## 설치

macOS나 Linux, tmux, Python 3.9 이상이 필요합니다. Windows 자체는 지원하지 않습니다.

[uv](https://docs.astral.sh/uv/getting-started/installation/)로 설치합니다.

```sh
uv tool install find-agent-pane
```

`pipx install find-agent-pane`로 설치해도 됩니다.

## 처음 쓰기

**1. tmux에서 에이전트를 띄웁니다.** 세션을 만들고 평소처럼 실행합니다.

```sh
tmux new -s shop
claude
```

**2. `Ctrl-b c`로 새 창(window)을 엽니다.**

**3. pane 목록을 봅니다.**

```sh
find-agent-pane --all
```

1, 2번만 했다면 에이전트 줄과 `-` 줄, 두 줄이 나옵니다. 에이전트를 더 띄우면 이렇게 보입니다.

```text
%0   shop:0.0   claude    4970   ~/shop    resume=7c1e52d0-3b1
%1   shop:1.0   codex     4972   ~/blog
%2   shop:2.0   unknown   -      ~/notes   2 owners: codex 4978, goose 4980
%3   shop:3.0   -         -      ~/shop
```

탭으로 나눈 칸은 pane ID, 위치, 에이전트, 프로세스 ID, 폴더입니다. `resume=`은 세션 ID를 지정해 띄웠을 때만 ID 앞부분을 보여 줍니다. pane 제목이 있으면 맨 뒤에 붙습니다. `--all`을 빼면 에이전트가 있는 pane만 나옵니다.

첫 번째 Codex pane에 글을 넣으려면 이렇게 합니다. Enter는 누르지 않습니다.

```sh
pane=$(find-agent-pane --agent codex | head -1 | cut -f1)
[ -n "$pane" ] && tmux send-keys -t "$pane" 'run the tests'
```

자주 쓰는 옵션은 셋입니다. `--all-servers`는 모든 tmux 서버를 읽고, `--agent claude`는 골라 보고, `--json`은 스크립트용입니다.

## 알아 둘 것

- pane의 주인이 누구인지만 알려 줍니다. 일하는 중인지는 모릅니다.
- 이 컴퓨터의 프로세스만 봅니다. `ssh` 너머나 컨테이너 안의 에이전트는 안 보입니다.
- `send-keys`는 켜져 있는 pane에 그대로 입력합니다. 승인을 묻는 중일 수 있으니 화면을 보고 Enter를 누르세요.
- 짧은 명령 이름 몇 개는 에이전트로 읽습니다. `cy`(Codex), `ky`(Kimi), `ad`(Antigravity), `ccd`(Claude)입니다.
- 모르는 에이전트는 빈 셸처럼 `-`로 나옵니다. [직접 추가](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/ko/reference.md#에이전트-추가)할 수 있습니다.
- 출력에는 폴더 경로와 pane 제목이 들어갑니다. 공개된 곳에 붙이기 전에 확인하세요.

판별 방법, 전체 옵션, JSON 필드는 [레퍼런스](https://github.com/elfenomenokim/find-agent-pane/blob/main/docs/ko/reference.md)에 있습니다.

[변경 기록](https://github.com/elfenomenokim/find-agent-pane/blob/main/CHANGELOG.md) · [기여하기](https://github.com/elfenomenokim/find-agent-pane/blob/main/CONTRIBUTING.md) · [보안](https://github.com/elfenomenokim/find-agent-pane/blob/main/SECURITY.md) · [잘못 잡은 pane 알리기](https://github.com/elfenomenokim/find-agent-pane/issues/new/choose)

---

찾던 pane을 찾아 줬다면 [별](https://github.com/elfenomenokim/find-agent-pane)을 눌러 주세요. 다른 사람이 찾는 데 도움이 됩니다.

[MIT 라이선스](https://github.com/elfenomenokim/find-agent-pane/blob/main/LICENSE)
