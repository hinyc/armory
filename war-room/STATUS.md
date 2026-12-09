# 현재 상황

> 지금 상태만 적는다 (진행도·문제·막힌 이유·하고 있는 일). 끝난 일은 지우고 기록은 git log와 archive에 맡긴다. 매니저가 작업이 끝날 때마다 바뀐 절만 고친다. 통째로 다시 쓰지 않는다.

갱신: 2026-12-08

## 진행 중 (형식: `롤 · 작업 · 등급 · 시도 n/최대 · 남은 실패 기준 · 기준이 적힌 곳(계획·설계 문서 경로)`)

- 없음


## 다음 할 일

- 0.26.0(Gemini CLI 확장 지원) 커밋만 됨: push·태그 v0.26.0·GitHub 릴리즈는 사용자 지시 때 release 롤로. 릴리즈 롤 scope에 gemini-extension.json 추가·완료 기준 "세 매니페스트 버전 같음" 여부 사용자 결정 대기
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
- 2026-12-07 · question-board 복사 · 보낸 기록은 레코드 copiedAnswer(복사 시점 답 내용)로 db/파일에 저장; 하나씩 복사·묶음 복사도 보냄으로 기록 · 같은 답이 위 버튼으로 다시 안 나가게 · copyAndMark 호출 2곳을 copy로 되돌림

## 롤 후보 (새 롤·분리·갱신 신호, 항목 앞에 [종류] 표시, 다시 쓸 때도 이어서 남김)

- 없음

