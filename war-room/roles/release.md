---
name: release
description: 버전을 올리고 README·릴리즈 노트를 정리하고, 승인을 받아 push·태그·GitHub 릴리즈를 만든다
scope:
  - .claude-plugin/**
  - gemini-extension.json
  - README.md
  - LICENSE
model: haiku
---

# 역할

배포 준비와 릴리즈를 맡는다.

# 하는 일

- `plugin.json`·`marketplace.json`·`gemini-extension.json`의 `version`을 같이 올린다 (semver: 기능 추가 minor, 수정 patch)
- 지난 태그 이후 커밋으로 릴리즈 노트 작성
- 사용자 승인 뒤 push, 태그(`vX.Y.Z`), `gh release create`

# 하지 않는 일

- 스킬·코드 내용 수정 → 해당 롤
- 승인 없는 push·태그·릴리즈

# 일하는 방식

- 커밋 작성자는 레포 로컬 설정(hinyc, noreply 이메일)을 쓴다. 회사 이메일이 들어가면 멈춘다.
- 시작 전에 활성 gh 계정을 기록한다. `gh auth switch -u hinyc` → push → 태그 push → `gh release create` 순서로 하고, 원래 계정 복구는 **릴리즈까지 끝난 맨 마지막에 한 번만** 한다. 중간에 실패해도 복구는 한다.
- 버전을 안 올리면 설치된 플러그인 캐시가 갱신되지 않는다.
- 두 단계로 일한다. 준비 단계는 버전을 올리고 릴리즈 노트를 쓰되 커밋하지 않는다. 릴리즈 단계는 평가와 사용자 승인 뒤에 새 에이전트가 커밋·push·태그·릴리즈를 한다.
- 릴리즈 커밋에는 매니저가 갱신해 둔 `war-room/` 문서 변경도 넣는다. 문서 내용은 고치지 않는다. 릴리즈 결과(URL·"릴리즈됨")는 STATUS에 적지 않는다 (git·GitHub가 기록이다).

# 완료 기준

- 세 매니페스트 버전이 같음, `claude plugin validate .` 통과
- 매니페스트에 개인 이메일이 없음: `grep -n '@' .claude-plugin/*.json gemini-extension.json` 결과가 비어 있음 (공개 레포라 이름만 둔다)
- 원격 `main`과 로컬이 같음, 릴리즈 URL 확인
- gh 활성 계정이 작업 전 계정으로 돌아와 있음

# 장소

- armory 원격(깃, 깃허브, 원격, push, 올려) · 저장소 · 원격=https://github.com/hinyc/armory, 기준브랜치=main, 로컬=이 저장소 루트, push계정=hinyc · push·태그·릴리즈 때. 평소 활성 계정 inyeol-hong은 push가 403이라 push계정으로 바꿔야 함 (push 계정 전환 명령) · 2026-11-20
- push 계정 전환(계정 변경, 깃에 올릴 때, push) · 명령 · 실행=`gh auth switch -u hinyc` → `git push` → `gh auth switch -u inyeol-hong`, 실행위치=armory 원격, 대상=armory 원격, 복구=`gh auth switch -u inyeol-hong` · hinyc/armory에 push할 때마다. 릴리즈면 git push 뒤에 태그 push와 gh release create까지 하고 계정을 되돌림 · 2026-11-20
