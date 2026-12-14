# 감독 파일 설치 (지정·이어받기 때)

SKILL.md 2절 "감독 파일 설치"의 점검에서 설치·이전할 것이 나왔을 때만 읽는다. 지정(`designate.md` 3단계)과 이어받기(SKILL.md 3절 2단계)가 같은 단계를 쓴다.

없는 파일만 이 스킬의 `template/`에서 복사한다. 있으면 그대로 둔다 (프로젝트별 규칙을 지키기 위해). 이 "그대로 둔다"는 설치 때만이다. 설치 뒤 플러그인을 업데이트하면 war-room 템플릿 반영(`upgrade.py`, `war-room` 스킬 `references/upgrade.md`)이 `commander/commander.md`·`commander/roles/{po,pm,tpm}.md`의 `# 프로젝트별 규칙` 위쪽만 새 템플릿으로 바꾸고 프로젝트별 규칙은 보존한다. 나머지 감독 파일(`COMMAND.md`, `commander/DECISIONS.md`·`LESSONS.md`·`TALLY.md`)은 바꾸지 않는다 (예외: 아래 "장소 목록 이전"의 옛 경로 글자). 감독 템플릿을 고치면 war-room `templateVersion`도 올려야 이 반영에 실린다. 새 템플릿 파일은 다음 지정·이어받기 때 이 단계로 들어가고, 이미 있던 보드의 형식 차이는 이어서 "보드 맞추기"로 맞춘다.

| 템플릿 | 설치 위치 |
|---|---|
| `template/COMMAND.md` | `war-room/COMMAND.md` |
| `template/commander/commander.md` | `war-room/commander/commander.md` |
| `template/commander/DECISIONS.md` | `war-room/commander/DECISIONS.md` (감독 결정) |
| `template/commander/LESSONS.md` | `war-room/commander/LESSONS.md` (감독 교훈) |
| `template/commander/TALLY.md` | `war-room/commander/TALLY.md` (감독 지시 빈도) |
| `template/commander/roles/po.md`·`pm.md`·`tpm.md` | `war-room/commander/roles/` 같은 이름 |

- 예전 위치 이동: `war-room/roles/commander.md`가 있고 `war-room/commander/commander.md`가 없으면, 템플릿을 복사하지 않고 `mkdir -p war-room/commander && git mv war-room/roles/commander.md war-room/commander/commander.md`로 내용 그대로 옮긴다 (git이 추적하지 않는 파일이면 `mv`). 둘 다 있으면 옮기지 않고 둘 다 있다고 알린다. 옮겼으면 알림에 `예전 roles/commander.md를 commander/commander.md로 옮김`을 붙인다.
- 장소 목록 이전: 장소 목록은 감독 파일이 아니라 `war-room/PLACES.md`(`war-room` 스킬 템플릿)다. 설치 단계마다 `python3 <war-room 스킬>/scripts/upgrade.py places war-room`을 돌린다. `war-room/PLACES.md`가 없으면 만들고, 예전 판의 `war-room/commander/PLACES.md`가 있으면 그 줄을 합친 뒤 지우고, 이미 있던 감독 파일의 옛 경로 글자를 바꾼다 (합치는 규칙은 `war-room` 스킬 `references/upgrade.md` 4절 "장소 목록 이전"). 종료 코드 1은 옮길 것 없음이다. 옮겼으면 알림에 출력의 `PLACES.md:` 줄을 붙인다. 출력에 "새 형식으로 고칠 줄"이 있으면 pm에 `확인된 위치: <부르는 말> → <새 형식 위치> · <종류> · <쓰는 때> · 기존 줄`로 맡겨 고친다 (줄에 적힌 값만 쓰고 모르는 필수 키는 `미확인`. `war-room` 스킬 `references/upgrade.md` 4절 "장소 목록 옛 줄 고치기"). ✗가 나오면(종료 코드 3) 스크립트는 옛 파일을 지우지 않고 남긴다. 멈추고 출력(특히 "옮기지 못함" 줄)을 사용자에게 알려 그 줄을 손으로 `war-room/PLACES.md`에 옮긴 뒤 옛 파일을 지우게 한다.
- `war-room/commander/`는 매니저 배정 대상이 아니다. 매니저는 `war-room/roles/`만 본다.
