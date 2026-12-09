# 현재 상황

> 지금 상태만 적는다 (진행도·문제·막힌 이유·하고 있는 일). 끝난 일은 지우고 기록은 git log와 archive에 맡긴다. 매니저가 작업이 끝날 때마다 바뀐 절만 고친다. 통째로 다시 쓰지 않는다.

갱신: 2026-12-09

## 진행 중 (형식: `롤 · 작업 · 등급 · 시도 n/최대 · 남은 실패 기준 · 기준이 적힌 곳(계획·설계 문서 경로)`)

- 없음


## 다음 할 일

- doc-keeper 2단계(아티팩트 올리기)는 설계서 11절, 사용자 지시 때
- doc-keeper 허브 후보: 종류 필터를 켜면 항목이 없는 상태 묶음의 제목과 빈 표가 남음 (template/hub.html). 숨길지 사용자 결정 대기
- question-board 후보: 설정 파일이 없을 때 방식을 묻기 전에 기존 "질문 보드" 아티팩트를 찾아 그대로 쓰기 (사용자 결정 대기)

- 릴리즈 롤 scope에 gemini-extension.json 추가·완료 기준 "세 매니페스트 버전 같음" 여부 사용자 결정 대기
- artifact-frames 사용 피드백(commander-board 디자인 포함)은 SKILL.md 6절 표대로 반영
- 커밋 전 STATUS 규칙(state-docs.md 5절·verify.md 5절) 보완 후보: 실패 원복을 "미리 고친 부분만"으로 좁히기 (커밋 전부터 있던 STATUS 변경 보존, push 단계 실패 때 `git revert`가 릴리즈 커밋까지 되돌리지 않게)
- 질문 보드 규칙 후속 후보: 템플릿 roles/manager.md에 한 줄 추가(templateVersion 올림, template-dev), 감독 지정 때 목표·위임 질문도 보드로 받을지 사용자 결정

## 막힌 것

- 없음

## 점검할 결정 (중·상 일에서 매니저가 정한 결정. 형식: 날짜 · 작업 · 결정 · 이유 · 되돌리는 법. 점검이 끝나면 지우고, 다시 쓸 때도 이어서 남긴다)

- 2026-12-07 · artifact-frames · 프레임 5종 = 화면설계서·기능설계서(Docs 기본)·점검표·현황 보드·보고서(비교 흡수) · 사용자가 꼽은 3종 + 자주 만든 유형 2종 · frames/ 파일 교체
- 2026-12-07 · artifact-frames · 디자인 토큰을 화면설계서(슬레이트+파랑)로 통일, 시스템 글꼴 · 한 가지로 통일하려고 · references/base.css 고치고 sync-base.py 실행
- 2026-12-07 · war-room 질문 보드 · 규칙을 SKILL.md 한 절에 두고 references 7곳은 참조 한 줄만; 감독 지정 질문·mod 지침은 제외 · 중복 없이 한 곳, 규칙 뜻 변경 최소 · 절과 참조 줄 삭제
- 2026-12-08 · Gemini 확장 · 루트를 그대로 확장으로(gemini-extension.json만 추가, skills/ 재사용), hooks mod는 제외, 버전 minor · 파일 복제 없이 한 소스 유지 · gemini-extension.json 삭제
- 2026-12-09 · doc-keeper 설계 · "제목" 규칙(공백 대신 `_`)을 메타데이터 title과 파일 이름 둘 다에 적용, 허브에도 `_` 그대로 표시 · 사용자 조건 "모든 문서 제목"을 넓게 읽음 · 설계서 5·10절에서 파일 이름 적용 줄 삭제
- 2026-12-09 · doc-keeper 설계 · raw/를 git에서 빼는 방법은 raw/ 안의 `.gitignore`(`*`, `!.gitignore`) · 공개·사용자 프로젝트의 루트 .gitignore를 건드리지 않으려고 · 설계서 4·10절에서 루트 .gitignore 방식으로 교체
- 2026-12-09 · doc-keeper 구현 (template-dev) · 명령은 `docs.py <build|check|sweep> [DOCS_DIR] [--apply]`, init 없이 build가 check를 먼저 돌리고 없는 `.doc-keeper.json`·`raw/.gitignore`를 만듦 · 설계서에 인자 형식이 없었고 명령 수를 줄이려고 · docs.py cli와 SKILL.md 명령 절 수정
- 2026-12-09 · doc-keeper 구현 (template-dev) · 테스트 문서 표 헤더 `| ID | 항목 | 결과 | 비고 |` 고정, 결과 값 통과·실패·보류·미실행 4개, 3줄 요약은 memo 포함 모든 문서 필수, raw 정리는 파일 수정 시각 기준 · 스크립트가 통과·실패를 세려면 형식이 고정돼야 해서 · dockeeper/testtable.py·schema.py·sweep.py와 테스트 수정
- 2026-12-09 · doc-keeper 구현 (skill-author) · 스크립트 경로는 `SKILL_DIR` 방식, references 3개(doc-types·lifecycle·scripts), 정리 대상 없을 때 --apply는 승인 없이 last_sweep만, 일부 승인은 touch·상태 되돌림 뒤 재확인, AI가 새로 만든 결정 문서도 draft, 이름 없이 "다 확정해"면 목록 보이고 되물음 · 설계서에 없어 문서에 채움 · skills/doc-keeper/references/lifecycle.md 해당 줄 수정
- 2026-12-09 · doc-keeper 마무리 · 검사 오류가 남은 채 `sweep --apply`면 정리는 적용하고 build는 건너뛰며 경고 줄 + 종료 코드 1 · 약속상 1은 "검사 오류 있음"이라 · docs.py sweep 경로와 references/scripts.md 해당 줄 수정
- 2026-12-09 · doc-keeper 마무리 · tldr 세 칸에 템플릿 안내 문구가 (앞뒤 공백 무시) 완전 일치로 남으면 칸마다 check 오류, 문구는 schema.py 상수 + 템플릿과 같은지 보는 테스트 · 안내 문구가 리스크로 집계되지 않게 · loader.py 검사와 TLDR_PLACEHOLDERS 삭제
- 2026-12-09 · doc-keeper 마무리 (template-dev) · 허브 확인 종류 이름을 "확정 문서 변경 확인"에서 "문서 변경 확인"으로, 문서 페이지 "확인 필요" 상자도 reviewed까지 넓힘 · DK-7로 reviewed도 대상이 돼서 · hub.py·pages.py 문구와 대상 되돌림
- 2026-12-09 · doc-keeper 마무리 (skill-author) · "확인했어"는 status 그대로 unconfirmed만 비움, reviewed에 "확정"이면 final로 올리고 비움 · DK-8 답과 기존 확정 규칙을 이음 · SKILL.md 상태 규칙 절·lifecycle.md 해당 줄 수정
- 2026-12-07 · question-board 복사 · 보낸 기록은 레코드 copiedAnswer(복사 시점 답 내용)로 db/파일에 저장; 하나씩 복사·묶음 복사도 보냄으로 기록 · 같은 답이 위 버튼으로 다시 안 나가게 · copyAndMark 호출 2곳을 copy로 되돌림

## 롤 후보 (새 롤·분리·갱신 신호, 항목 앞에 [종류] 표시, 다시 쓸 때도 이어서 남김)

- 없음

