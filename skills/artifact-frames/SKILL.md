---
name: artifact-frames
description: Use BEFORE publishing any claude.ai artifact, page or Claude Docs document (publish_version, publish_files, Docs create) — every time, so the design stays the same across artifacts. Picks one of six fixed frames (screen spec, feature spec, checklist, status board, commander board, report/comparison) and fills its skeleton instead of designing from scratch. Triggers include "아티팩트로 만들어줘", "페이지로 올려줘", "화면설계서 아티팩트", "기능설계서", "점검표", "체크리스트 페이지", "현황판", "현황 페이지", "감독 판", "진행판", "지휘 보드", "작업 세션 현황", "보고서 아티팩트로", "비교 문서", "프레임", "디자인 통일".
---

# 아티팩트 프레임

아티팩트마다 디자인이 달라 번잡해지지 않게, 유형별 **프레임**(구조 규칙 + 바로 복사하는 골격)을 정해 두고 그대로 따른다. 새 아티팩트를 올리기 전에 이 스킬을 먼저 읽는다.

프레임 6개와 파일:

| id | 용도 | 규칙 | 골격 |
|---|---|---|---|
| `screen-spec` | 화면설계서 | `references/frames/screen-spec.md` | `references/frames/screen-spec.html` |
| `feature-spec` | 기능설계서 (Docs) | `references/frames/feature-spec.md` | `references/frames/feature-spec.skeleton.md` (대체 `feature-spec.html`) |
| `checklist` | 점검표 | `references/frames/checklist.md` | `references/frames/checklist.html` |
| `status-board` | 현황 보드 | `references/frames/status-board.md` | `references/frames/status-board.html` |
| `commander-board` | 감독 진행판 | `references/frames/commander-board.md` | `references/frames/commander-board.html` |
| `report` | 보고서·비교 분석 | `references/frames/report.md` | `references/frames/report.html` |

공통 디자인 토큰은 `references/base.css` 하나다. 모든 HTML 골격이 같은 내용을 `BASE` 블록으로 품고 있다.

## 언제 쓰나

- 아티팩트(웹 페이지, Claude Docs 문서)를 새로 만들어 올리려 할 때는 항상 먼저 쓴다. 요청에 "프레임"이라는 말이 없어도 쓴다.
- 쓰지 않는 경우:
  - 슬라이드·디자인 캔버스처럼 아티팩트 유형(type)에서 만드는 것.
  - 질문 보드(`question-board`)처럼 자기 템플릿을 가진 스킬이 만드는 페이지. 그 스킬의 템플릿을 쓴다.
  - 사용자가 이번 요청에서 디자인을 직접 말했을 때(색, 글꼴, 참고 페이지). 사용자 말이 먼저이고 프레임은 구조 참고만 한다.
  - 게임·도구·앱처럼 문서가 아니라 동작이 본체인 페이지. 서버 `guide`의 pages·design 규칙만 따른다.

## 1. 프레임 고르기

요청 문장의 신호로 고른다.

| 요청 신호 | 프레임 |
|---|---|
| 화면설계서, 화면명세, UI 명세, 화면별 캡처·상태 정리 | `screen-spec` |
| 기능설계서, 기능 설계, 구조·API·결정을 한 기능 단위로 정리 | `feature-spec` |
| 점검표, 체크리스트, 확인 목록, 검토 목록, 항목마다 체크 | `checklist` |
| 현황, 진행 상황, 현황판, 지금 어디까지, 직접 할 일 정리 | `status-board` |
| 감독 판, 진행판, 지휘 보드, 작업 세션 현황, 세션별 진행, 막힌 구간·질문 대기 한눈에 | `commander-board` |
| 보고서, 리포트, 테스트 결과, 비교, 분석, 조사 결과, 선택지 비교 | `report` |

신호가 둘 이상 걸리거나 하나도 안 걸리면 아래 순서로 판정한다.

1. 읽는 사람이 이 문서로 **무엇을 하는가**를 본다.
   - 화면을 만들거나 검수한다 → `screen-spec`
   - 기능을 구현·검토한다 → `feature-spec`
   - 항목마다 확인 표시를 한다 → `checklist`
   - 여러 작업 세션을 지휘하며 세션별 진행·막힌 곳·사용자 답 대기를 본다 → `commander-board`
   - 다음 행동·결정을 정한다 → `status-board` (진행 상태가 중심일 때) 또는 `report` (선택지 비교·판정이 중심일 때)
   - 결과를 읽고 판단한다 → `report`
2. 그래도 둘로 갈리면 구조가 더 구체적인 쪽을 고른다. 순서는 `screen-spec` > `feature-spec` > `checklist` > `commander-board` > `status-board` > `report`. `status-board`와 `commander-board`가 갈리면 세션·이슈·지시가 여럿이고 감독이 보는 판이면 `commander-board`, 한 작업의 현황이면 `status-board`. 되돌리기 쉬우니 묻지 않고 고른 뒤 최종 보고에 "정한 것: 프레임 `<id>` (이유 한 줄)"을 쓴다.
3. 한 요청에 두 유형이 섞이면(예: 현황 + 점검 항목) 주된 프레임 하나만 쓴다. 다른 쪽 내용은 그 프레임 안에서 표나 카드로 넣고, 다른 골격을 합치지 않는다.
4. 어느 프레임에도 안 맞으면 프레임 없이 **공통 규칙**만 적용한다 (아래 2절). 골격은 `report.html`에서 BASE 블록과 머리(`.doc-head`)만 가져온다. 이 경우 최종 보고에 "맞는 프레임 없음 → 공통 규칙만"이라고 쓴다.

## 2. 공통 규칙 (모든 프레임)

디자인 값은 `references/base.css`의 토큰에서만 가져온다. 골격을 고칠 때 새 색·크기를 직접 쓰지 않는다.

- **색**: 중립 슬레이트 바탕 + 강조색 하나(`--accent`) + 의미색 넷(`--ok` `--warn` `--bad` `--wait`). 의미색은 강조색과 따로 쓴다. 각각 `-soft` 짝(배지 배경)이 있다.
- **글꼴**: 시스템 글꼴만 쓴다(외부 글꼴을 불러오지 않는다). 본문 14px, 절 제목 22px, h1 26px, 코드는 `--font-mono`.
- **간격·모서리**: `--sp-1`~`--sp-6`(4·8·12·16·24·40px), 카드 8px, 배지 알약.
- **다크 모드**: 라이트 팔레트를 `:root`에 먼저 두고, `prefers-color-scheme`과 `data-theme="dark"`에서 같은 토큰을 다시 정의한다(`base.css`가 이미 한다). 색은 항상 토큰으로 칠하고 직접 hex를 쓰지 않는다. body 배경도 토큰이다.
- **머리**: 모든 문서가 같은 머리를 가진다. `h1`(제목) → `.lede`(결론 한 문장, 선택) → `.meta`(기준일 · 근거 · 작성자나 상태). 기준일과 근거가 없는 문서는 올리지 않는다.
- **결론 먼저**: 요약 상자나 `.lede`에 결론을 두고 상세는 그 아래에 둔다. 본문이 결론과 다른 말을 하지 않는다.
- **상태 배지**: `.badge` + `ok|warn|bad|info|wait`. 색만으로 구분하지 않고 두세 글자 문구를 함께 쓴다.
- **표**: `.tbl-wrap` 안에 둔다(넘치면 표 상자만 스크롤). 숫자 열은 오른쪽 정렬, 셀 하나는 두 문장 이하.
- **절 제목**: `h2` + 아래 2px 선. 번호가 문서 구조를 뜻할 때만 `.no`로 붙인다(화면설계서 `1.1.1`, 기능설계서 `1`~`9`).
- **글**: 짧은 평서문. 이모지를 표지로 쓰지 않는다. 사람 이름·회사 고유 이름은 사용자가 준 자료에서 온 것만 쓴다.
- **제목(`<title>`)**: `<대상> <프레임 이름>` 두세 단어 (예: "주문 시스템 개편 현황", "배포 전 점검표"). 설명을 대시나 콜론으로 잇지 않고, 날짜·버전은 제목에 넣지 않고 메타 줄에 쓴다. 제목과 `h1`은 같다.
- **서버 규칙(어기지 않는다)**: 한 페이지는 `<!DOCTYPE html>`로 시작하는 완전한 HTML. 외부 스크립트·글꼴은 허용 목록(cdnjs 등)만이고 이 프레임은 외부 자원을 쓰지 않는다. 이미지는 `data:`/`blob:` 또는 함께 올린 파일. `alert` `confirm` `print` 다운로드 버튼을 쓰지 않는다. 브라우저 저장 기능은 읽기·쓰기 모두 `try/catch`로 감싼다. 해시는 `#이름` 형식만. 첫 화면에서 모든 내용이 보여야 한다(스크롤·클릭 후 나타나는 내용 금지).

## 3. 만드는 절차

**작성은 표준 등급 에이전트가 한다.** 아티팩트(웹 페이지·Docs 문서)는 매니저·메인 세션이 직접 쓰지 않는다 (이 규칙은 프레임 밖 모든 아티팩트에 적용된다. `war-room`·`question-board` 스킬 참고). 2번까지(프레임 고르기)를 마친 뒤 war-room 스킬의 `references/models.md`에 따라 Agent 도구로 표준 등급 에이전트를 띄워 3~6번을 맡기고, 프롬프트에 프레임 규칙·골격 경로, 채울 내용(사실·숫자·출처), 작업 폴더, `title`·`icon`을 넘긴다. 7번은 에이전트가 돌려준 링크로 메인이 한다.

1. 이 세션에서 처음 올리면 아티팩트 서버의 `guide`(pages, design 토픽)를 읽는다. 서버 규칙이 이 스킬과 다르면 서버 규칙이 먼저다. 저장·업로드·다른 사람과 공유되는 데이터가 필요하면 `describe_capabilities`를 먼저 부른다.
2. 1절로 프레임을 정하고 맨 위 표의 규칙 파일을 읽는다.
3. 골격을 작업 폴더로 복사한다. 빈 프로젝트에서도 되게 폴더부터 만든다. `SKILL_DIR`은 이 스킬 폴더의 절대 경로다.

   ```sh
   SKILL_DIR=<이 SKILL.md가 있는 폴더의 절대 경로>
   mkdir -p .artifact-work/<이름>
   cp "$SKILL_DIR"/references/frames/checklist.html .artifact-work/<이름>/index.html
   ```

   `feature-spec`은 Docs로 만들 때 `feature-spec.skeleton.md`를 읽기만 하고 복사하지 않는다 (4번의 Docs 항목).
4. 칸을 채운다.
   - HTML: `BASE:START`~`BASE:END` 사이는 고치지 않는다. 그 아래 `FRAME` 블록의 CSS도 구조가 바뀌지 않는 한 그대로 둔다.
   - 골격의 예시 내용(쇼핑몰 예시, `2026-01-01`, `N개`)을 모두 지우고 실제 내용으로 바꾼다. 쓰지 않는 절·카드는 지운다. 단, `feature-spec`은 절을 지우지 않고 "해당 없음"을 쓴다.
   - Docs(`feature-spec`): Docs 서버 안내대로 뼈대(제목, 바이라인, 절마다 `pending` 블록)를 첫 호출로 만들고 절을 채운다. Docs 도구가 없으면 `feature-spec.html`을 쓴다.
5. 올리기 전에 확인한다.

   ```sh
   python3 "$SKILL_DIR"/references/sync-base.py --check .artifact-work/<이름>/index.html   # 일치 이어야 한다
   grep -nE '2026-01-01|N개|M개|<[가-힣 ]+>|캡처 없음|CK-0[12]' .artifact-work/<이름>/index.html   # 남은 예시 문구. 결과가 없어야 한다
   ```

   `캡처 없음`은 정말 캡처가 없는 카드에만 남겨도 된다.
6. `publish_files`로 올린다 (`as: index.html`, 이미지가 있으면 `shots/` 폴더도). `title`은 2절 제목 규칙, `icon`은 `report` `checklist` `board` `spec` 같은 일반 단어 하나. 파일이 아니라 내용을 바로 보낼 수밖에 없으면 `publish_version`.
7. 사용자에게 링크와 한 문장(무엇인지)만 알린다. 어느 프레임을 썼는지는 한 줄로 덧붙인다.

## 4. 기존 아티팩트를 고칠 때

- 이미 올라간 아티팩트를 프레임에 맞게 갈아엎지 않는다. 사용자에게 "프레임 `<id>`로 다시 만들까요, 지금 모양을 유지하고 내용만 고칠까요"를 묻고, 답이 없으면 지금 모양을 유지한다.
- 내용만 고치는 요청은 `edit_version`으로 그 자리를 고치고 디자인 값을 새로 만들지 않는다. 쓰이는 색·간격이 프레임 토큰과 다르면 그대로 두고 새로 더하는 부분만 토큰을 쓴다.
- 새 버전을 올릴 때는 읽어 둔 `base_version`을 쓴다. 공유 중이면 `shared_live`도 맞춘다 (서버 `guide` pages 절).

## 5. 기존 스킬과의 관계

- `screen-spec` 스킬: 실행 중인 웹 앱을 Playwright로 찍어 화면설계서 HTML을 **자동 생성**한다. 앱을 띄울 수 있고 캡처를 뽑아야 하면 그 스킬을 쓴다(그 결과물의 모양이 이 프레임 `screen-spec`과 같다). 앱이 없거나 손으로 쓴 화면설계서, 이미 있는 이미지를 묶는 경우만 이 프레임으로 쓴다. 생성된 문서를 아티팩트로 올리라고 하면 만든 HTML을 그대로 올린다(프레임으로 다시 짜지 않는다).
- `status-dashboard` 스킬: 로컬 폴더의 JSON을 AI가 계속 고치고 사람이 HTML로 보는 **상시 대시보드**다. 계속 갱신할 추적 문서면 그 스킬, 그 시점의 현황을 한 장으로 올리는 스냅샷이면 이 프레임 `status-board`다.
- `question-board` 스킬: 질문 보드 페이지는 그 스킬의 템플릿이 맡는다. 프레임을 적용하지 않는다. `commander-board`는 그 보드의 링크·질문 개수·제목만 `확인 필요` 절에 옮긴다.
- `war-room-commander` 스킬: 지휘 보드 `war-room/COMMAND.md`가 원본이고 `commander-board`는 그 스냅샷이다. 보드 필드 이름을 맞출 뿐 보드를 고치지 않는다.
- `issue-writer` 스킬: 이슈·티켓 본문 작성이라 대상이 아니다.

## 6. 사용자 피드백이 오면 어느 파일을 고치나

| 피드백 | 고칠 곳 |
|---|---|
| 색, 글꼴, 간격, 배지·표·카드 모양 (모든 문서에 해당) | `references/base.css`만 고치고 `python3 references/sync-base.py`로 골격에 퍼뜨린다. 끝에 `--check`로 확인 |
| 특정 프레임의 절 순서·칸·태그 | 그 프레임의 `frames/<id>.md`와 골격(`.html`, `feature-spec`은 `.skeleton.md`와 `.html` 둘). 같은 규칙이 SKILL.md 표에 있으면 같이 |
| 어느 프레임으로 갈지 헷갈림 | 이 SKILL.md 1절 표·판정 기준 |
| 새 유형이 반복해서 나옴 (같은 종류 요청이 두 번 이상 프레임 없이 처리됨) | 새 프레임: `frames/<id>.md` + 골격 + 위 표와 1절 표 + README 표. 프레임은 7개를 넘기지 않는다 |
| 이번 한 건만 다르게 | 그 아티팩트만 고치고 프레임은 건드리지 않는다. 같은 요청이 반복되면 그때 프레임에 반영한다 |

피드백을 반영해도 이미 올라간 아티팩트는 사용자가 말하기 전에는 다시 올리지 않는다.

## 참고 파일

- 토큰·부품: `references/base.css`
- 골격 동기화: `references/sync-base.py` (인자 없으면 `references/frames/` 안의 html 전체)
- 프레임별 규칙과 골격: `references/frames/`
