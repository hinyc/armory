---
name: armory-update
description: Update the installed armory plugin or extension in Claude Code, ChatGPT/Codex, or Gemini CLI. Use for "armory update", "armory 업데이트", or an explicit invocation of this skill.
---

# armory-update

현재 스킬을 실행 중인 앱과 armory의 설치 출처를 확인하고 아래에서 해당하는 절차 하나를 실행한다. 사용자가 대상을 명시했다면 그 앱을 선택한다. 선택한 모델 이름이나 PATH에 있는 실행 파일만으로 앱을 추정하지 않는다. 같은 이름의 설치가 여러 개면 현재 쓰는 출처와 설치 범위를 확인한다.

이 스킬은 설치된 armory를 갱신한다. 프로젝트의 `war-room/` 템플릿을 갱신하는 요청은 `war-room` 스킬의 업데이트 절차를 사용한다.

## Claude Code

`claude plugin list --json`에서 `armory@armory`의 설치와 범위를 확인한다. 등록된 armory 마켓플레이스를 갱신한 뒤 플러그인을 업데이트한다.

```sh
claude plugin marketplace update armory
claude plugin update armory@armory
```

여러 범위에 설치되어 있으면 현재 설치의 `--scope`를 지정한다. `claude plugin list --json`으로 결과를 확인하고, 현재 세션에 반영하려면 Claude Code를 다시 시작한다. [Claude Code 플러그인 관리](https://code.claude.com/docs/en/plugins/install)

## Codex CLI 및 ChatGPT 데스크톱의 로컬 설치

`codex plugin list --marketplace armory --json`과 `codex plugin marketplace list --json`으로 설치 상태와 출처를 확인한다. Git 마켓플레이스면 먼저 스냅샷을 갱신한다. 로컬 경로 마켓플레이스면 기존 경로에서 제공하는 파일로 설치를 갱신하므로 첫 명령을 건너뛴다.

```sh
codex plugin marketplace upgrade armory
codex plugin add armory@armory --json
```

스냅샷 갱신이 실패하면 두 번째 명령을 실행하기 전에 오류를 확인한다. 설치 결과의 버전과 경로를 확인한 뒤 Codex에서 새 세션을 열거나 ChatGPT 데스크톱을 다시 시작한다. [Codex 플러그인 명령어](https://learn.chatgpt.com/docs/developer-commands?surface=app#codex-plugin)

## ChatGPT에서 관리하는 설치

- **GitHub 마켓플레이스에서 가져온 설치**는 대상 워크스페이스의 **관리자 콘솔 → 플러그인 → 마켓플레이스 → armory → Sync now**에서 동기화하고 결과를 확인한다. 관리자 권한이 필요한 경우 그 단계를 알린다. [GitHub 마켓플레이스 동기화](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github)
- **ZIP으로 업로드한 설치**는 반영할 커밋을 확인한 armory 체크아웃의 루트에서 `git archive --format=zip --output=<새_ZIP_경로> HEAD plugin.json LICENSE skills/`로 ZIP을 만든다. 기존 플러그인 상세의 **Upload new version**에서 그 ZIP을 사용한다. UI 또는 업로드 권한이 없으면 만들 수 있는 경우 ZIP을 제공하고, 남은 단계를 알린다. [ChatGPT 플러그인 ZIP 업데이트](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)

## Gemini CLI

`gemini extensions list`에서 armory의 출처와 버전을 확인한 뒤 `gemini extensions update armory`를 실행한다. 로컬 경로를 `link`한 설치는 연결된 파일을 바로 읽으므로 해당 경로의 버전을 확인한다. 갱신 결과를 `gemini extensions list`로 확인하고, 새 Gemini 세션에서 스킬을 다시 불러온다. [Gemini CLI 확장 관리](https://google-gemini.github.io/gemini-cli/docs/extensions/)

## 결과

실행한 앱, 설치 출처, 확인한 버전 또는 갱신 상태를 보고한다. 설치를 찾지 못했거나 권한이나 도구가 없으면 필요한 단계만 안내한다. 현재 등록 경로와 설치 범위를 유지하고, 업데이트 중 프로젝트 파일이나 로컬 체크아웃을 자동으로 수정하지 않는다.
