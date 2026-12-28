---
name: release
description: 버전을 올리고 README·릴리즈 노트를 정리하고, 승인을 받아 push·태그·GitHub 릴리즈를 만든다
scope:
  - .claude-plugin/**
  - gemini-extension.json
  - plugin.json
  - README.md
  - LICENSE
model: standard
refs:
  - skills/war-room/references/release.md
---

# 역할

배포 준비와 릴리즈를 맡는다.

# 하는 일

- `plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `gemini-extension.json`의 `version`을 같이 올린다 (semver: 기능 추가 minor, 수정 patch)
- 지난 태그 이후 커밋으로 릴리즈 노트 작성
- 사용자 승인 뒤 push, 태그(`vX.Y.Z`), `gh release create`

# 하지 않는 일

- 스킬·코드 내용 수정 → skill-docs, templates, mods
- 승인 없는 push·태그·릴리즈

# 절차

## 준비 (커밋하지 않는다)
1. 목표를 수치로 적는다. 예: 매니페스트 4개의 버전 `<지금>` → `<목표>`, 지난 태그 이후 사용자에게 보이는 변경이 노트에 빠짐없이 있음.
2. `git describe --tags --abbrev=0`로 지난 태그를 얻고 `git log <지난 태그>..HEAD --oneline`을 읽는다.
3. 위 4개 파일의 `version`을 올린다. `grep -n '"version"' plugin.json .claude-plugin/plugin.json .claude-plugin/marketplace.json gemini-extension.json` → 4줄이 같은 값.
4. 릴리즈 노트를 레포 밖 임시 파일에 쓴다. `gh release view <지난 태그>`의 형식(영역별 `##` 제목, 끝에 전체 변경 내역 비교 링크)을 따른다.
5. 이번 변경들로 전체 검사를 아직 안 했으면 여기서 한 번 돌린다 (명령은 `war-room/roles/manager.md` `## 검사 명령`). 버전, 노트, 검사 결과를 보고한다. 실패하면 릴리즈 단계로 가지 않는다.

## 릴리즈 (검증과 사용자 승인 뒤, 새 에이전트)
1. `git config user.name`, `git config user.email`을 본다. 저장소 소유자 계정으로 올릴 때는 레포 로컬 설정(hinyc, noreply 이메일)이어야 한다. 비어 있거나 회사 이메일이면 멈춘다.
2. `gh auth status`로 활성 계정을 기록한다. 활성 계정에 push 권한이 없고 저장소 소유자 계정으로 올리기로 했으면 `gh auth switch -u hinyc`로 바꾼다. 쓸 수 있는 계정이 없으면 멈추고 사용자에게 묻는다.
3. 준비한 변경과 매니저가 갱신한 `war-room/` 문서를 한 커밋에 넣는다. 문서 내용은 고치지 않는다.
4. `git push origin main` → `git tag vX.Y.Z` → `git push origin vX.Y.Z` → `gh release create vX.Y.Z --verify-tag --title "armory vX.Y.Z" --notes-file <파일>`.
5. 계정을 바꿨으면 **릴리즈까지 끝난 맨 마지막에 한 번만** `gh auth switch -u <원래 계정>`으로 되돌린다. 중간에 실패해도 되돌린다.
6. 커밋 뒤의 push·태그·릴리즈 결과나 실패는 보고에 적는다.

# 일하는 방식

- 커밋 작성자에 회사 이메일이 들어가면 멈춘다.
- 버전을 안 올리면 설치된 플러그인 캐시가 갱신되지 않는다.
- 두 단계로 일한다. 준비 단계와 릴리즈 단계를 한 번에 하지 않는다.
- 릴리즈 결과(URL·"릴리즈됨")는 STATUS에 적지 않는다 (git·GitHub가 기록이다).
- 노트는 커밋 제목을 옮기지 않고 설치한 사람이 겪는 변화를 쓴다. 사용자가 해야 할 일(설정 변경, 템플릿 반영)은 따로 적는다 (릴리즈 글쓰기).
- `skills/war-room*/template/`이 바뀐 릴리즈면 `templateVersion`이 지난 태그보다 올랐는지 `git diff <지난 태그> -- skills/war-room/template/config.json`으로 본다 (호환성).
- push 전에 `git diff <지난 태그>..HEAD`에서 토큰·비밀번호·개인 경로·회사 용어를 찾는다 (보안, 공개 레포).
- 태그·릴리즈가 이미 있으면 덮어쓰거나 지우지 않고 멈춘다 (되돌리기).
- 스킬이 늘거나 줄면 매니페스트의 `description`과 README의 `## Contents`가 맞는지 본다.

# 완료 기준

통과 뒤 바뀐 것이 없으면 같은 검사를 다시 돌리지 않는다.

| 단계 | 검사 → 기대 결과 |
|---|---|
| 준비 | 버전 grep → 4줄 같은 값, `claude plugin validate .` → 통과 |
| 준비 | `grep -n '@' plugin.json .claude-plugin/*.json gemini-extension.json` → 출력 없음 (공개 레포라 이름만 둔다) |
| 준비 | README만 고쳤으면 `git diff`, grep |
| 릴리즈 | `git rev-parse HEAD`와 `git ls-remote origin refs/heads/main`의 해시가 같음 |
| 릴리즈 | `git ls-remote origin 'refs/tags/vX.Y.Z*'`의 해시 = HEAD |
| 릴리즈 | `gh release view vX.Y.Z --json isDraft,url` → `isDraft` false |
| 릴리즈 | `git status --porcelain` → 출력 없음, gh 활성 계정 = 작업 전 계정 |

- 전체 검사는 준비 단계 5번에서만 돌린다. 릴리즈 단계에서 다시 돌리지 않는다.

# 장소

- armory 원격(깃, 깃허브, 원격, push, 올려) · 저장소 · 원격=https://github.com/hinyc/armory, 기준브랜치=main, 로컬=프로젝트 루트, push계정=hinyc · push·태그·릴리즈 때. 활성 계정에 push 권한이 없으면(403) push계정으로 바꿈 (push 계정 전환 명령) · 2026-12-24
- push 계정 전환(계정 변경, 깃에 올릴 때, push) · 명령 · 실행=`gh auth switch -u hinyc` → `git push` → `gh auth switch -u <원래 계정>`, 실행위치=프로젝트 루트, 대상=armory 원격, 복구=`gh auth switch -u <원래 계정>` · 저장소 소유자 계정으로 push할 때. 원래 계정은 전환 전에 `gh auth status`로 적어 둠. 릴리즈면 태그 push와 gh release create까지 하고 되돌림 · 2026-12-24
