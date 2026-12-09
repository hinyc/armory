---
name: doc-keeper
description: Use when the user wants to create, update, confirm or tidy project documents (architecture, design docs, meeting notes, decision records, test items, test scenarios, test progress) kept as Markdown originals with generated HTML and one hub page of "what to check now". Triggers include "문서 정리", "문서 확정", "기준 문서", "회의록 정리", "회의록 작성", "설계서 작성", "결정사항 기록", "테스트 항목", "테스트 시나리오", "테스트 진행상황", "문서 목록 갱신", "doc-keeper". Not for issue or progress dashboards (status-dashboard), screen design documents captured from a running app (screen-spec), one-off artifact pages (artifact-frames), AI work logs of a war-room/ project (war-room), or asking the user questions (question-board).
---

# 프로젝트 문서 관리 (doc-keeper)

AI가 문서를 대량으로 만들어도 사람이 읽을 양은 늘지 않게 한다. 문서를 버릴 것과 기준으로 삼을 것으로 나누고, 사람이 지금 확인할 것만 허브 한 장(`docs/index.html`)에 모은다.

- 원본은 Markdown이다. 사람이 볼 HTML(문서별, 허브)과 AI용 목록 `INDEX.md`는 스크립트가 원본에서 만든다. 생성물은 손으로 고치지 않는다.
- 상태는 문서 맨 위 메타데이터 하나(`draft → reviewed → final`, 끝나면 `archived`)다. 상태가 바뀌어도 파일은 옮기지 않는다.
- 덮어쓰기가 기본이다. 이력은 git에 맡기고, 날짜별 파일은 회의록과 raw만 쓴다.
- 지금은 1단계(로컬)다. 아티팩트로 올리는 2단계는 아직 없다. 요청받으면 아직 없다고 알린다.

## 다른 스킬과의 경계

| 요청 | 쓰는 스킬 |
|---|---|
| 아키텍처·설계서·회의록·결정사항·테스트 문서, 문서 목록·확정·정리 | 이 스킬 |
| 이슈·작업 진행 대시보드 | `status-dashboard` |
| 실행 중인 앱을 찍은 화면설계서 | `screen-spec`이 만들고, 여기서는 `.doc-keeper.json`의 `links`로 허브에 링크만 건다 |
| 한 번 올리는 아티팩트 페이지 | `artifact-frames` |
| 역할 에이전트의 작업·결정 기록 | `war-room` (아래 "war-room을 쓰는 프로젝트") |
| 사용자에게 물을 질문 | `question-board` |

기존 문서는 자동으로 옮기지 않는다. 사용자가 "기존 문서 등록"을 요청했을 때만, 그 파일을 종류 폴더로 복사하고 메타데이터를 붙인다.

## 폴더 구조

```
docs/
  index.html  INDEX.md        build가 만든다 (손으로 고치지 않는다)
  architecture/ design/ decisions/ meetings/ tests/    MD 원본 + 생성 HTML
  memo/                       AI 작업 메모 (MD만, HTML 없음)
  raw/                        초안·로그. git에서 빠진다. 읽지 않는다
  archive/YYYY-MM/            sweep --apply가 옮긴다. 검사·목록에서 빠진다
  .doc-keeper.json            설정
```

| type | 폴더 | 평소 상태 | 비고 |
|---|---|---|---|
| architecture | `architecture/` | draft → final | |
| design | `design/` | draft → final | |
| decision | `decisions/` | final | 한 파일, 지금 유효한 결정만 |
| meeting | `meetings/` | draft | 날짜별 파일, 결정을 옮기면 archived |
| test-items, test-scenario | `tests/` | draft → final | 고정 표, 통과·실패 수를 센다 |
| memo | `memo/` | 덮어쓰기 | HTML을 만들지 않고 허브에는 결론 한 줄만 |

- 종류 폴더 아래 하위 폴더를 둘 수 있다. `type`과 폴더가 맞지 않으면 check가 실패한다.
- `docs/` 바로 아래에는 `INDEX.md` 말고 `.md`를 두지 않는다.
- 종류별 쓰는 법은 `references/doc-types.md`다.

## 스크립트 경로

`SKILL_DIR`은 이 SKILL.md가 있는 폴더의 절대 경로다. 명령은 프로젝트 루트에서 돌리고, 문서 폴더 기본값은 `./docs`다. Python 3.9+ 표준 라이브러리만 쓴다.

```sh
SKILL_DIR=<이 SKILL.md가 있는 폴더의 절대 경로>
python3 "$SKILL_DIR"/scripts/docs.py check
python3 "$SKILL_DIR"/scripts/docs.py build
python3 "$SKILL_DIR"/scripts/docs.py sweep
python3 "$SKILL_DIR"/scripts/docs.py sweep --apply
```

| 명령 | 하는 일 | 종료 코드 |
|---|---|---|
| `check` | 메타데이터·3줄 요약·제목·파일 이름·테스트 표·설정을 검사한다. 파일은 바꾸지 않는다 | 0 통과, 1 검사 오류, 2 폴더 없음 |
| `build` | check가 통과하면 문서별 HTML, `index.html`, `INDEX.md`를 만든다. 없으면 `raw/.gitignore`와 `.doc-keeper.json`도 만든다 | 0, 1 검사 오류(아무것도 쓰지 않음), 2 |
| `sweep` | 정리 대상 목록과 정리 제안 필요 여부만 보인다. 파일을 바꾸지 않는다 | 0, 1 설정 오류, 2 폴더 없음 |
| `sweep --apply` | 목록을 실제로 지우고 옮기고 `last_sweep`을 갱신한 뒤, 검사가 깨끗하면 build를 다시 한다. 검사 오류가 남아 있으면 build는 건너뛰고 오류 줄과 경고를 보인다 | 0, 1(설정 오류 또는 검사 오류가 남음), 2 |

오류 줄 형식, 설정 키, 메타데이터 문법은 `references/scripts.md`다.

## 스킬을 부를 때마다

1. `docs/`가 있으면 `docs/INDEX.md`를 읽는다. 없으면 건너뛴다(처음 쓰는 프로젝트다).
2. `docs/`가 있으면 `sweep`을 `--apply` 없이 돌린다. 출력 끝의 `마지막 정리: ... -> 정리 제안이 필요하다`가 나오면 목록(지울 raw 파일, 옮길 문서)을 사용자에게 보여 주고 승인을 받는다. 승인한 뒤에만 `sweep --apply`를 돌린다. 승인 없이 지우거나 옮기지 않는다. 사용자가 일부만 승인하면 `--apply`가 목록 전체를 처리하므로, 남길 raw 파일은 `touch`로 수정 시각을 갱신하고 남길 archived 문서는 상태를 되돌린 뒤 `sweep`으로 목록을 다시 확인한다. `아직 정리할 때가 아니다`면 사용자가 "정리"를 직접 요청했을 때만 목록을 보인다.
3. 요청한 일을 한다 (아래 "새 문서 만들기", "문서 고치기").
4. 문서를 바꿨으면 `check`, `build` 순서로 돌려 허브와 목록을 갱신한다. 오류가 나면 문서를 고치고 다시 돌린다.
5. 사용자에게 `docs/index.html` 경로와 "지금 확인할 것 N건"(build 마지막 줄의 `확인할 것` 건수)을 알린다. 건수가 0보다 크면 `docs/INDEX.md`의 "사람이 확인할 것" 절을 요약해 같이 알린다.

### AI가 문서를 참조하는 범위

| 대상 | 쓰는 법 |
|---|---|
| final | 기준으로 삼는다. 단 `확인 필요(unconfirmed)`가 붙은 final은 그 부분이 아직 사람이 확인하지 않은 것이다 |
| draft, reviewed | 참고만 한다. 기준으로 삼지 않는다. `unconfirmed`가 붙은 reviewed는 그 부분이 아직 사람이 확인하지 않은 것이다 |
| memo | AI 작업 메모다. 이어서 일하려고 읽을 수 있고 기준은 아니다 |
| raw/, archive/ | 읽지 않는다 |

## 새 문서 만들기

1. 종류를 정한다 (위 표). 일회성 초안·로그·브레인스토밍 결과는 문서가 아니라 `docs/raw/`에 둔다.
2. 폴더를 만들고 템플릿을 복사한다. 템플릿은 `template/<종류>.md`다: `architecture.md` `design.md` `decision.md` `meeting.md` `test-items.md` `test-scenario.md` `memo.md`.

   ```sh
   mkdir -p docs/design
   cp "$SKILL_DIR"/template/design.md docs/design/주문_취소_설계.md
   ```

   `template/raw.md`는 raw/ 안내문이라 복사하지 않는다. `doc.html`·`hub.html`은 build가 읽는 틀이라 복사하지 않는다.
3. 복사한 파일의 메타데이터를 채운다.
   - `updated: YYYY-MM-DD`를 오늘 날짜로 바꾼다. 안 바꾸면 check가 실패한다.
   - `title`의 `제목_예시`를 실제 제목으로 바꾼다 (제목 규칙은 아래).
   - `tldr`의 세 줄(`결론`·`변경`·`리스크`)에 있는 템플릿 안내 문구를 반드시 실제 내용으로 바꾼다. 그대로 두면 check가 `오류: <경로>: tldr.<칸>에 템플릿 안내 문구가 남아 있습니다`로 실패한다 (칸마다 한 줄). `리스크`는 사람이 확인할 것이다. 없으면 `없음`이라고 쓴다.
   - `status`는 `draft`로 둔다.
4. 본문 절을 채운다. 쓰지 않는 절은 지우거나 "해당 없음"을 쓴다.
5. `check`, `build`를 돌린다.

## 제목 규칙

- 메타데이터 `title`과 파일 이름(폴더 이름 포함) 모두에 공백을 쓰지 않는다. 띄어쓰기 자리는 `_`다. 예: 제목 `주문_취소_설계`, 파일 `design/주문_취소_설계.md`.
- 회의록 파일 이름은 날짜를 앞에 붙인다. 예: `meetings/2026-12-09_주간_회의.md`. 허브에서 구분되게 `title`도 같은 날짜로 시작하게 쓴다.
- 허브도 제목을 `_` 그대로 보여 준다. check가 공백이 든 제목·파일 이름을 오류로 낸다.

## 문서 고치기와 상태 규칙

- AI가 만드는 문서의 상태는 `draft`다.
- `reviewed`와 `final`은 사용자가 그 문서를 검토했다 또는 확정한다고 말했을 때만 바꾼다. AI가 스스로 올리지 않는다. 확정을 받으면 `status`를 바꾸고 `updated`를 오늘로, `unconfirmed`는 비운다(`""`).
- **reviewed·final 문서의 본문을 AI가 고쳤으면** `status`는 그대로 두고, `unconfirmed`에 바뀐 곳을 한 줄로 적는다 (무엇을 왜). 이미 값이 있으면 이어서 적는다. `updated`와 `tldr`의 `변경`도 고친다. 허브 "지금 확인할 것"에 올라간다. **사용자가 시켜서 고친 경우도 같다.** 시킨 대로 됐는지 사용자가 결과 글을 봐야 확정이기 때문이다. status가 `draft`면 붙이지 않는다 (허브에 올리지 않는다).
- 사용자가 "확인했어"라고 하면 그 문서의 `unconfirmed`를 비운다(`""`). `status`는 그대로다. "확정"이라고 하면 `final`로 올리고 비운다. 바뀐 곳을 거절하면 되돌린 뒤 비운다.
- 같은 문서는 덮어쓴다. 버전별 새 파일을 만들지 않는다.
- 회의록의 결정·할 일을 결정사항 문서(`decisions/`)로 옮겼으면 그 회의록의 `status`를 `archived`로, `updated`를 오늘로 바꾼다. 다음 `sweep --apply`가 `archive/<updated의 연-월>/`로 옮긴다.
- 더는 쓰지 않는 문서는 사용자가 끝났다고 말했을 때 `archived`로 바꾼다.
- 상태 값은 `draft`, `reviewed`, `final`, `archived`다. `raw`는 raw/ 폴더 파일에만 쓰고, 그 파일들은 읽지 않는다. 문서 폴더에 `status: raw`를 쓰면 check가 실패한다.
- 수명 전체(승격, 확정 요청, 되돌리기, 정리)는 `references/lifecycle.md`다.

### 사용자에게 확정 요청하기

- 허브 "지금 확인할 것"을 근거로, 확인이 필요한 문서 이름과 이유(바뀐 곳, 테스트 실패 건수, 리스크 한 줄)를 짧게 묻는다. 문서를 열라고만 하지 않는다.
- 사용자가 "확정"이라고 답한 문서만 `final`로 바꾼다. "확인했어"는 `unconfirmed`만 비우고 상태는 그대로다. 답하지 않은 문서는 그대로 둔다.

## raw/

- 다시 읽지 않는 초안·로그(테스트 로그, 브레인스토밍 결과)를 둔다. 날짜별 파일 이름을 써도 된다.
- `docs/raw/.gitignore`(`*`, `!.gitignore`)가 git에서 뺀다. 프로젝트 루트 `.gitignore`는 건드리지 않는다. build가 없으면 만든다.
- check·build는 raw/를 읽지 않는다. 남겨야 할 내용은 draft 문서로 옮긴다.
- 기간(기본 14일)이 지난 파일은 sweep이 목록으로 보이고, 승인 뒤 `--apply`가 지운다.

## war-room을 쓰는 프로젝트

`war-room/`이 있는 프로젝트는 기록이 둘로 나뉜다. 섞지 않는다.

| 기록 | 어디에 |
|---|---|
| AI 작업 기록 (진행 상황, 롤·작업 결정, 교훈) | `war-room/STATUS.md`, `DECISIONS.md`, `LESSONS.md`. 이 스킬이 건드리지 않는다 |
| 제품·기술 결정, 설계, 회의록, 테스트 | doc-keeper 문서 (`decisions/` 등) |

- war-room 문서를 허브에서 보고 싶으면 `docs/.doc-keeper.json`의 `links`에 `{"title": "작업_상황", "path": "../war-room/STATUS.md"}`처럼 건다 (`title`에 공백 금지, `path`는 `docs/` 기준 상대 경로). `docs/` 바깥 파일도 걸 수 있다.

## 그 상황일 때만 읽는 파일

| 상황 | 읽을 파일 |
|---|---|
| 종류별로 무엇을 어떻게 쓰는지 모를 때, 테스트 표를 쓰거나 고칠 때, 회의록·결정사항을 만들 때 | `references/doc-types.md` |
| 상태를 올리거나 내릴 때, 확정을 요청할 때, reviewed·final을 고칠 때, 정리(sweep)를 할 때 | `references/lifecycle.md` |
| check·build 오류를 읽을 때, 메타데이터 문법이 의심스러울 때, `.doc-keeper.json`을 고칠 때, 허브 구성을 알 때 | `references/scripts.md` |
