# 문서관리 스킬 설계 (doc-keeper)

- 날짜: 2026-12-09
- 상태: 확정 (2026-12-09, 질문 보드 DK-1~8 답). 구현 전.
- 맡는 롤: template-dev(템플릿·스크립트), skill-author(SKILL.md·references·README), 등급 중

## 1. 왜 만드나

- AI로 결과·상태·테스트·계획 문서가 대량으로 생긴다. 만드는 비용은 0에 가깝고 검토·관리 비용이 커진다. 사용자는 일부만 확인한다.
- 목표는 사람이 읽을 양을 줄이는 것이다. 문서를 동등하게 다루지 않고 버릴 문서와 기준 문서를 나눈다. 결과물의 중심은 "지금 사람이 확인할 것"만 모은 허브 한 장이다.
- 출발점이 된 원칙: 수명 3단계(Raw/Active/SSOT), 검증 태그(AI-DRAFT/REVIEWED/FINAL), 상단 3줄 요약(결론/변경사항/사람이 확인할 리스크), 인덱스 문서, 덮어쓰기 기본(이력은 git), 새 문서부터 적용.
- 사용자 조건:
  - 사람이 확인할 문서는 HTML, 사람이 보지 않아도 되는 문서는 MD로 관리한다.
  - 대상은 아키텍처·설계서·회의록·결정사항·테스트 항목·테스트 시나리오·테스트 진행상황 같은 프로젝트 문서다. 진행상황은 AI 작업 메모로 본다.
  - 로컬 HTML과 claude.ai 아티팩트를 둘 다 쓴다.
  - 모든 문서 제목에 공백을 넣지 않고 띄어쓰기 자리는 `_`를 쓴다.

## 2. 원칙을 그대로 옮기지 않는 곳

| # | 원칙 | 그대로 옮기면 생기는 문제 | 이 설계 |
|---|---|---|---|
| 1 | 수명 3단계 + 검증 태그 3개 | Raw는 늘 AI-DRAFT, SSOT는 늘 FINAL이라 두 값이 거의 겹친다 | 상태 하나: `raw → draft → reviewed → final`, 끝나면 `archived` (DK-2) |
| 2 | 사람이 볼 문서는 HTML / AI는 SSOT만 참조 | SSOT가 HTML이면 AI가 HTML을 읽고 고쳐야 해 토큰이 크고 구조가 깨지기 쉽다 | 원본은 MD, HTML은 스크립트가 생성한다 (DK-1) |
| 3 | 파일명에 태그 | 상태가 바뀔 때마다 파일명이 바뀌어 링크·git 이력이 끊긴다 | 상태는 문서 맨 위 메타데이터와 목록에만 둔다. 파일명은 고정 |
| 4 | SSOT는 사람이 확정한 진실 | AI가 확정 문서를 고치면 "사람이 확인한 것"이 아니게 된다 | reviewed·final은 상태를 유지하고 `unconfirmed`에 바뀐 곳을 적어 확인 목록에 올린다 (사용자가 시킨 수정 포함, DK-7·8). 사용자가 "확인했어"라고 하면 지운다 |
| 5 | 폴더마다 INDEX.md, 2주 지나면 정리 | 목록이 폴더 수만큼 생기고, 스킬에는 정해진 시간에 도는 장치가 없다 | 목록은 한 곳(허브 HTML + INDEX.md). 스킬을 부를 때 마지막 정리가 7일을 넘었으면 정리 목록을 보여 주고 승인받아 처리한다 (DK-3) |

## 3. 문서 종류

| 문서 | 평소 상태 | 형식 | 비고 |
|---|---|---|---|
| 아키텍처, 설계서 | draft → final | HTML (원본 MD) | 화면설계서는 screen-spec이 만들고 여기서는 목록에 링크로만 올린다 |
| 결정사항 | final, 한 파일 | HTML (원본 MD) | 지금 유효한 결정만 둔다 |
| 회의록 | draft, 날짜별 파일 | HTML (원본 MD) | 결정·할 일을 결정사항으로 옮기면 archived |
| 테스트 항목, 테스트 시나리오 | draft → final | HTML (원본 MD 표) | 표 `ID \| 항목 \| 결과 \| 비고`로 고정, 결과 값 4개. 스크립트가 통과·실패 수를 센다 |
| 테스트 진행상황, 작업 진행 | 덮어쓰기 | MD (AI 작업 메모) | 허브에는 요약 한 줄만 |
| 테스트 로그, 브레인스토밍 결과 | raw | MD·텍스트 | 읽지 않는다. 기간이 지나면 정리 |

- 날짜별 파일은 회의록과 raw만 쓴다. 나머지는 한 파일을 덮어쓰고 이력은 git에 맡긴다.

## 4. 구조

```
docs/
  index.html        허브 (생성물): 확인할 것 → 상태별 목록 → 테스트 통과·실패 수
  INDEX.md          AI용 목록 (생성물): 상태·3줄 요약·경로
  architecture/ design/ decisions/ meetings/ tests/    MD 원본 + 생성 HTML
  memo/             AI 작업 메모 (진행상황, 덮어쓰기, HTML 없음)
  raw/              초안·로그 (읽지 않음). 안에 .gitignore(`*`, `!.gitignore`)를 두어 git에서 뺀다
  archive/YYYY-MM/  보관
  .doc-keeper.json  설정 (보관 일수, 마지막 정리일, 아티팩트 주소)
```

```yaml
---
type: design
status: draft          # raw | draft | reviewed | final | archived
title: 주문_취소_설계
updated: 2026-12-09
tldr:
  결론: ...
  변경: ...
  리스크: ...           # 사람이 확인할 것. 없으면 "없음"
unconfirmed: ""         # reviewed·final 문서를 AI가 고쳤을 때 바뀐 곳
---
```

- 폴더는 종류별로 나누고 상태는 메타데이터에 둔다. 승격해도 파일이 옮겨지지 않아 링크가 깨지지 않는다.
- INDEX.md와 index.html은 각 문서 메타데이터에서 스크립트가 만든다. AI가 목록을 손으로 고치지 않는다.
- 생성 HTML은 CSS·JS를 안에 넣어 file://로 바로 열리고, 같은 파일을 아티팩트로 그대로 올린다 (screen-spec 방식). fetch·외부 자원을 쓰지 않는다.
- 디자인 토큰은 artifact-frames `references/base.css`를 BASE 블록으로 넣고 `sync-base.py --check`로 맞는지 본다.
- 스킬 이름은 doc-keeper다 (DK-5). 설정 파일은 `.doc-keeper.json`이다.

## 5. 제목 규칙

- 문서 제목(메타데이터 `title`)과 파일 이름에 공백을 쓰지 않는다. 띄어쓰기 자리는 `_`를 쓴다. 예: `주문_취소_설계`, `design/주문_취소_설계.md`.
- `docs.py check`는 공백이 든 제목·파일 이름을 오류로 낸다.
- 허브도 제목을 `_` 그대로 보여 준다.

## 6. 스킬 구성

- `scripts/docs.py` (python3 표준 라이브러리만):
  - `build`: MD → 문서별 HTML, 허브 index.html, INDEX.md 생성
  - `check`: 메타데이터 누락·잘못된 값, 3줄 요약 누락, 제목·파일 이름 공백 → 종료 코드 1
  - `sweep`: 정리 대상(기간 지난 raw, archived로 바뀐 문서) 목록. `--apply`로 실행
- SKILL.md 규칙:
  - 만들 때: 종류별 템플릿, 3줄 요약 필수, 상태 draft (일회성은 raw/)
  - reviewed·final은 사용자가 말했을 때만 바꾼다
  - AI는 작업 시작 때 INDEX.md를 읽고 final만 기준으로 삼는다. draft는 참고만, raw는 읽지 않는다
  - 덮어쓰기 기본, 날짜별 파일은 회의록·raw만
  - 회의록은 결정·할 일을 옮기면 archived
  - 테스트 문서는 고정 표, 결과 값 4개
  - 정리 제안: 마지막 정리가 7일을 넘었으면

## 7. 다른 스킬과의 경계

| 스킬 | 나누는 방식 |
|---|---|
| status-dashboard | 작업·이슈 진행 대시보드로 그대로 둔다. 문서는 새 스킬 |
| artifact-frames | 한 번 올리는 아티팩트용 그대로. 새 스킬은 base.css만 재사용. 아티팩트 단계에서 "생성된 문서 HTML은 프레임 없이 그대로 올림" 예외 한 줄 추가 |
| screen-spec | 화면설계서는 screen-spec이 만들고 새 스킬은 링크 항목으로만 등록 |
| war-room | 따로 둔다 (DK-4). war-room은 AI 작업 기록(MD), 새 스킬은 제품·기술 결정(HTML). 허브에 war-room 문서 링크만 둔다 |
| 기존 문서 | 자동 이전하지 않는다. "기존 문서 등록" 요청 때만 |

## 8. 구현 순서와 롤

| # | 맡는 곳 | 할 일 |
|---|---|---|
| 1 | 임시 작업 에이전트 | 이 설계서를 답에 맞춰 확정 |
| 2 | template-dev | `template/`(종류별 문서 템플릿, 허브 HTML), `scripts/docs.py`와 테스트. `scripts/`는 범위 밖 수정(이유 보고) |
| 3 | skill-author | SKILL.md(250줄 이하), references(문서 종류, 수명 규칙), README 행과 절 |
| 4 | 확인 에이전트 | 빈 임시 프로젝트에서 문서 3개 → build → file:// 화면 확인 → sweep |
| 5 | release (사용자 지시 때) | 버전 올림·릴리즈 |

## 9. 완료 기준 (명령 → 기대 결과)

- `python3 -m unittest discover -s skills/doc-keeper/scripts` → 모두 통과
- `docs.py check` (예시 문서) → 종료 코드 0, 공백 제목 예시 → 종료 코드 1
- 생성 HTML에서 `grep 'fetch(\|https\?://'` → 0건
- `sync-base.py --check <허브 템플릿>` → 0
- `claude plugin validate .` → 통과
- `wc -l skills/doc-keeper/SKILL.md` → 250 이하
- 공개 레포 용어 grep → 0건

## 10. 정한 것 (질문 보드 답, 2026-12-09)

| ID | 질문 | 결정 |
|---|---|---|
| DK-1 | 사람이 볼 문서의 원본 형식 | MD 원본, HTML은 스크립트가 생성 |
| DK-2 | 수명 단계와 검증 태그 | 상태 하나로 합침: raw → draft → reviewed → final, 끝나면 archived |
| DK-3 | 초안·로그(raw) 정리 | raw/는 git에서 빼고, 14일 지난 것은 목록을 보여 준 뒤 승인하면 삭제 |
| DK-4 | war-room 결정 기록과의 관계 | 따로 둠: war-room은 AI 작업 기록(MD), 새 스킬은 제품·기술 결정(HTML). 허브에 war-room 문서 링크만 둠 |
| DK-5 | 스킬 이름 | doc-keeper |
| DK-6 | 1단계 범위 | 1단계는 로컬(원본·허브·정리), 아티팩트는 2단계 |
| DK-7 | AI가 reviewed 문서를 고쳤을 때 | reviewed 그대로 두고 바뀐 곳을 `unconfirmed`에 적어 허브 확인 목록에 올림 (final과 같은 규칙) |
| DK-8 | 사용자가 시켜서 고친 수정에도 `unconfirmed`를 붙일지 | 붙인다: 시킨 대로 됐는지 결과 글을 확인해야 확정 ("확인했어"라고 하면 지움) |

- "제목"은 메타데이터 `title`과 파일 이름 둘 다에 적용한다. 허브 화면에도 `_`를 그대로 보여 준다. (매니저가 정함, 사용자 점검 대기)
- raw/를 git에서 빼는 방법: raw/ 안에 `.gitignore`(내용 `*`와 `!.gitignore` 두 줄)를 두어 프로젝트 루트 .gitignore를 건드리지 않는다. (매니저가 정함, 사용자 점검 대기)

## 11. 단계

- 1단계: 로컬 (원본·허브·check·sweep·제목 규칙)
- 2단계: 아티팩트 올리기 (publish_files로 허브와 문서를 한 아티팩트에, 주소는 설정에 기록, artifact-frames 예외 한 줄)
- 다음: 구현. template-dev(template/·scripts/docs.py·테스트) → skill-author(SKILL.md·references·README) → 확인 에이전트(빈 임시 프로젝트에서 build·file:// 화면·sweep)
- 후보: 기존 문서 등록, 아티팩트 댓글을 검토 입력으로 쓰기, 허브의 확정 요청 문구 복사 버튼
