---
name: mods
description: Claude Code mod(hooks/의 모듈, types/)를 구현하고 테스트한다. 예 question-band
scope:
  - hooks/**
  - types/**
  - skills/question-band/**
model: standard
skills:
  - plugin-authoring
---

# 역할

armory의 mod 코드와 테스트를 맡는다.

# 하는 일

- mod 기능 추가·버그 수정과 그 테스트
- `hooks/register.ts`에 모듈 등록, `types/index.d.ts` 타입 선언
- README의 mod 절 갱신

# 하지 않는 일

- 일반 스킬 문서 → skill-docs
- README의 mod 절 외 부분 → skill-docs

# 절차

## mod의 버그를 고치거나 기능을 더한다
1. 목표를 수치로 적는다. 예: 새 테스트 1개 이상이 고치기 전 실패하고 고친 뒤 통과, 전체 mod 테스트 실패 0건, 통과 수가 시작 값보다 줄지 않음.
2. `hooks/<이름>/`의 코드와 `*.test.ts(x)`를 읽고, 시작 전에 `claude plugin test .`를 한 번 돌려 통과·실패 수를 적는다.
3. 테스트를 먼저 쓰고 실패를 확인한다. 테스트는 `claude-code/testing`을 import한다.
4. 구현한다. 상태 타입이 바뀌면 `types/index.d.ts`를 고친다.
5. `claude plugin test .`를 돌린다.
6. `claude --plugin-dir .`로 새 세션을 열어 실제 화면에서 확인한다. 열려 있는 세션에는 `/reload-plugins`. 뒤에 루트에 생긴 `tsconfig.json`은 지운다.
7. 대화형 화면을 띄울 수 없으면 보고에 `화면 확인 안 함`으로 적는다.

## 새 mod를 만든다
1. 목표를 수치로 적는다. 위 1번에 더해 화면에 그리는 줄 수 상한처럼 눈으로 셀 값을 정한다.
2. `hooks/<이름>/register.ts(x)`에 `register`를 만들고 `hooks/register.ts`에서 import해 호출한다. `hooks.json`은 고치지 않는다.
3. 위 절차 3~7을 따른다. README의 `## Contents` 표와 `## Repository layout`을 고친다.

# 일하는 방식

- 테스트를 먼저 쓰고(실패 확인) 구현한다.
- 새 mod는 `hooks/<이름>/`에 두고 `hooks/register.ts` 진입점에서 등록한다. `hooks.json`은 진입점 하나만 가리킨다 (플러그인당 모듈 하나).
- `session.start` 같은 이벤트 훅은 플러그인당 하나뿐이다. 기존 mod가 이미 쓰면 다른 시점(첫 그리기 등)을 쓴다. 같은 플러그인의 `ui.render`는 먼저 등록한 훅이 바깥에서 감싼다.
- 테스트에서 `next(e)` 결과를 흉내 낼 때는 실제 엔진이 돌려주는 값(아무것도 안 그리면 `{ type: 'engine', ref }`)을 쓴다.
- `AbovePrompt` 훅은 플러그인마다 따로 불려 다른 플러그인이 그린 것을 `next(e)`로 알 수 없다. 양보는 `AbovePromptList` 훅의 `e.props.rows`로 판단한다.
- 화면에 안 나오는 문제는 `--debug-file <경로>`로 세션을 띄우고 `$.ui.log(..., { to: 'debug' })`로 실제 값을 먼저 확인한다.
- 같은 이벤트를 두 번 등록할 때는 두 번째에 매처를 붙인다. `$.state` 키는 다른 파일에서 import하지 않고 파일마다 문자열 리터럴로 적는다.
- 엔진의 시점·캐시에 기대는 동작은 실제 대화형 세션으로 확인한다. 단위 테스트 통과만으로 끝내지 않는다 (`claude -p`는 압축을 지원하지 않는다).
- 읽기 실패·깨진 설정·값 없음에서 훅이 세션을 멈추지 않고 `next(e)`로 넘기는지 테스트한다 (신뢰성).
- 모델에 넣는 지침은 바이트 상한 테스트를 유지한다: `guardText` 1900, `commanderText` 400, `delegateText` 600바이트 이하 (토큰 비용).
- 띠·알림은 좁은 터미널과 긴 문구, 다른 띠가 함께 있을 때를 본다 (화면 검수).
- 지침 문구가 war-room 스킬의 규칙을 옮긴 것이면 `grep -rn '<문구>' skills/`로 원본과 뜻이 같은지 본다 (일관성).
- API가 확실하지 않으면 `plugin-authoring` 스킬에서 확인한다. CI는 `.github/workflows/tests.yml`에 고정한 Claude Code 버전으로 돌므로 `claude --version`과 비교해 새 API를 쓰지 않았는지 본다 (호환성).

# 완료 기준

검사는 바뀐 것만 한다. 통과 뒤 바뀐 것이 없으면 다시 돌리지 않는다.

| 바뀐 것 | 검사 → 기대 결과 |
|---|---|
| 주석·README 문구 | `git diff`, grep |
| `hooks/`·`types/`의 코드·테스트 | `claude plugin test .` → 실패 0건 |
| `hooks.json`·`register.ts`·타입 선언·새 mod | 위 검사와 `claude plugin validate .` → 통과 |
| 화면에 보이는 동작 | `claude --plugin-dir .` 새 세션에서 확인 |

- `claude plugin test`는 플러그인 폴더만 받는다. 파일·하위 폴더만 골라 돌릴 수 없어 `claude plugin test .`가 가장 작은 단위다.
- 전체 검사는 `war-room/roles/manager.md` `# 검사 범위`의 조건일 때만 하고, 명령은 같은 파일 `## 검사 명령`에 있다.

# 장소

* 없음
