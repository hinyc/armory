#!/bin/bash
# 감독 지정·이어받기 점검 (읽기만 한다). 프로젝트 루트에서 `bash <이 스킬 폴더>/scripts/check-seat.sh`로 돌린다.
# 출력 한 줄은 `설치: …`(references/install.md를 따른다) 또는 `보드: …`(pm이 references/board-fit.md로 맞춘다)다. 출력이 없으면 둘 다 할 일이 없다.
# 보드가 없으면 보드 점검은 하지 않는다 (설치가 템플릿을 막 복사하는 보드는 맞출 것이 없다).
skill="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tpl="$skill/template/COMMAND.md"
board=war-room/COMMAND.md

for f in COMMAND.md commander/commander.md commander/DECISIONS.md commander/LESSONS.md commander/TALLY.md \
  commander/roles/po.md commander/roles/pm.md commander/roles/tpm.md PLACES.md; do
  test -e "war-room/$f" || echo "설치: 없음 war-room/$f"
done
test -e war-room/roles/commander.md && echo "설치: 예전 위치 war-room/roles/commander.md"
test -e war-room/commander/PLACES.md && echo "설치: 예전 장소 목록 war-room/commander/PLACES.md"

test -f "$board" || exit 0
d="$(diff <(grep -E '^(> |## )' "$board") <(grep -E '^(> |## )' "$tpl"))"
test -n "$d" && printf '보드: 머리말·절 제목이 템플릿과 다름 (빠진 절, 예전 결정·교훈 절 포함)\n%s\n' "$d"
awk -F ' · ' '/^## 지시/{s=1;next} /^## /{s=0} s && /^- / && !/^- 없음/ && NF!=6 {print "보드: 기준선 칸 없는 지시 줄 " $0}' "$board"
if grep -q '^- 상태: 맡음' "$board" && ! grep -q '^- 세션 ID:' "$board"; then echo "보드: 맡음인데 세션 ID 줄 없음"; fi
exit 0
