# armory

커밋·이슈 작성, 진행 관리, 프로젝트 문서 관리, 화면설계서 생성, 롤 기반 에이전트 운영을 묶은 개인 업무용 스킬 모음이다. [Claude Code](https://docs.claude.com/en/docs/claude-code), ChatGPT·Codex, Gemini CLI에서 설치할 수 있다.

## Claude Code 설치

```
/plugin marketplace add hinyc/armory
/plugin install armory@armory
```

## ChatGPT·Codex 설치

### Codex CLI 및 ChatGPT 데스크톱

GitHub에 반영된 버전을 설치하려면 터미널에서 실행한다.

```sh
codex plugin marketplace add hinyc/armory
codex plugin add armory@armory
```

로컬 체크아웃을 사용하려면 저장소 루트에서 첫 명령 대신 `codex plugin marketplace add .`을 실행한다. 설치 후 Codex에서 새 세션을 열거나 ChatGPT 데스크톱을 다시 시작해 **플러그인**에서 확인한다. [Codex 플러그인 명령어](https://learn.chatgpt.com/docs/developer-commands?surface=app#codex-plugin)

### ChatGPT 웹

ZIP 업로드 권한이 있으면 저장소 루트에서 아래 명령을 실행한다. ChatGPT의 **플러그인 → 추가 → ZIP 파일 추가**에서 상위 폴더에 생성된 `armory-chatgpt.zip`을 선택한다. [ChatGPT ZIP 업로드 안내](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)

```sh
git archive --format=zip --output=../armory-chatgpt.zip HEAD plugin.json LICENSE skills/
```

워크스페이스 관리자는 **관리자 콘솔 → 플러그인 → 추가 → 마켓플레이스 가져오기**에서 `https://github.com/hinyc/armory`를 입력해 설치할 수도 있다. Path는 비워 둔다. [GitHub 마켓플레이스 가져오기 안내](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github)

ChatGPT·Codex는 `skills/`의 스킬을 제공한다. `question-band`, `commander-band`, `war-room-guard` mod는 Claude Code에서 동작한다. 로컬 저장소·서브에이전트·Claude 아티팩트에 의존하는 단계는 실행 환경에서 해당 도구를 사용할 수 있어야 한다.

## Gemini CLI 설치

Gemini CLI 확장으로도 설치할 수 있다. 루트의 `gemini-extension.json`을 읽고 `skills/`의 스킬을 그대로 노출한다.

```
gemini extensions install https://github.com/hinyc/armory
gemini extensions update armory
```

- 스킬만 제공한다. hooks 기반 mod(question-band 등)는 Claude Code 전용이라 Gemini에서는 동작하지 않는다.
- 일부 스킬은 서브에이전트나 claude.ai 아티팩트 같은 Claude Code 전용 도구를 전제로 해서, Gemini에서는 그 단계가 동작하지 않을 수 있다.

## armory-update

설치한 앱에서 `armory update`를 입력하면 [`armory-update` 스킬](skills/armory-update/SKILL.md)이 현재 앱과 설치 출처에 맞는 절차를 실행한다. Claude Code에서는 `/armory:armory-update`로 직접 부를 수 있다. 기존 설치에서 스킬이 아직 보이지 않으면 링크의 해당 앱 절차로 먼저 업데이트한다.

## Contents

| 이름 | 종류 | 한 줄 요약 | 트리거 예 |
|---|---|---|---|
| [`armory-update`](#armory-update) | skill | 현재 앱의 설치 출처에 맞춰 armory 업데이트 | `armory update` |
| [`commit`](#commit) | skill | 여러 변경을 담은 커밋 메시지를 제목 + 3~5줄로 정리 | "커밋해" |
| [`issue-writer`](#issue-writer) | skill | GitHub 이슈·Jira 티켓을 표준 양식으로 작성·수정·정리 | "이슈 만들어줘", "#12 정리" |
| [`status-dashboard`](#status-dashboard) | skill | AI가 JSON을 관리하고 사람은 HTML로 보는 진행 대시보드 | "진행상황 대시보드" |
| [`screen-spec`](#screen-spec) | skill | 실제 화면 캡처 + 목 API + 코드 기반 설명으로 화면설계서 생성·갱신 | "화면설계서 만들어줘" |
| [`war-room`](#war-room) | skill + mod | 롤 에이전트에 일을 배정하고 요구 수준까지 검증·반복 | "롤 추가", `war-room/`이 있는 프로젝트의 모든 작업 |
| [`war-room-commander`](#war-room-commander) | skill | war-room에 매니저 윗급 감독 자리를 지정·이어받기·해제하고 지휘 보드로 재시작 뒤에도 이어감 | "감독 지정", "지금 감독 있어?", "감독 해제" |
| [`question-band`](#question-band) | mod + skill | 입력창 위에 현재 질문 요약과 경과 시간 표시 | `/question-band` (전환) |
| [`question-board`](#question-board) | skill | 질문 2개 이상을 세션별 탭 보드(아티팩트 또는 로컬 HTML)에 올리고 사용자 답을 읽어 옴 | "질문 보드", "보드로 물어봐", "답 확인" |
| [`artifact-frames`](#artifact-frames) | skill | claude.ai 아티팩트를 올리기 전에 유형별 프레임 6개(화면설계서·기능설계서·점검표·현황 보드·감독 진행판·보고서) 중 하나를 골라 같은 디자인으로 채움 | "아티팩트로 만들어줘", "점검표 페이지", "현황판", "감독 판", "프레임" |
| [`doc-keeper`](#doc-keeper) | skill | 아키텍처·설계서·회의록·결정사항·테스트 문서를 MD 원본으로 두고 HTML과 "지금 확인할 것" 허브를 생성, 상태·확정·정리 규칙 | "문서 정리", "문서 확정", "회의록 정리", "결정사항 기록", "테스트 항목" |

스킬은 설명(description)에 맞는 요청이 오면 자동으로 쓰인다. Claude Code에서 직접 부르려면 `/armory:<이름>`을 입력한다.

---

## commit

변경이 여러 개인 커밋을 `<type>: <한글 제목>` + bullet 3~5줄로 쓴다. 타입은 `feat` `fix` `refactor` `perf` `docs` `test` `chore`.

커밋하는 세션이 스테이징된 내용(`git diff --cached`)을 확인하고 메시지를 직접 쓴다. 모델을 고르거나 초안 에이전트를 띄우지 않는다. 최종 커밋이 성공하면 작업 트리를 확인하고 결과를 보고한다.

```
feat: 사용자 역할 요청 기능 추가

- 역할 요청 API 엔드포인트 구현
- 요청 현황 조회 화면 추가
```

## issue-writer

이슈 본문을 개발자가 바로 착수할 수 있는 양식으로 맞춘다: 한눈에 보는 할 일, 이유, 완료 기준, 바로 시작 가능 여부. 요구사항을 지어내지 않고, 원래 근거는 지우지 않는다. 새로 쓰기·수정·정리를 모두 지원한다.

## status-dashboard

데이터와 표현을 분리한 추적 문서.

```
<folder>/
├─ index.html      # 뷰어. 한 번 만들고 거의 안 고침
├─ data.json       # AI가 매번 고치는 데이터 (또는 manifest.json + 여러 JSON)
└─ flows/*.md      # 선택: Markdown + Mermaid 흐름도
```

사람은 HTML만 보고, AI는 JSON만 고친다. 둘은 JSON 스키마로만 연결된다.

## screen-spec

Playwright로 실제 앱을 띄워 상태별 화면을 찍고, 코드를 읽어 쓴 설명과 함께 HTML 화면설계서를 만든다. 대상: Playwright로 띄울 수 있는 웹 SPA.

- 목 API 레지스트리(`"METHOD /path"`)로 상태를 고정한다. 등록 안 된 호출·콘솔 에러는 테스트 실패로 처리한다.
- 에러·로딩·빈 상태·다이얼로그·네이티브 alert 재현 레시피를 제공한다. 시간은 `page.clock`으로 고정한다.
- 스샷 위에 박스·번호·화살표를 그린 이미지를 만든다(HTML 오버레이 → PNG).
- 요구사항 ↔ 화면 매핑은 선택이다. AI 초안은 `draft`로 표시하고 근거를 함께 적는다.

**요구사항**: `@playwright/test` ≥ 1.45, `zod` 3 또는 4 (devDependency, 프로젝트별 설치)

스킬이 `template/`을 대상 프로젝트 `e2e/screen-spec/`에 복사하고 아래 스크립트를 추가한다.

| 스크립트 | 하는 일 |
|---|---|
| `screen-spec` | 전체 캡처 + 문서 생성 |
| `screen-spec:only <file>` | 일부 시나리오만 다시 캡처 |
| `screen-spec:html` | 캡처 없이 문서만 다시 생성 (수 초) |
| `screen-spec:affected [commit]` | 마지막 생성 이후 바뀐 파일로 영향받은 캡처 목록 |
| `screen-spec:sheet` | 검토용 모아 보기 이미지 생성 |

모드는 셋이다. 구축은 시나리오·목데이터·설명을 작성한다. 실행은 스크립트만 돌린다. 업데이트는 `affected` 결과로 바뀐 부분만 고친다.

## war-room

프로젝트 루트 `war-room/`에 롤을 정의해 두면, 메인 세션이 매니저가 되어 일을 담당 롤의 서브에이전트에게 맡긴다. 목적은 프로젝트에 특화된 롤을 문서로 남겨, 새 세션이나 다른 사람이 같은 일을 시작할 때 추가 설명 없이 동작하게 하는 것이다. 롤 파일에는 실제 경로·명령·준비 조건, 작업 순서, 프로젝트 고유 규칙과 이유, 자주 틀리는 것, 검사 명령, 완료 기준을 적는다. `manager.md`의 프로젝트별 규칙은 `프로젝트 한눈에`·`검사 명령`·`커밋·배포`·`지킬 것`으로 채운다.

```
war-room/
├─ config.json       # 전체·롤별 on/off, 시도 상한(기본 2), 롤 제안 on/off, 선택: managerDelegateAt·managerCompactAt
├─ roles/
│  ├─ manager.md     # 기본 롤 (배정·검토·문서 정리)
│  ├─ evaluator.md   # 기본 롤 (중간 점검 전용, 끄기·삭제 가능)
│  └─ <id>.md        # 프로젝트에 맞게 추가 (description, scope, model, skills, refs, 본문 `# 장소`: 이 롤만 쓰는 위치)
├─ STATUS.md         # 현재 상황 (바뀐 절만 고침)
├─ DECISIONS.md      # 결정 로그 (지금 유효한 결정만)
├─ LESSONS.md        # 시행착오·롤 문서 개선 후보 (반영하면 비움)
└─ PLACES.md         # 장소 목록: 자주 쓰는 경로·깃 저장소·이슈·지라 키·문서 URL·명령 (사용자가 확인한 값만, 비밀 금지. 한 롤만 쓰는 줄은 그 롤 파일 `# 장소`에)
```

```json
{ "enabled": true, "maxAttempts": 2, "suggestRoles": true, "roles": { "manager": true, "evaluator": true } }
```

선택 키 `managerDelegateAt`·`managerCompactAt`은 없으면 기본값을 쓴다. 예: `"managerCompactAt": 300000`.

```
요청 → 담당 롤 찾기 → 요구 기준·기준선 정하기 → 롤 에이전트 실행 → 완료 판정(명령)
                                                        ↑                  │ 실패
                                                        └── 중간 점검(evaluator, 정해진 때만) → 원인별 재배정 ──┘
```

- 롤은 직업·인물이 아니라 맡는 일의 영역이다. 위임할 때 "개발자", "전문가" 같은 정체성을 주지 않고, 필요한 여러 분야 전문가의 작업방식을 골라 쓰게 한다. 롤에 적힌 방식은 출발점이고 한계가 아니다. `하지 않는 일`에는 롤 사이 경계와 안전만 적는다 (`references/role-template.md`).
- `war-room-guard` mod가 `war-room/`이 켜진 프로젝트의 시스템 프롬프트에 "먼저 담당 롤을 찾는다" 지침을 넣는다. config의 `enabled: false`면 빠진다. 같은 지침에 배정 줄의 `에이전트 n개 예정`, 끝난 에이전트 SendMessage 재개 금지, 요청에 없던 새 기능 금지, 스크린샷·긴 출력은 롤에 맡기기, 중·상 일 뒤 `/clear` 권하기(감독 세션은 예외: `/clear`를 권하지 않는다, 감독 절 참고)가 들어 있다. 매니저 컨텍스트가 `managerDelegateAt`(기본 100000 토큰) 이상이면 조사·검증을 에이전트에 맡기라는 지침이 더해지고, `managerCompactAt`(기본 150000) 이상이면 턴이 끝난 뒤 자동으로 압축한다 (`0`이면 그 단계 끔, `references/delegation.md` 6절).
- `managerDelegateAt`·`managerCompactAt`은 모델의 컨텍스트 한도(예: 100만 토큰) 자체를 제한하지 않고, 매니저(메인 세션)의 위임 지침·자동 압축 시점만 정한다. 서브에이전트에는 걸리지 않고, 한 턴 안에서 커지는 것은 막지 못한다. 매니저가 긴 대화를 통째로 기억해야 하는 프로젝트는 그 프로젝트 `war-room/config.json`의 `managerCompactAt`을 올리고(예: `300000`), 압축을 끄려면 `0`으로 둔다. 매니저가 앞 내용을 잃어 같은 것을 다시 묻거나 일이 어긋난다고 판단하면 컨텍스트가 부족하다고 말하고 `managerCompactAt` 상향을 제안한다. config는 사용자 승인 전에는 고치지 않는다 (제안만).
- 검사는 바뀐 파일·동작에 직접 걸리는 것만 돌린다. 전체 검사는 사용자 요청, 큰 수정, 영향 범위를 알 수 없을 때, 그 변경들로 아직 안 한 릴리즈 직전에만 한다 (`references/verify.md` "검사 범위").
- 시작하기 전에 목표를 가능하면 수치(지금 값 → 목표 값, 재는 방법)로 정하고, 안 되면 `수치 없음: <이유>`와 확인 방법을 적는다.
- 완료는 명령 결과로 매니저가 판정한다. **완료 판정**(기능 점검)은 모든 등급에서 테스트·린트·validate·grep 명령 결과로 하고 (`명령 → 기대 결과`), 기능 추가·동작 변경(중·상)은 구현 롤이 보고에 `테스트: <기능> → <테스트 파일:이름>`을 적고 매니저가 그 파일이 있고 통과하는지 명령으로 확인한다. 바뀐 동작을 덮는 테스트가 없으면 실패이고, 테스트 체계가 없는 일(스킬·롤 문서)은 `테스트: 해당 없음`이다. 기준선(관련 테스트 중 원래 실패하던 목록)은 맡기기 전에 매니저가 잰다. 판단이 필요한 기준(규칙 뜻 등)은 구현 에이전트·매니저가 혼자 통과시키지 않고 통과 뒤 사용자가 확인한다.
- 일마다 등급(하·중·상)을 정해 검증 비용을 나눈다. 하(의도가 하나로 정해진 일: 오타, 값 변경, 사용자가 그대로 말한 문장·값, 뜻이 그대로인 문구 정리. 매니저가 직접 하는 예외는 `SKILL.md`의 하 등급 절)는 명령 검사만, 중(기능 추가·동작 변경처럼 해석에 따라 결과가 달라지는 일. 스킬·롤 문서의 규칙 뜻이 바뀌는 일 포함)은 명령 검사와 테스트 유무 확인·기준선, 상(릴리즈·push·배포, 삭제·마이그레이션, 공개 노출, 권한·보안 같은 되돌리기 어려운 일)은 중과 같고 되돌리기 어려운 단계 전에 사람 승인까지 한다. 애매하면 높은 쪽이고 사용자가 정한 등급은 따르고, 등급은 evaluator와 묶지 않고, 하 등급은 사용자가 요청할 때만 중간 점검을 띄운다. 이미 검증·커밋된 변경의 버전 올림·릴리즈만의 정형 릴리즈는 매니저가 명령으로 확인한다 (`references/verify.md` 5절). 롤 없는 일도 하 등급만 매니저가 직접 하고, 나머지는 조사·작업 에이전트에 맡긴다. 매니저가 읽는 문서는 상황별로 나뉜다: 배정은 `SKILL.md`, 롤·임시 에이전트에 맡기면 하 등급도 `delegation.md`, 중·상 판정은 `verify.md`, 실패 뒤에는 `retry.md`, 평가 롤 꺼짐·QA 롤·병렬 중간 점검은 `eval-edge.md`.
- 매니저는 되돌릴 수 있는 결정(기준 초안, 접근 고르기 등)은 묻지 않고 정해 `정한 것:`으로 알리고 진행한다. 되돌리기 어려운 결정(push·릴리즈, 삭제, 공개 인터페이스 변경 등)만 사용자에게 묻는다. 요청이 둘 이상으로 읽혀도 되돌릴 수 있으면 매니저가 고르고 `정한 것:`으로 알리며, 고른 쪽에 따라 다른 묻기 조건에 걸리면 묻는다. 정한 결정은 커밋 전에 매니저가 명령·기록으로 점검하며(일이 커밋 전에 멈추거나 여러 커밋에 걸치면 STATUS `점검할 결정`에 남긴다), 판단이 필요한 것은 보고에서 사용자가 본다. 점검이 끝난 결정은 STATUS에서 지우고, 답이 있어야 진행되는 것은 `막힌 것`으로 옮긴다 (evaluator는 결정을 점검하지 않는다).
- 위임 프롬프트는 고정 칸(요청 원문·목표·범위·범위 밖·관련 파일·요구 기준·알려진 예외·관련 결정·기준선·공유 약속·지난 시도)으로 쓰고, 보고에는 `가정한 것`·`모호했던 것`이 들어간다. 같은 일이 2번 실패하면 기준·설계를 다시 본다.
- "그 파일 옮겨", "그 깃 이슈 가져와", "지라 업데이트해"처럼 위치가 빠진 요청은 매니저가 요청 표현으로 **배정한 롤 파일의 `# 장소`를 먼저, 없을 때만** `grep -n '^- .*<표현>' war-room/PLACES.md` 해 걸린 항목 줄에서 실제 경로·키를 꺼내 위임 프롬프트에 넣는다 (롤 에이전트도 같은 순서라 PLACES를 다시 찾지 않는다). 못 찾거나 여러 개면 사용자에게 위치를 묻는다. 사용자가 말하거나 답한 위치는 매니저가 묻지 않고 한 줄(`이름(부르는 말) · 위치 · 용도 · 꼭 알 것`, 꼭 알 것은 없으면 생략)로 적고 보고에 `장소 목록: <부르는 말> 추가|고침|지움|옮김(<어디→어디>, 이유)` 한 줄을 붙인다 (같은 부르는 말이면 그 줄을 고친다. 필요한 값을 모르면 `미확인`으로 적고 쓸 때 묻는다). 머지·닫힘·보관·완료처럼 도구로 상태가 확인되는 줄은 매니저가 지우고 사용자에게 한 줄 알리며, 확인 못 하는 판단은 지우기 전에 묻는다. 한 대상은 한 줄이고 최신만 남는다. 같은 대상인지는 아래 같은 항목 확인으로 가리고, PLACES의 1차 후보 기준은 이름·위치에서 버전 표시를 뺀 나머지 비교다. 규칙의 원본은 스킬의 `references/places.md`다. 롤 에이전트는 필요하면 읽기만 한다. 감독 세션에서는 같은 파일(과 롤 파일 `# 장소`)을 po가 찾고 pm이 쓴다. 예전 판의 감독 전용 `war-room/commander/PLACES.md`는 "war-room 업데이트"나 감독 지정·이어받기 때 `war-room/PLACES.md`로 합쳐진다. 어디에 둘지는 위에서부터 처음 걸리는 기준으로 고른다: (가) 매니저·감독이 위임·지시에 직접 쓰는 줄, (나) 둘 이상의 롤이 쓰는 줄, (다) 맞는 롤이 없거나 애매한 줄은 `PLACES.md`, (라) 용도가 한 롤의 scope·하는 일에만 맞는 줄은 그 롤 파일의 본문 `# 장소` 절 (`manager`·`evaluator`는 대상 아님). 롤 줄을 다른 롤도 쓰게 되면 PLACES로 되돌리고, 롤을 끄거나 지울 때도 그 줄은 PLACES로 옮긴다. 이미 만들어진 `PLACES.md` 줄은 "war-room 업데이트" 때 매니저가 줄마다 갈 곳과 이유를 표로 보여 주고 사용자가 확인한 줄만 롤 파일로 옮긴다 (`references/upgrade.md` 3절).
- 중간 점검은 플러그인의 읽기 전용 `armory:evaluator` 에이전트(`agents/evaluator.md`, Read·Grep·Glob·Bash·Skill)가 한다. "지금 하는 게 의도와 다른 거 아니야?"를 보는 것이 유일한 일이고 완료 관문이 아니다. 덜 자주·더 싸게 띄우려고 조건을 좁혔다. 한 일에 최대 1번, 아래 때에만 띄운다: (a) 기능 점검이 실패해 2번째 시도로 들어갈 때(자동으로 넘어가든 사용자가 재시도를 골랐든), (b) 구현 보고의 `모호했던 것`이 요청을 둘 이상으로 읽은 것이고 매니저가 어느 쪽이 맞는지 정할 수 없을 때(범위 밖 수정은 조건이 아니고 매니저가 이유만 확인한다), (d) 사용자가 "중간 점검해줘"나 "의도 확인해줘"라고 할 때. 하 등급은 (d)만이다. 같은 일에서 다시 걸리면 띄우지 않고 사용자에게 묻는다. 받는 것은 요청 원문, 목표 한 줄, `git diff --stat`(본문은 넣지 않는다), 구현 보고의 `가정한 것`·`모호했던 것`, 띄운 까닭이고, 모델은 롤 파일 값과 무관하게 `haiku`다. 읽는 양은 `git diff` 300줄·파일 5개·도구 호출 10번까지이고 넘으면 `❓ 확인 필요: 변경이 커서 범위를 좁혀 달라`로 돌려준다. 답은 `의도: ✅ 이대로 계속|✗ 다름|❓ 확인 필요` 한 줄이다. `✗`는 재시도 프롬프트에 넣고, `❓`는 매니저가 질문을 그대로 사용자에게 묻는다. 테스트 유무는 보지 않는다. Bash로 파일을 쓸 수 있지만 프롬프트 규칙으로 `git diff`·`git show`·`git status`·`git log -n`·`ls`에만 쓰게 하고, 테스트·빌드는 돌리지 않는다. 평가 롤이 꺼졌거나 없으면 띄우지 않고, 때가 오면 매니저가 요청 원문과 바뀐 것을 나란히 보여 "지금 방향이 의도와 맞는지" 사용자에게 묻는다.
- 문서는 검증 통과 뒤에 쓴다. 구현(커밋 없음) → 기능 점검 → 통과 → 매니저가 STATUS·DECISIONS·LESSONS 갱신(적을 것·지울 것이 있을 때) → STATUS를 고쳤으면 이어받기 점검(매니저) → 로컬 커밋(통과하면 자동, 구현과 문서를 한 커밋으로. 이미 있던 사용자 변경은 넣지 않고 push·태그·릴리즈·배포는 승인 뒤에만) 순서이고, 구현 롤은 커밋하지 않는다. 릴리즈 전에는 끝나는 일의 STATUS 줄을 지우고, 승인 뒤 릴리즈 담당 롤이 문서 변경도 릴리즈 커밋에 넣는다. 최종 커밋이 성공하면 작업 트리를 읽기 전용으로 확인하고 남은 사항은 보고에 적는다.
- 상태 문서(DECISIONS·LESSONS·STATUS·PLACES)에 항목을 더하거나 고칠 때 같은 항목이 이미 있는지는 쓰는 쪽(매니저, 감독 세션에서는 pm)이 에이전트 없이 문서별 후보 기준으로 grep해 내용을 읽고 직접 정한다. 같거나 겹치면 옛 항목을 고쳐 쓰고(DECISIONS 같음·겹침·맞섬·상황별·다름·모름, 나머지 같음·다름·모름), 판단하지 못하면 지우거나 합치지 않고 사용자에게 묻는다 (감독 세션은 pm 보고로 감독이 묻는다. `references/state-records.md` 6절).
- 시도 상한(기본 2, 중·상은 자동 재시도 뒤 닿고 하 등급은 첫 실패에서 보고하고 사용자가 재시도를 고른다)에 닿았거나, 나아지지 않거나, 한계에 부딪히면 멈춘다. 멈출 때는 최고 결과와 함께 대안을 2개 이상 보고한다.
- 사용자가 "될 때까지"처럼 지시하면 상한을 무시하고 접근을 바꿔 가며 계속 반복한다.
- 자주·길게·참고할 것이 많은 일은 새 롤·분리를, 롤에 같은 지시·맥락이 반복되면 그 롤 문서 갱신을 제안한다. 이 제안은 `suggestRoles: false`로 끈다.
- STATUS에는 이 레포의 파일을 바꾸는 일 중 아직 안 끝났고 없으면 다음 세션이 못 잇는 것만 적는다. 외부 문서·이슈 업데이트, 조사·답변, 커밋·릴리즈 기록은 적지 않는다. 레포 파일을 바꾼 일의 롤 후보(한 줄·횟수)만 예외다 (`references/state-docs.md` 1절).
- 작업 로그는 따로 남기지 않는다. 상태 문서(STATUS·DECISIONS·LESSONS·PLACES, 감독 쪽 COMMAND·commander/ 문서 포함)에는 지금 작업에 영향을 주는 내용만 넣고 같은 내용은 최신 것만 남긴다. 끝난 내용은 archive로 옮기지 않고 지우며 이력은 git log에서 본다 (`references/state-docs.md` 0절).
- 상태 문서에는 파일·항목 크기와 보관 기간 상한이 있고, 매니저가 커밋 전과 업데이트 때 `scripts/check_docs.py`(읽기 전용)로 확인한다. 전부터 쌓인 초과는 지울 목록을 보여 승인받고 지운다. 읽을 때도 DECISIONS는 제목을 grep해 관련 항목만 본다 (`references/state-docs.md` "상한과 검사").
- 토큰을 아끼려고 스킬은 세션에서 한 번만 부르고(가드 지침도 같다), 매번 필요한 배정 절차만 SKILL.md에 두고 설치·롤 관리·상태 문서 세부는 references에서 필요할 때만 읽는다. STATUS.md는 바뀐 절만 고치고, 기본 manager 롤에는 일하는 방식·검사 범위 요약·프로젝트별 규칙만 두고 세부 스킬 규칙은 옮겨 적지 않는다.
- 여러 세션을 나눠 쓸 때는 한 세션이 감독을 맡는다. 지시(`[감독 지시]`)·보고(`[작업 보고]`)는 고정 칸으로 주고받고, 작업 세션은 자기 war-room 롤로 일하고 판정한다. 감독은 공유 약속 일치·통합 검증 대조를 명령 검사(테스트·grep·diff)로 tpm이 확인하게 하고, 보안·권한 변경과 머지 관문은 상 등급처럼 실행 전 사람 승인으로 다루며, 되돌리기 어려운 결정은 사용자만 승인한다. 연결 워크트리 작업 세션은 `war-room/` 문서를 쓰지 않는다. 감독은 보고마다 기계 확인(HEAD·판정 근거 대조)만 하고 평가 에이전트는 중간 점검 때(2번째 시도 전, 감독이 못 정하는 요청 모호함, 사용자 요청. 하 등급은 사용자 요청만)에만 한 일에 최대 1번 띄운다 (`references/multi-session.md`, 작업 세션은 `references/work-session.md`).
- 사용자에게 물을 질문이 한 번에 2개 이상이면 `question-board` 스킬의 질문 보드로 모아 올리고(보고에는 보드 링크와 질문 개수·제목만), 1개면 터미널·AskUserQuestion으로 묻는다. 감독 세션도 같고, 보드를 못 쓰면 터미널로 묻는다 (war-room 전용 보드는 없다).
- 플러그인을 업데이트한 뒤 war-room을 쓰면, 프로젝트 config의 `templateVersion`이 스킬 템플릿보다 낮을 때 반영할지 한 번 묻는다. 비교는 세션당 한 번이고("war-room 다시 실행"·"워룸 재설치"라고 하면 이미 `war-room/`이 있으므로 복사하지 않고 그 자리에서 다시 비교해 낮으면 확인 뒤 반영하고, 같으면 "최신(n)"이라고 알린 뒤 없는 템플릿 파일만 복사한다. `references/setup.md`), 비교·반영은 `scripts/upgrade.py`가 해서 매니저는 요약만 읽는다. 반영하면 기본 롤 문서(감독 자리가 있으면 `commander/commander.md`·`commander/roles/{po,pm,tpm}.md` 포함)의 `# 프로젝트별 규칙` 위쪽과 빠진 config 키·STATUS 절·`PLACES.md`(없으면 만들고, 옛 머리말이 템플릿 문구 그대로면 새 규칙 부분으로 바꾸고, 예전 `commander/PLACES.md` 줄을 합친다. 옛 형식 데이터 줄은 고치지 않고 알려 주며 매니저가 사용자 확인값으로 고친다. 사용자 롤이 있으면 "롤로 옮길지 볼 PLACES 줄 n개"를 알리기만 한다)만 바꾸고(템플릿 4판 미만에서 `maxAttempts`가 3이면 새 기본값 1로 바꾼다. 옛 기본값과 일부러 적은 3은 구분하지 못한다), 프로젝트별 규칙과 사용자가 만든 롤은 그대로 둔다 (예외: manager의 프로젝트별 규칙이 옛 템플릿 예시 그대로면 새 소제목 절로 바꾼다). "war-room 업데이트"로 직접 부를 수도 있다 (`references/upgrade.md`).

## war-room-commander

war-room 프로젝트에 **감독(commander) 자리**를 만든다. 감독은 작업 세션 매니저들 윗급으로, 여러 작업 세션에 `[감독 지시]`를 보내고 `[작업 보고]`를 받는다 (운영 규칙은 war-room `references/multi-session.md`). 감독 세션은 배분·사용자 대화·위임만 하고, 요구 분석은 po, 보드 기록은 pm, 진행 검토(git 기계 확인)는 tpm에 맡긴다. 감독 세션에는 매니저가 없고 `war-room/roles/`의 롤도 쓰지 않는다. 감독·커맨더·총지휘자·지휘자·총매니저는 모두 같은 자리다.

```
war-room/
├─ COMMAND.md          # 지휘 보드: 감독 자리, 위임 범위, 작업 세션, 지시 진행(기준선 포함), 중간 점검 대기, 점검할 결정, 머지 관문, 다시 시작하면 할 일, 자리 이력
└─ commander/          # 지정·이어받기 때 없는 것만 생김 (매니저 배정 대상 아님)
   ├─ commander.md     # 감독 지침과 프로젝트별 규칙
   ├─ DECISIONS.md     # 감독 결정 로그 (지금 유효한 결정만, pm이 씀)
   ├─ LESSONS.md       # 감독 시행착오 (같은 교훈이 두 번째면 pm이 승인 없이 반영하고 비움)
   ├─ TALLY.md         # 지시 빈도: 일 종류 · 횟수 · 맡은 롤 · 마지막 날짜 · 제안 표시 (pm이 셈)
   └─ roles/           # 감독 전용 롤: po.md(요구 분석, 위치 찾기, 롤 제안) · pm.md(보드·감독 결정·교훈·지시 빈도와 감독 쪽 장소 목록(war-room/PLACES.md와 롤 파일 `# 장소`) 기록, 승인된 교훈 반영, 쓰는 유일한 롤) · tpm.md(진행 검토, 로컬 경로 확인)
```

- 감독은 세션이 아니라 자리에 지정한다. 담당 표시(예: `감독-20261119-1500`)와 세션 ID(`$CLAUDE_CODE_SESSION_ID`)를 보드에 적고, 담당 확인은 이 세션 ID 비교로 한다. 담당 세션에는 입력창 위 감독 띠가 뜬다. 새 세션은 "감독 이어받기"로 자리를 넘겨받는다. 이전 세션이 끝났는지 확인한 뒤에만 넘겨받는다.
- 자리가 이미 있는데 새로 지정하라고 하면 이어받기와 새로 만들기 중 고르게 한다 ("감독 이어받기"는 바로 이어받고, "새 감독"은 바로 새로 만든다). 자리가 비어 있으면 "감독 이어받기"도 이어받을 대상이 없어 새 지정으로 처리하고 목표를 받는다. 새로 만들기는 목표를 늘 새로 받고(위임은 이어갈지 새로 정할지 고른다), 이전 목표와 진행 기록은 사용자에게 보이고 지운다 (이력은 git. 커밋 안 된 보드는 먼저 커밋할지 묻는다). 해제는 진행 기록을 남기므로 빈 자리에 새로 지정할 때도 같다. 자리 이력은 최신 1줄만 둔다. 이미 담당인 세션이 이어받기를 요청하면 이미 감독이라고 알리고 목표·위임 요약만 보여준다 ("새 감독"이면 새로 만든다). 이어받기·넘김 때도 지금 목표·위임을 보여주고 그대로 둘지 묻는다. 새 감독을 만들 때(빈 자리 지정, 새로 만들기)는 목표가 필수다. 목표가 없으면 감독 지정을 취소하고 보드·진행 기록을 바꾸지 않는다. 빈 자리 지정에서 보드에 남은 지난 목표가 `없음`이면 "그대로"라는 답은 목표로 받지 않고 취소한다.
- 주의: 감독 세션에서는 `/clear`하지 않는다. `/clear`하면 세션 ID가 바뀌어 감독이 풀리고 띠가 사라진다. 컨텍스트가 커지면 자동 compact에 맡긴다 (compact 뒤에도 id가 유지되고 보드로 이어진다. resume은 확인되지 않았다). 실수로 `/clear`했으면 "감독 이어받기"로 다시 잡는다.
- 기본으로는 없는 자리다. 지정하면 `config.json`에 `roles.commander: true`가 생기고, 담당 세션은 `roles/manager.md` 대신 `commander/commander.md`를 따른다. 해제하면 `false`로 바뀌고 보드·`commander/` 파일은 이력으로 남는다. 예전 `roles/commander.md`는 다음 지정·이어받기 때 `commander/commander.md`로 옮겨지고, 예전 판 보드는 같은 때 pm이 템플릿 형식으로 맞춘다 (빠진 절 보충, 보드에 있던 결정·교훈 절은 `commander/` 파일로 옮김).
- 서브에이전트와 연결 워크트리 세션은 감독이 될 수 없다.
- "그 파일 옮겨", "그 깃 이슈 가져와", "지라 업데이트해"처럼 위치가 빠진 요청은 po가 `war-room/PLACES.md`(작업 세션과 같이 쓰는 장소 목록)와 롤 파일 `# 장소`를 요청 표현으로 `grep -n '^- .*<표현>'` 해 걸린 항목 줄에서 실제 경로·키를 꺼내고, 감독은 그 값을 `[감독 지시]`·위임 프롬프트에 넣는다. 못 찾거나 여러 개면 감독이 사용자에게 묻고 답을 pm이 적는다 (사용자가 확인한 값만). 경로가 없어졌으면(tpm이 로컬 경로만 확인, 원격은 작업 보고) 옮긴 곳이 없을 때 pm이 그 줄을 지우고 감독이 사용자에게 알린다 (옮겼으면 사용자가 알려 준 새 경로로 고친다). 감독 세션 자신은 이 파일을 읽지 않는다 (감독 쪽에서 읽는 것은 po·pm·tpm).
- 감독이 `[감독 지시]`를 보낼 때마다 pm(haiku)이 `commander/TALLY.md`에 일 종류별 횟수와 맡은 롤을 센다. 맡은 롤이 없는 일이 3회(war-room 롤 제안의 "자주" 기준)에 이르면 po(sonnet)가 롤 이름·맡을 일·근거 줄·기존 롤에 합칠지 새로 만들지를 내고, 감독이 사용자에게 묻는다. 승인되면 작업 세션이 war-room 롤 추가 절차로 만든다. 물은 줄은 `제안함`·`보류 (n회)`·`거절`로 표시해 다시 묻지 않는다 (보류는 횟수가 2배가 되면 다시 묻는다). `suggestRoles: false`면 묻지 않는다.
- 감독은 새 세션을 직접 띄우지 않는다. 사용자에게 `git worktree add` 뒤 `claude`, `claude --worktree <이름>`, `claude --resume` 중 맞는 명령을 안내한다.
- `war-room-guard` mod는 `roles.commander`가 켜져 있고 보드가 `맡음`이며 보드 `세션 ID`가 현재 세션 id와 같은 메인 세션에만 감독 지침(하 등급도 직접 하지 않고 감독 롤에 맡김)을 세션 id마다 한 번 붙이고, `commander-band` mod가 입력창 위에 감독 띠(작업 세션·지시·보고·막힘 수 등)를 그린다. 보드 `## 사람 확인 대기`는 사용자 답이 없어 지금 멈춘 일만 적는 절이다(형식 `멈춘 일 · 사용자에게 물은 것 · 관련 지시 ID`, pm이 넣고 답을 받으면 지운다). 줄이 있으면 띠 2줄 아래에 `⏸ <멈춘 일> ← <물은 것>` 줄을 최대 3개 보이고 넘치면 `… 외 n개`로 줄이며, 2줄에는 `답 대기 n`이 붙는다. 옛 형식 보드는 `? <첫 칸>`으로 보인다. 옛 보드(세션 ID 줄 없음)나 다른 세션에는 둘 다 없다.
- 감독 쪽 기록은 작업 세션 매니저의 `war-room/STATUS.md`·`DECISIONS.md`·`LESSONS.md`와 따로 둔다. 세션별 진행은 보드, 감독 쪽 결정·교훈 원문은 `war-room/commander/DECISIONS.md`·`LESSONS.md`(pm이 씀)가 원본이다. 감독 롤은 이 두 파일을 매번 다 읽지 않는다: po는 요청 키워드로 grep해 걸린 항목만, tpm은 이어받기 요약 때 최근 결정 5개만 읽는다. 끝난 지시 줄은 지우고, 감독 결정 파일에는 살아 있는 위임과 아직 구현 안 된 결정만, 교훈 파일에는 아직 반영 안 한 것만 둔다. 상한과 검사는 war-room `references/state-docs.md`를 따른다. pm은 사건마다가 아니라 턴 끝에 모아 부른다 (사용자 답 대기와 사용자가 새로 정한 결정·위임은 바로).

## question-band

입력창 위에 지금 처리 중인 질문을 띄우는 mod. 설치하면 바로 켜진다.

```
❯ 로그인 엔터 제출 추가
  실패 시 3회 잠금
  ⏳ 14:32:05 질문 · 1분 23초 경과      ← 진행 중 (1초마다 갱신)
  ✓ 14:32:05 질문 · 2분 10초 걸림       ← 완료 후, 다음 질문 전까지 유지
```

- 짧은 질문은 원문을 그대로 쓰고, 긴 질문은 haiku로 최대 4줄로 요약한다. 요약 전이나 실패 시에는 원문 앞 4줄을 쓴다.
- 직접 입력한 질문만 대상이다. 백그라운드 알림, 자동 이어가기, 서브에이전트 턴은 제외한다.
- 다른 mod가 같은 자리를 쓰거나 설문이 떠 있으면 양보한다.
- `/question-band`로 켜짐↔꺼짐을 전환한다. 설정은 다음 세션에도 유지된다.

## question-board

사용자에게 물을 질문이 2개 이상일 때 세션별 탭이 있는 Q&A 보드에 올리고, 사용자가 화면에서 답하면 그 답을 읽어 온다. 입력창 위 질문 요약 띠인 [`question-band`](#question-band)와는 다른 것이다.

- 방식은 처음에 사용자가 고른다: 아티팩트(claude.ai 링크, 어디서나 열림) 또는 로컬 HTML + JSON(파일로만, 외부 저장 없음). 선택은 프로젝트 `.claude/question-board.json`에 저장된다.
- 질문은 `session` 값으로 탭이 나뉘고, 선택지와 자유 입력으로 답한다. 답은 db나 JSON 파일에서 읽고 짐작하지 않는다.
- 뷰어는 `template/artifact/`(아티팩트용)와 `template/local/`(로컬 HTML + `questions.json`)에 있다.

## artifact-frames

아티팩트(웹 페이지, Claude Docs 문서)를 올릴 때마다 디자인이 달라지지 않게, 유형별 프레임(구조 규칙 + 바로 복사하는 골격)을 정해 두고 따르게 한다. 올리기 전에 먼저 쓰는 스킬이다.

| 프레임 | 용도 | 원본에서 살린 형식 |
|---|---|---|
| `screen-spec` | 화면설계서 | 위 막대 탭, 왼쪽 검색·종류 필터·번호 목차, `절.화면.카드` 번호, 종류 배지, 요구사항 칩 |
| `feature-spec` | 기능설계서 (Docs, 대체 HTML) | 절 1~9 고정, `항목 \| 내용` 표, 상태 요약, 결정과 이유 표 |
| `checklist` | 점검표 | 진행률·필터·범례, 제목줄 고정 묶음, ID 링크, 이전/변경 인용, 오른쪽 막대 이동 |
| `status-board` | 현황 보드 | 결론 상자, 큰 퍼센트 + 단계 카드, 특이사항 표, 직접 할 일 번호 카드 |
| `commander-board` | 감독 진행판 | 결론 상자, 큰 퍼센트 + 숫자 카드, 이슈·지시 표, 막힌 구간 카드, 질문 보드 링크·개수, 작업 세션 표 |
| `report` | 보고서·비교 분석 | 판정 상자, 한눈에 표, 숫자 열·분수 표기, 추천안 열, 접힌 근거 |

- 아티팩트 작성은 매니저·메인 세션이 직접 하지 않고 `model: sonnet` 에이전트에 맡긴다.
- 프레임은 요청 문장의 신호로 고르고, 둘로 갈리면 읽는 사람이 하는 일 → 구체적인 쪽 순서로 정한다. 맞는 프레임이 없으면 공통 규칙만 쓴다.
- 모든 골격이 `references/base.css` 하나의 토큰(색 슬레이트 + 강조색 하나 + 의미색 4개, 시스템 글꼴, 간격 스케일, 다크 모드)을 품는다. 토큰을 고치면 `python3 skills/artifact-frames/references/sync-base.py`로 골격 전체에 퍼뜨리고 `--check`로 확인한다.
- 이미 올린 아티팩트를 프레임으로 갈아엎지 않고 사용자에게 묻는다. 슬라이드·디자인 캔버스·질문 보드는 대상이 아니다.
- `screen-spec` 스킬이 만든 화면설계서와 `status-dashboard`의 상시 대시보드는 그 스킬을 쓰고, 이 스킬은 손으로 쓴 문서와 한 장짜리 스냅샷을 맡는다.

## doc-keeper

AI가 만드는 프로젝트 문서(아키텍처, 설계서, 회의록, 결정사항, 테스트 항목·시나리오, 진행 메모)를 사람이 다 읽지 않아도 되게 관리한다. 문서를 기준으로 삼을 것과 버릴 것으로 나누고, 사람이 지금 확인할 것만 허브 한 장에 모은다. 1단계는 로컬이다 (아티팩트 업로드는 아직 없다).

```
docs/
├─ index.html  INDEX.md       # build가 만든 허브(사람)와 목록(AI)
├─ architecture/ design/ decisions/ meetings/ tests/   # MD 원본 + 생성 HTML
├─ memo/                      # AI 작업 메모 (MD만)
├─ raw/                       # 초안·로그. git에서 빠지고 읽지 않음
├─ archive/YYYY-MM/           # 정리로 옮겨진 문서
└─ .doc-keeper.json           # 보관 일수·마지막 정리일·허브 연결 문서
```

- 원본은 Markdown이고 맨 위 메타데이터(`type`, `status`, `title`, `updated`, 3줄 요약 `tldr`)로 관리한다. HTML·허브·목록은 `scripts/docs.py`(python3 표준 라이브러리만)가 만든다.
- 상태는 하나다: `draft → reviewed → final`, 끝나면 `archived`. AI가 만드는 문서는 draft이고, reviewed·final은 사용자가 말했을 때만 바꾼다. reviewed·final을 AI가 고치면(사용자가 시킨 수정 포함) 상태는 그대로 두고 `unconfirmed`에 바뀐 곳을 적어 허브 확인 목록에 올린다. 사용자가 "확인했어"라고 하면 지운다. AI는 final만 기준으로 삼는다.
- 문서 제목과 파일 이름에 공백을 쓰지 않는다 (`주문_취소_설계`). check가 오류로 낸다.
- 스킬을 부를 때마다 `sweep`으로 정리 대상(기간이 지난 raw, archived 문서)을 보고, 마지막 정리가 7일을 넘었으면 목록을 보여 주고 사용자가 승인한 뒤에만 지운다.

| 명령 | 하는 일 |
|---|---|
| `docs.py check [DOCS_DIR]` | 메타데이터·3줄 요약·제목·테스트 표 검사 (오류면 종료 코드 1) |
| `docs.py build [DOCS_DIR]` | 문서별 HTML, `index.html`, `INDEX.md` 생성 |
| `docs.py sweep [DOCS_DIR] [--apply]` | 정리 대상 목록. `--apply`일 때만 지우고 옮김 |

`status-dashboard`(이슈·작업 진행), `screen-spec`(실제 화면 기반 화면설계서, 여기서는 링크로만 연결), `war-room`(AI 작업 기록, 따로 둠)과 역할이 다르다.

---

## Repository layout

```
.claude-plugin/
├─ plugin.json          # 플러그인 메타데이터
└─ marketplace.json     # Claude Code·Codex가 읽는 마켓플레이스
plugin.json             # ChatGPT·Codex용 Agent Plugins 매니페스트
skills/<name>/
├─ SKILL.md             # 진입점 (frontmatter description = 트리거)
├─ references/          # 필요할 때만 읽는 상세 문서
└─ template/            # 대상 프로젝트에 복사되는 파일
hooks/
├─ hooks.json           # 진입점 register.ts 하나를 가리킴
├─ register.ts          # commander-band, question-band, war-room-guard를 함께 등록
├─ commander-band/      # mod 구현 + 테스트
├─ question-band/       # mod 구현 + 테스트
└─ war-room-guard/      # mod 구현 + 테스트
agents/evaluator.md     # war-room 읽기 전용 중간 점검 에이전트
types/index.d.ts        # mod 타입 선언
```

## Development

GitHub Actions는 PR과 `main` 푸시 때 Ubuntu와 macOS에서 Python 테스트를 실행한다. Ubuntu에서는 Claude Code로 플러그인 검증과 mod 테스트도 실행한다.

```sh
# 로컬 플러그인으로 세션 열기
claude --plugin-dir <armory 클론 경로>

# 매니페스트·스킬 검증
claude plugin validate .

# mod 테스트
claude plugin test .

# doc-keeper 스크립트 테스트
python3 -m unittest discover -s skills/doc-keeper/scripts

# war-room 업그레이드 테스트
python3 -m unittest discover -s skills/war-room/scripts
```

- 스킬을 고친 뒤 열려 있는 세션에 반영하려면 `/reload-plugins`를 실행한다.
- 커밋 메시지는 `commit` 스킬 형식(`<type>: <한글 제목>`)을 따른다.
- `skills/war-room/template/` 아래 파일을 바꾸면 `template/config.json`의 `templateVersion`을 1 올린다. 설치된 프로젝트에 반영 질문이 뜨는 기준이다. 기본 롤 템플릿을 바꿨으면 커밋 전에 `python3 skills/war-room/template-history/build.py`를 실행하고 바뀐 문장 목록을 같은 커밋에 넣는다.
- 스킬은 특정 프로젝트·회사 용어 없이 일반화해서 쓴다. 예시는 중립 도메인(쇼핑몰, 관리자 화면)을 쓴다.

## License

[MIT](LICENSE)
