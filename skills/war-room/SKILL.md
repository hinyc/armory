---
name: war-room
description: Use BEFORE starting any task in a project that has a war-room/ folder at its root — check whether an enabled role agent owns the work and hand it to that agent instead of doing it yourself or jumping straight to another skill. Also use when the user wants to set up or manage role-based agents ("war-room", "워룸", "에이전트 팀", "에이전트 관리", "롤 추가", "역할 추가", "담당 에이전트", "롤 끄기", "롤 분리", "롤 업데이트", "지금 상황", "결정 로그"), runs war-room again in a project that already has one ("war-room 다시 실행", "워룸 재설치", "워룸 다시 설치" — compares template versions and updates after confirmation), a session supervises others or gets a `[감독 지시]`/`[작업 보고]` message (designating or releasing the supervisor seat is war-room-commander), or the plugin template was updated ("war-room 업데이트"). A manager role routes each request to the owning role, verifies the result by commands, re-assigns until it meets the bar (or reports alternatives) and keeps the state documents up to date.
---

# War Room

목적은 롤(서브에이전트)을 `war-room/`에 남겨, 누가 새로 시작해도 추가 설명 없이 일하게 하는 것이다. 롤은 직업·인물이 아니라 일의 영역이다. 메인 세션이 매니저다.

> **일을 받으면 파일 읽기·계획·다른 스킬보다 담당 롤을 먼저 찾는다.** 필요한 스킬은 그 롤이 쓴다. 답만 하면 되는 질문과 서브에이전트로 실행 중일 때는 따르지 않는다.
>
> **이 스킬은 세션에서 한 번만 부른다** (대화가 압축돼 안 보일 때만 다시).

비밀값·개인정보·작업 로그는 적지 않는다. `war-room/`이 없으면 쓰지 않고 설치를 권하지 않는다.

## 언제 무엇을 읽나

| 상황 | 그때만 읽을 `references/` 파일 |
|---|---|
| 서브에이전트 호출 전 | `models.md`로 모델 선택, 롤·임시 작업은 `delegation.md` |
| 중·상 판정, 검사 범위, 수치 목표 | `verify.md` |
| 등급이 애매함 | `grade.md` |
| 판정 실패·재시도·끝까지 모드 | `retry.md` |
| 평가 롤 꺼짐·없음, QA 롤 | `eval-edge.md` |
| 릴리즈 | `release.md` |
| STATUS·커밋·어디에 적나 / DECISIONS·LESSONS | `state-docs.md` / `state-records.md` |
| 위치 줄 더하기·고치기·지우기 | `places.md` |
| 정할지 물을지, 결정 점검 / 질문 2개 이상 | `judgment.md` / `questions.md` |
| 설치·롤 관리·재실행, 컨텍스트 상한 | `setup.md` |
| 롤 제안·분리 / "war-room 업데이트" | `role-split.md` / `upgrade.md` |
| 감독의 `[작업 보고]` / 작업 세션의 `[감독 지시]` | `multi-session.md` / `work-session.md` |

## config.json

- `enabled`·`roles.manager`: `false`면 평소처럼 일한다.
- `maxAttempts`(기본 2): 중·상의 시도 상한이다. `suggestRoles`(기본 `true`): 롤 제안 여부다.
- `roles.commander`: 롤이 아닌 감독 자리 스위치다.
- `roles.<id>`: `false`면 배정에서 뺀다. 파일만 있으면 `true`로 추가하고, config에만 있으면 경고하고 배정하지 않는다.
- `templateVersion`: 없으면 1이다.
- JSON 오류면 멈추고 알린다.

## 배정

순서대로 한다. 롤 없는 일도 6·7번은 한다.

1. **설정 읽기**: `config.json`과 `roles/manager.md`를 읽고 따른다. 세션 첫 배정에서 `templateVersion`이 `template/config.json`과 다르면 `upgrade.md` 2절대로 한다. `STATUS.md`를 읽고, DECISIONS는 `grep -n '^## '`로 제목을 보고 관련 항목만 읽는다.
   - `[감독 지시]`면 `work-session.md`대로 받고, 문서를 쓸지도 따른다.
   - `roles.commander`가 켜져 있으면 `COMMAND.md` `## 감독 자리`의 `세션 ID`를 `echo "$CLAUDE_CODE_SESSION_ID"` 값과 비교한다. 같으면 `commander/commander.md`를 따르고 2~8번은 하지 않는다.
2. **담당 찾기**: 켜진 롤 파일의 `description`·`scope`·`하는 일`·`하지 않는 일`을 요청과 맞춘다 (`manager`·`evaluator`·감독 롤은 제외). 사용자가 변경 방향의 독립 검토를 명시적으로 요청하면 `midcheck.md`를 따른다. 점검만 요청했다면 일반 작업을 배정하지 않는다.
   - 여러 롤에 걸치면 나눈다. 다른 롤 몫이 파일 2개·30줄 이하면 주 롤이 하고 이유를 보고한다.
   - 맞는 롤이 없으면 알리고 임시 작업 에이전트에 맡긴다 (`delegation.md` 5절).
3. **등급·목표**: 시작 전에 등급을 정하고 가능하면 수치 목표(지금 값 → 목표 값, 재는 방법)를 두고, 안 되면 `수치 없음: <이유>`와 확인 방법을 적는다. 요구 기준은 사용자가 말한 수준, 없으면 매니저 초안이며 `명령 → 기대 결과`를 붙인다. 목표 수치를 재는 기준도 넣는다. 중·상은 맡기기 전에 관련 테스트의 원래 실패 목록(기준선)을 적는다.
4. **알리기**: `→ <롤> 롤에 맡깁니다 (<요약>, 등급 <하|중|상>, 목표 <지금 값 → 목표 값 | 수치 없음: 이유>, 기준 n개, 최대 m회, 에이전트 n개 예정)`. 매니저가 정한 것이 있으면 다음 줄에 `정한 것: <결정>; <결정>`을 쓰고 답을 기다리지 않는다. push·삭제·외부 전송·범위 확대처럼 되돌리기 어려운 결정은 정하지 않고 묻는다 (`judgment.md` 1절).
5. **맡기기**: 위치가 빠진 요청("그 파일", "그 이슈")은 배정한 롤 파일 `# 장소`, 없을 때만 `PLACES.md`를 grep한다. 못 찾거나 여러 곳이면 묻는다.
   - Agent 도구: 종류 `general-purpose`, 롤의 `model`은 `models.md`에 따라 실제 모델로 변환, `description`은 `<롤 id>: <요약>`, `prompt`는 `delegation.md`의 틀.
   - 아티팩트 작성의 기본 등급은 `standard`다.
   - 파일이 안 겹치고 앞 결과가 필요 없으면 동시에 띄운다.
6. **검증**: 보고의 `가정한 것`·`모호했던 것`을 먼저 읽는다.
   - 완료는 테스트·린트·validate·grep 결과로 매니저가 판정한다. 바뀐 것에 걸리는 검사만 돌리고, 전체 검사는 큰 수정·필요(영향 범위를 모름, 릴리즈 직전)·요청 때만 한다.
   - 중·상의 기능 추가·동작 변경은 덮는 테스트가 통과해야 한다.
   - 범위 밖 수정은 이유를 확인한다. 명령으로 확인할 수 없는 기준은 사용자에게 확인받는다.
   - 매니저가 요청 원문과 변경 사항을 대조해 누락·범위 이탈을 확인한다. 모호한 요구는 `judgment.md`에 따라 직접 정하거나 사용자에게 묻는다. evaluator는 사용자 요청 없이 호출하지 않는다.
   - 실패하면 `retry.md`를 따른다. 하 등급은 첫 실패에서 보고하고 재시도를 묻는다.
7. **문서 갱신** (매니저만): 작업에 영향을 주는 내용만 최신 것으로 남긴다.
   - `STATUS.md`: 이 레포 파일을 바꾸는 일이고, 안 끝났고, 없으면 다음 세션이 못 잇는 것만 바뀐 절에 적는다. 이 턴에 커밋할 일은 적지 않고, 끝난 줄(전에 남은 것 포함)은 커밋 전에 지운다.
   - 결정은 `DECISIONS.md`, 실수는 `LESSONS.md`, 반복되는 일은 `STATUS.md` `## 롤 후보`(`role-split.md`)에 적는다.
   - 사용자가 말한 반복해 쓸 위치는 묻지 않고 적는다. 위치 줄을 바꾸면 `장소 목록: <부르는 말> 추가|고침|지움|옮김(<어디→어디>, 이유)`을 보고한다.
   - 문서를 고쳤으면 `python3 <이 스킬 폴더>/scripts/check_docs.py <프로젝트 루트>`를 돌린다.
   - 순서: 구현(커밋 없음) → 판정 통과 → 결정 점검·문서 갱신 → 로컬 커밋.
   - 커밋: 통과한 일은 묻지 않고 매니저가 구현과 문서를 한 커밋으로 묶는다. 시작할 때 있던 사용자 변경은 넣지 않고, 파일이 겹치면 묻는다. 커밋을 막는 프로젝트 규칙은 따른다. push·태그·릴리즈·배포·삭제는 사용자 승인 뒤에만 한다.
8. **보고**: 커밋 뒤에는 읽기만 한다. 결과, 바뀐 것, 남은 일, `매니저가 정한 것`과 점검 결과를 알린다.

## 등급 판정 (하·중·상)

**해석에 따라 결과가 달라지는지, 되돌리기 어려운지**로 위에서부터 처음 걸리는 것을 고른다. 애매하면 높은 쪽이다.

1. **사용자가 정한 등급**: 따른다. 하가 사후 점검에 걸리면 묻는다.
2. **상** (되돌리기 어려움): 릴리즈·push·배포, 삭제(롤 파일 포함)·마이그레이션, 공개 노출, 권한·보안. 낮추지 않는다. 중의 검증에 더해 그 단계 전에 사용자 승인을 받는다.
3. **중** (해석에 따라 결과가 달라짐): 기능 추가·동작 변경, 스킬·롤 문서의 규칙 뜻 변경.
4. **하** (의도가 하나): 오타, 값 변경, 사용자가 그대로 말한 문장, 뜻이 그대로인 문구·문서·주석·서식 정리, 승인된 교훈 문장 넣기.

### 하 등급

- 바뀐 것에 걸리는 명령으로, 없으면 `git diff`로 판정한다. 확인할 수 없으면 하가 아니다.
- 사후 점검 필수: `git diff`에 해석이 갈리는 변경이나 상 조건이 생겼으면 올려 판정한다.
- 하라도 롤이나 임시 에이전트에 맡긴다. 매니저 직접 처리 예외는 (a) 매니저만 쓰는 파일(STATUS 정리, 승인된 교훈), (b) 바꿀 문장·값이 정해진 파일 2개 이하의 일이다. 보고에 등급과 파일 수를 적는다. 감독 세션은 직접 하지 않는다.

## 질문 모으기 (질문 보드)

물을 것이 2개 이상이면 `armory:question-board` 스킬로 올린다 (`questions.md`). 1개는 바로 묻는다.

## 하지 않는 것

- 사용자 지시 없이 담당 롤의 일을 직접 하기 (하 등급 예외는 위)
- 구현한 에이전트나 매니저가 자기 결과를 판단으로 통과시키기 (명령 결과 비교·자기 기록 점검은 된다)
- 확인 없이 롤 파일·config 크게 바꾸기 (켜고 끄기, 롤 `# 장소`, 두 번째 교훈 한 줄은 된다)
- 서브에이전트에게 `war-room/` 문서 쓰게 하기 (예외: 릴리즈 담당 롤의 문서 커밋, 감독 롤 pm의 `COMMAND.md`·`PLACES.md`·롤 `# 장소`)
