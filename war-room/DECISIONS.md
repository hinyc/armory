# 결정 로그

> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 지금 유효한 결정만 둔다. 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보만 haiku 에이전트로 내용을 비교한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 같은 주제로 이어진 항목은 하나로 합친다. 새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. `점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.

## 2026-12-04 · 한 롤만 쓰는 장소는 그 롤 파일 `# 장소`에 두고, 매니저·롤은 롤 `# 장소`를 먼저 보고 없을 때만 PLACES.md를 찾는다
- 결정: 위치 줄은 PLACES.md나 롤 파일 본문 `# 장소` 절(같은 줄 형식)에 둔다. 위에서부터 (가) 매니저·감독(po 포함)이 위임·지시에 직접 쓰는 줄 (나) 둘 이상 롤이 쓰거나 다른 줄이 가리키는 줄 (다) 맞는 롤이 없거나 애매 → PLACES, (라) 한 롤의 scope·하는 일에만 맞음 → 그 롤 파일. 다른 롤도 쓰게 되거나 롤을 끄거나 지우면 PLACES로 되돌린다. 쓰는 쪽은 PLACES와 같다(매니저, 감독 세션 pm). 기존 설치는 templateVersion 11 반영 뒤 매니저가 이전 표를 보여 사용자 확인을 받고 옮긴다 (upgrade.md 3절 4번). war-room/이 이미 있는데 다시 실행(설치 요청)하면 설치 대신 템플릿 버전을 비교해 낮으면 check 요약과 함께 묻고 승인하면 반영한다 (setup.md 재실행 절).
- 이유: 사용자 요청 "특정 룰만 사용하는 경로는 특정룰정보에 넣어두자. PLACES를 다시 찾지않도록", "war-room을 다시 실행하면 자동으로 템플릿 버전 비교해서 업데이트 가능하면 확인후 진행".
- 대체한 항목: 2026-12-03 · 장소 목록 PLACES.md는 war-room/에 두고…의 "PLACES.md 한 곳에 둔다" 부분
- 정한 사람: 사용자 (롤 파일에 두기·찾는 순서·기존 이전·재실행 비교), 매니저·skill-author (기준 (가)~(라)·절 위치·이전 절차·알림 조건)
- 근거: skills/war-room/{SKILL.md,template/PLACES.md,template/config.json,references/{setup,upgrade,delegation,state-docs,role-template,multi-session,work-session}.md,scripts/upgrade.py}, skills/war-room-commander/{SKILL.md,template/commander/**}, README.md

## 2026-12-04 · war-room 템플릿 10 → 11 반영
- 결정: config templateVersion 11. PLACES.md 규칙 부분(`---` 위)을 새 템플릿으로 통째로 바꿈(사용자 수정 없이 옛 템플릿 문구였음). PLACES 두 줄(armory 원격, push 계정 전환)을 roles/release.md `# 장소`로 옮김. manager·evaluator 템플릿 부분은 같아 바뀐 것 없음, 옮긴 사용자 문장 0개. apply는 war-room/ 미커밋 변경(STATUS)으로 멈춰 매니저가 같은 내용을 손으로 반영
- 이전 판: 2026-12-04 · war-room 템플릿 5 → 9 → 10 반영
- 정한 사람: 사용자 (반영·두 줄 모두 release로)

## 2026-12-04 · evaluator는 완료 관문이 아니라 일이 꼬이거나 길어질 때만 haiku로 띄우는 가벼운 중간 점검이다
- 결정: war-room 기본 롤은 manager + evaluator다. 완료 판정은 모든 등급에서 매니저가 명령 결과(테스트·린트·validate·grep)로 한다. 중·상은 구현 롤이 보고에 `테스트: <기능> → <테스트 파일:이름>`을 적고 매니저가 그 테스트가 있고 통과하는지 명령으로 본다. 바뀐 동작을 덮는 테스트가 없으면 실패다 (스킬·롤 문서는 `테스트: 해당 없음`). evaluator(armory:evaluator, 롤 파일 model과 무관하게 haiku)는 의도 확인만 하는 중간 점검으로, (a) 기능 점검 실패로 재시도할 때 (b) 보고의 모호했던 것을 매니저가 요청 원문·DECISIONS로 정할 수 없을 때 (d) 사용자가 요청할 때만 한 일에 최대 1번 띄운다. 하 등급은 (d)만. 프롬프트에는 diff 본문 없이 `git diff --stat`만 넣고, evaluator는 diff 300줄·파일 5개·도구 10번을 넘으면 읽지 않고 `❓`로 돌려준다(이때는 1번으로 세지 않고 범위를 좁혀 다시 띄운다). Bash는 허용 명령 목록만. 답은 `✅ 이대로 계속 | ✗ 다름 | ❓ 확인 필요` 한 줄이다. 등급: 하=명령 검사, 중=명령+테스트 유무+기준선, 상=중+실행 전 사람 승인. 오래 걸리는 명령과 프로젝트 규칙이 지정한 명령도 매니저가 시도마다 한 번 돌리고, 구현 롤 보고의 출력은 근거로 쓰지 않는다. evaluator는 DECISIONS·LESSONS·git 히스토리를 읽지 않는다. 점검할 결정은 evaluator가 보지 않고 매니저가 보고 때 요청 원문·DECISIONS와 대조하며, 판단이 필요하면 사용자에게 묻는다. 문서는 SKILL.md가 등급 표와 색인을 담아 하 등급을 혼자 끝낼 수 있게 하고, 세부는 references(grade·verify·retry·eval-edge·evaluation)로 나눈다. 이미 검증·커밋된 변경의 버전 올림·릴리즈뿐인 정형 릴리즈는 기준 검토·평가 없이 릴리즈 롤 하나가 하고 매니저가 명령으로 확인한다 (verify.md 5절). 정형이 아닌 릴리즈는 중과 같은 검증을 거친다. 평가 띠 mod(hooks/eval-band, 전용 타입)는 없앴다. 감독도 evaluator를 매니저와 같은 (a)(b)(d) 때만 한 일에 1번 띄운다 (감독 (a)는 기준 ✗로 2번째 지시를 보내기 전만) (호출 문구는 "의도 확인해줘"·"중간 점검해줘" 둘 다). 공유 약속 일치·통합 검증 대조는 tpm이 명령으로 확인하고, 보안·권한·머지 관문은 실행 전 사람 승인으로 다룬다. 보드 절 이름 `## 대기 중인 교차 판정`은 감독 띠가 읽어 그대로 둔다.
- 이유: 사용자 요청. evaluator가 무거워 토큰·시간을 많이 쓰고 작은 일에도 돌았다. 기능 이상은 unit·e2e 테스트로 대신하고, 매번 돌리는 대신 "잘 안 되고 오래 걸릴 때 지금 하는 게 의도와 다른 건 아닌지" 중간에 확인한다. 중간 점검은 진행 파일을 쓰지 않아 띠가 뜰 일이 없고, 감독 쪽도 매번 띄우는 판정은 같은 비효율이다. 오래 걸리는 명령은 구현 측 출력을 근거로 쓰지 않으려고 구현 롤 대신 매니저가 돌린다. 2026-12-04 사용자가 "너무 자주 쓰고 시간·토큰이 많다"며 줄이고 묶는 안을 골랐다: 2주 174건·호출당 평균 106k 토큰·184초였고, (c) 절반쯤·범위 밖 수정 조건과 diff 전체 전달이 주원인이었다. 판단 범위가 한 줄 의도 확인으로 좁아져 haiku로 충분하다고 봤다 (예전 sonnet 결정은 haiku가 기준 판정에서 오판했던 때다). upgrade가 롤 파일 model을 보존하므로 기존 설치도 싸지도록 롤 파일 model 대신 haiku로 띄운다. 문서를 나눈 것은 매니저가 일마다 읽는 문서와 에이전트 수가 비용의 대부분이었기 때문이다 (사용자가 추천안 승인). 대신 명령으로 못 잡는 문제와 릴리즈 노트는 따로 보는 눈이 없어진다.
- 대체한 항목: 2026-12-03 · evaluator는 완료 관문이 아니라 일이 꼬이거나 길어질 때 띄우는 중간 점검이다(조건 (c)·범위 밖 수정·model sonnet·evaluator 결정 점검 부분); 2026-11-09 · 평가 롤(evaluator)을 기본 롤로 추가; 2026-11-11 · 다섯 갈래 평가는 상 등급만, 중은 haiku 기준별 판정; 2026-11-12 · 소스 전체 검토 수정 (기준 검토·스냅숏 부분); 2026-11-13 · 평가 롤을 가볍게: 평가 계획 ① 없앰, 상 평가는 시도마다 한 번, 기본 haiku; 2026-11-13 · 평가 롤 model 기본값은 sonnet으로 되돌림; 2026-11-18 · 매니저 문서를 등급별로 나누고 명령으로 되는 확인은 매니저가 함; 2026-11-18 · 평가 문서 분리, 히스토리 grep, 오래 걸리는 명령은 해시 대조; 2026-12-03 · eval-band를 지우고, 감독 교차 판정도 중간 점검 (a)~(d)로 줄인다 (감독 교차 판정을 공유 약속·보안·통합 검증·머지 관문 때 evaluator로 하던 규칙, eval-band)
- 정한 사람: 사용자 (재정의·문서 구성 추천안·2026-12-04 줄이고 묶기), 매니저·skill-author (세부)
- 근거: skills/war-room/SKILL.md 배정 6번·등급 표, references/{verify,evaluation,grade,retry,eval-edge,multi-session}.md, war-room-commander SKILL.md, agents/evaluator.md, template/roles/evaluator.md, template/commander/{commander.md,roles/tpm.md,roles/pm.md} (templateVersion 9). validate·test 152 통과. 2026-12-04 판: verify·evaluation·retry·judgment·multi-session·eval-edge·grade.md, agents/evaluator.md, template/roles/evaluator.md (템플릿 판 10에 반영 예정)

## 2026-12-03 · 상태 문서(DECISIONS·LESSONS·PLACES·STATUS)의 중복·겹침은 1차 제목 비교 → 후보만 2차 haiku 내용 비교로 확인한다
- 결정: 네 문서 모두 같은 항목·겹치는 항목을 제목·이름만으로 정하지 않는다. 공통 절차는 state-docs.md 6절이다. 1차는 쓰는 쪽이 에이전트 없이 제목·이름·주제어로 후보 쌍만 고른다(애매하면 후보). 2차는 후보가 하나 이상일 때만 `general-purpose`·`model: haiku` 에이전트 1개에 그 작업의 후보 쌍 전부(문서가 여럿이어도 한 번에, `[문서]` 표시)를 넘겨 내용 앞부분만 읽고 쌍마다 한 줄로 판정받는다. 모름이면 지우거나 합치지 않고 사용자에게 묻는다. 판정값: DECISIONS `같음(합침)|겹침(새 항목에 전체 쓰고 옛 항목 지움)|맞섬(옛 항목 지움)|다름|모름`, LESSONS·STATUS·PLACES `같음|다름|모름` (PLACES는 `최신:` 칸 추가, 최신 판단은 버전 숫자 → 확인한 날 → haiku `최신:` → 모름이면 묻기, `<날짜>까지 비교용` 줄은 후보 제외). LESSONS는 같음이어도 새 항목을 적고 반영을 제안한다(횟수가 정리·롤 후보 지표라서). STATUS는 다음 할 일·막힌 것·롤 후보·점검할 결정에 줄을 더할 때만 확인한다(진행 중 줄 제외). 감독 세션은 pm이 1차만 하고 `같은 항목 후보:`를 넘기면 감독이 haiku를 띄워 `같은 항목 판정:`을 돌려준다. 프로젝트에 복사되는 템플릿 머리말과 templateVersion은 바꾸지 않는다. haiku 1개가 받는 후보 쌍은 10쌍까지, 넘으면 10쌍씩 나눠 띄운다 (2026-12-04). 템플릿 머리말(DECISIONS·commander DECISIONS·PLACES·LESSONS)도 이 방식으로 바꿔 templateVersion 10에 넣었다. upgrade.py는 DECISIONS 옛 머리말을 판마다 모아 글자 비교로 바꾸고, PLACES·LESSONS 머리말은 새 설치에만 들어간다.
- 이유: 실사용에서 PLACES가 이름만 보고 중복·최신을 판단해 어긋났다. 사용자 "1차 타이틀로 비교해서 유사성이 보이면 내용도 보고 결정, 내용 비교는 haiku로 적은 토큰으로", 이어서 "DECISIONS·LESSONS·PLACES·STATUS 모두 동일하게". 규칙을 state-docs.md에 두면 플러그인 업데이트만으로 적용된다.
- 대체한 항목: 2026-12-03 · 장소 목록의 같은 대상은 1차 이름 비교 → 후보만 2차 haiku 내용 비교로 판단한다 (같은 날, 이 항목으로 합침); 2026-12-03 · 장소 목록 PLACES.md…의 같은 대상 정의 부분. DECISIONS 2026-12-03 "DECISIONS는 지금 유효한 결정만…"의 처리 방식은 유지하고 검색 방식만 이 항목을 따른다.
- 정한 사람: 사용자(2단계·haiku·네 문서), 매니저·skill-author(후보 기준·판정값 매핑·모름 처리·감독 분담·템플릿 유지)
- 되돌리는 법: state-docs.md 1~4·6절, SKILL.md 배정 7번, role-split.md·judgment.md 포인터, commander SKILL.md·commander.md·pm.md, README 116~119행을 이전 문구로
- 영향: skills/war-room/{SKILL.md,references/{state-docs,role-split,judgment}.md}, skills/war-room-commander/{SKILL.md,template/commander/{commander.md,roles/pm.md}}, README.md

## 2026-12-04 · war-room 템플릿 5 → 9 → 10 반영
- 결정: upgrade.py apply로 war-room/ 템플릿을 5에서 9로 올렸다. 바뀐 파일은 roles/evaluator.md(템플릿 부분 교체, 옛 템플릿 문장 23줄 버림)와 config.json(templateVersion). 옮긴 사용자 문장 0줄. manager.md·PLACES.md·STATUS.md·DECISIONS 머리말은 이미 새 내용이라 그대로. 2026-12-04 판 10 반영: roles/evaluator.md 템플릿 부분 교체(옛 문장 6줄 버림, `model: sonnet` 줄은 보존되나 실행은 haiku), DECISIONS 머리말 3행 교체, config templateVersion 10.
- 정한 사람: 사용자

## 2026-12-03 · DECISIONS는 지금 유효한 결정만 두고 뒤집힌 항목은 지운다
- 결정: DECISIONS.md는 지금 유효한 결정만 둔다. 새 결정을 쓰기 전에 같은 파일에서 주제어로 검색해 겹치거나 맞서는 항목을 찾는다. 전부 뒤집힌 항목은 지운다. 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 쓰고 옛 항목을 지운다. 같은 주제로 이어진 항목은 하나로 합치고 날짜는 가장 최근 날짜로 한다. 새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 제목` 한 줄로 적고, 옛 내용은 `git log -p -- <파일>`로 찾는다. 남은 항목이 지운 항목을 가리키면 그 문장도 고친다. 예외: `## 점검할 결정`(STATUS·COMMAND, 감독은 결정 ID)에 걸린 항목은 점검이 끝날 때까지 지우지 않는다. 지우고 합친 뒤에도 300줄을 넘으면 지난달 이전 항목을 archive로 옮긴다. 이 저장소 DECISIONS는 이 규칙으로 한 번 정리했다 (뒤집힌 항목 삭제, 같은 주제 연쇄 합침).
- 이유: 사용자 — 불필요한 기록을 계속 확인하지 않게 하려고. 지난 기록은 git log로 찾는다.
- 정한 사람: 사용자
- 영향: skills/war-room/references/state-docs.md 2절, skills/war-room/references/upgrade.md·scripts/upgrade.py·scripts/test_upgrade.py (apply가 3행이 옛 템플릿 문구와 글자 그대로 같을 때만 그 줄을 새 문구로 바꾼다. 줄 끝 CRLF·LF 유지, 다르면 그대로 두고 알린다), skills/war-room/template/DECISIONS.md, skills/war-room-commander/template/commander/DECISIONS.md·roles/pm.md, README.md, war-room/DECISIONS.md (templateVersion은 9 그대로)

## 2026-12-03 · 감독 지정은 목표·위임을 묻고, 목표가 없으면 취소하며, 새로 만들면 진행 기록을 늘 보관하고 비운다
- 결정: 지정 때 목표·위임을 자동으로 채우지 않고 사용자에게 한 번에 묻는다. "자동/알아서"를 명시하면 요청·대화에 있는 내용으로 목표만 요약해 정하고 (정리할 내용이 없으면 추측하지 않고 직접 쓰라고 묻고, 그래도 없으면 취소), 위임은 항목으로 풀어 늘 확인한다. 위임 답이 없으면 `위임 안 됨: 전부 (확인함)`으로 둔다. 새 지정(빈 자리 지정·새로 만들기)은 목표가 필수다. 목표가 없으면(답 없음·"없음"·지난 목표 `없음`일 때 "그대로") 감독 생성을 취소하고 아무것도 쓰지 않는다. 빈 자리의 "감독 이어받기"는 새 지정으로 본다. 자리가 있으면 이어받기와 새로 만들기 중 고르게 하고, 이미 담당인 세션이 다시 지정·이어받기를 요청하면 알리고 끝낸다. 새로 만들기에서 사용자가 고르는 항목은 목표·위임뿐이다. 빈 자리 지정과 새로 만들기 모두 남은 진행 기록(작업 세션·지시·교차 판정·다시 시작하면 할 일·사람 확인 대기·점검할 결정·머지 관문 메모)과 옛 목표를 `war-room/commander/archive/`로 옮기고 비운다. 머지 관문 칸은 옮길 것이 없어도 `[ ]`로 되돌린다. 넘김·이어받기는 목표 필수가 아니고, 지금 목표·위임을 보여주고 그대로 둘지 묻는다. war-room 설치는 제안·자동 방식을 고른다 (기본은 제안).
- 이유: 처음부터 자동으로 채우면 사용자가 뜻하지 않은 목표가 굳고, 다른 목적의 감독을 새로 세우고 싶을 수 있다. 목표 없이 감독을 만들지 않고 옛 목표를 보관하는 것은 사용자 요청이다. 해제가 진행 기록을 남겨 빈 자리 지정이 옛 기록을 잇던 구멍은 사용자가 보관 후 비움으로 정했다. 새 감독 보드에는 새 감독이 진행한 기록만 담겨야 한다 (사용자). 버린 대안: 넘김이면 목표·위임 질문을 건너뜀 (묻기 규칙과 모순).
- 대체한 항목: 2026-12-03 · 감독을 새로 만들 때 목표는 필수이고, 빈 자리 지정도 진행 기록을 보관하고 비운다; 2026-12-03 · 감독 새로 만들기 때 진행 기록은 고르지 않고 늘 비운다; 2026-12-03 · 감독 지정은 목표·위임을 묻고, 자리가 있으면 이어받기/새로 만들기를 고른다
- 정한 사람: 사용자
- 영향: skills/war-room-commander/SKILL.md 2절·새로 만들기, skills/war-room/references/setup.md, README.md (템플릿은 그대로, templateVersion 유지)

## 2026-12-03 · archive는 감독·매니저 폴더를 나눠 30일·폴더마다 100KB까지만 둔다
- 결정: 감독 archive는 `war-room/commander/archive/`(담당 pm), 매니저 archive는 `war-room/archive/`(담당 매니저)로 나눠 폴더마다 따로 적용한다. 문서 갱신 때마다 항목 첫 날짜가 30일 넘은 항목을 지우고, 폴더 합계가 102,400바이트(`wc -c`)를 넘으면 오래된 항목부터 지운다 (항목 단위). 커밋 안 된 archive 파일은 다음으로 미루고 이미 있는 파일도 묻지 않고 적용한다. 옛 위치 `war-room/archive/COMMAND-*.md`는 pm이 보관 점검 때 옮기고, 옮기기 전까지 매니저 폴더 상한 계산에서 뺀다. DECISIONS를 archive로 옮길 때 아직 지키는 규칙의 이유는 LESSONS.md에 한 줄 남긴다. 더 지난 기록은 `git log -p -- war-room/archive/ war-room/commander/archive/`로 찾는다.
- 이유: archive는 자주 보는 곳이 아니고 과거는 커밋 기록으로 충분하다 (사용자). 크기 단위는 토큰 대신 바로 잴 수 있는 바이트로 사용자가 골랐고 값은 200KB에서 100KB로 줄였다. 담당이 섞인 폴더는 상대 파일 때문에 줄이지 못하는 경우가 생겨 폴더를 나눴다.
- 대체한 항목: 2026-12-03 · archive는 30일·폴더마다 200KB까지만 두고, 평가는 archive를 보지 않는다; 2026-12-03 · 감독·매니저 archive를 나눠 폴더마다 100KB, 장소 목록은 버전마다 최신·직전 줄만 (장소 목록 부분은 아래 PLACES 항목)
- 정한 사람: 사용자 (기한·분리·100KB), 매니저 (폴더마다 적용, 미커밋 파일 미룸, 기존 파일도 묻지 않고 적용, 옛 COMMAND 파일 이전 시점·과도기 계산), skill-author (같은 이름 파일은 이어 붙이기)
- 영향: skills/war-room/references/{state-docs,role-split}.md, skills/war-room/SKILL.md, skills/war-room-commander/SKILL.md, skills/war-room-commander/template/commander/roles/pm.md

## 2026-12-04 · STATUS는 지금 상태만 담고 끝난 일은 지운다 (커밋·push·릴리즈 기록도 적지 않는다)

- 결정: STATUS.md에서 `## 최근 완료` 절과 크기 상한(10KB)을 없앤다. 일이 끝나면 진행 중 줄을 지우고 완료 기록을 남기지 않는다. 다음 할 일·막힌 것·점검할 결정·롤 후보도 처리되면 지우고, 다시 문제가 되면 새로 적는다. 지난 기록은 git log와 archive에서 찾는다. 하 등급 직접 처리의 등급·파일 수는 사용자 보고에 적는다. 기존 프로젝트의 옛 최근 완료 항목은 템플릿 반영 때 달별 `war-room/archive/STATUS-YYYY-MM.md`로 옮긴다(날짜 없으면 처리한 달). 템플릿 9에 실었다. 커밋·push·태그·릴리즈 결과(해시·URL·"릴리즈됨")는 STATUS 어느 절에도 적지 않고, 그 기록이나 진행 줄 삭제만 하려고 따로 커밋하지 않는다 (예외: 릴리즈 실패는 실제 결과로 고친다) (2026-12-04).
- 이유: STATUS의 목적은 지금 상태(진행도·문제·막힌 이유·하는 일)를 파악하는 것이다 (사용자). git·GitHub가 이미 히스토리라 커밋·push 기록은 중복이다 (사용자, 2026-12-04). 이 레포 release.md의 "릴리즈 결과는 매니저가 적는다" 문장 때문에 `docs: vX 릴리즈 완료 기록` 커밋이 반복됐다.
- 대체한 항목: 2026-11-10 · STATUS 최근 완료 보관 기준을 10KB로
- 정한 사람: 사용자 (완료 지움·기록은 archive·git log), 매니저 (나머지 절 유지, 상한 없앰, 보고에 기록, 옛 절 달별 이전), skill-author (날짜 없는 항목은 처리한 달)
- 영향: skills/war-room/references/state-docs.md(1절·5절 6번)·verify.md(5절)·grade.md·judgment.md·upgrade.md, skills/war-room/SKILL.md, skills/war-room/template/STATUS.md, war-room/STATUS.md(최근 완료 17줄을 archive/STATUS-2026-11·12.md로 옮김), war-room/roles/release.md

## 2026-12-03 · 장소 목록 PLACES.md는 war-room/에 두고 사용자 템플릿(운영·정리 규칙·키=값 형식)을 규칙 원본으로 쓴다
- 결정: 반복해 쓰는 위치(파일·폴더 경로, 깃 저장소·이슈, 지라, URL, 명령 위치)를 war-room/PLACES.md에 둔다 (한 롤만 쓰는 위치는 2026-12-04 결정대로 그 롤 파일 `# 장소`). 감독 없이도 쓴다. 쓰는 쪽은 작업 세션 매니저, 감독 세션 pm이고, 롤 에이전트·po·tpm은 읽기만 한다. 연결 워크트리 작업 세션은 쓰지 않고 새 위치를 보고에 적는다. 롤 보고의 새 위치는 근거 한 줄과 함께 적는다. 비밀(토큰·비밀번호·인증 정보)은 적지 않는다. 감독 세션이 위치가 빠진 요청을 받으면 po가 grep으로 찾고, 없거나 여러 개면 감독이 사용자에게 묻고, 찾은 위치는 `[감독 지시]`에 넣어 넘긴다. tpm은 로컬 경로만 낡았는지 확인한다. 못 찾은 표현은 위치를 묻는다. 규칙 원본은 skills/war-room/template/PLACES.md(사용자가 준 템플릿: 운영 규칙·정리 규칙·줄 형식·종류별 위치 규격)다. 사용자가 확인한 값만 적고 모르는 필수 키는 `미확인`, 도구로 상태가 확인되면 쓰는 쪽이 지우고 한 줄 알림(확인 못 하는 판단은 묻기), 한 대상은 한 줄·최신만(비교용은 `<날짜>까지 비교용`), 위치는 종류별 `키=값`, 찾기는 `grep -n '^- .*<표현>'`, 보고 줄은 `장소 목록: <부르는 말> 추가|고침|지움(이유)`. 템플릿 판 5에서 추가했고 6에서 머리말 교체를 더했다. upgrade.py check·apply와 `places` 하위 명령이 옛 war-room/commander/PLACES.md를 합쳐 옮긴다 (첫 칸 이름으로 구분, 내용이 다르면 확인한 날이 늦은 줄, 같거나 없으면 war-room 쪽). 옮기지 못한 의미 있는 줄이 있으면 옛 파일을 지우지 않고 ✗·종료 3으로 끝낸다 (다른 반영은 진행). HTML 주석은 세지 않는다. upgrade.py는 기존 PLACES.md 머리말이 옛 템플릿 문구 그대로일 때만 새 규칙으로 바꾸고 (template-history/places.txt), 데이터 줄은 자동 변환하지 않고 "새 형식으로 고칠 줄"로 알린다. templateVersion은 올리지 않는다 (미릴리즈 9에 함께 실림). 2026-12-04 사용자 승인으로 정리: PLACES 기본 규칙은 PLACES.md `## 정리 규칙`이 원본이고 state-docs.md 4절은 원본에 없는 1차 후보 기준·판정값·최신 판단 순서만 둔다(pm.md는 두 곳을 가리킴). tpm은 `저장소=` 붙은 줄을 `test -e` 확인에서 뺀다. 롤 보고 장소 줄은 새로 적거나 고칠 값만 사용자 확인, 도구로 낡음이 확인된 줄은 매니저가 지우고 알린다(delegation.md).
- 이유: 감독이 없는 프로젝트에서도 같은 위치를 매번 묻거나 추측하지 않게 하려고 war-room/에 두었다 (사용자). 규칙 원본을 사용자가 준 템플릿으로 바꿨다 (사용자 요청 "이걸 PLACES 템플릿 및 규칙으로 쓰게 수정해"). 1차 구현이 `- ` 아닌 줄을 옮기지 않고 옛 파일을 지워 데이터 손실이 판정에서 드러나 삭제 조건을 막았다.
- 대체한 항목: 2026-11-20 · 감독 장소 목록 PLACES.md를 감독 전용으로 둠; 2026-11-20 · 장소 목록 PLACES.md를 war-room/에 두고 감독 없이도 씀; 2026-11-20 · PLACES.md는 묻지 않고 확인된 위치를 등록 권한자가 판단해 자동 등록; 2026-12-03 · 감독·매니저 archive를 나눠 폴더마다 100KB, 장소 목록은 버전마다 최신·직전 줄만 (장소 목록 부분); 2026-12-03 · 장소 목록 규칙 원본을 사용자 템플릿(PLACES.md 운영·정리 규칙·키=값 형식)으로 바꾼다
- 정한 사람: 사용자 (감독 없이도 사용·매니저도 추가, 규칙 원본을 사용자 템플릿으로), 파일 위치·판 올림·합치기 규칙·실패 시 유지·머리말 교체는 매니저·skill-author 판단
- 되돌리는 법: 문서 문구(war-room SKILL.md·references/{delegation,multi-session,work-session,state-docs,upgrade,setup}.md, commander SKILL.md·commander.md·po·pm·tpm.md, template/PLACES.md, COMMAND.md, README)를 이전 문구로, upgrade.py의 places 관련 함수·하위 명령·PLACES_HEAD_KEYS·places_head_swaps, build.py places 항목, places.txt 삭제, templateVersion을 4로
- 근거: template/PLACES.md, SKILL.md 배정 5·7번, references/{delegation,state-docs,multi-session,work-session,setup,upgrade}.md, war-room-commander SKILL.md·template/**, README, scripts/upgrade.py, template-history/build.py. 평가 통과(✗ 0, ⚠ 3), validate 통과
- 영향: skills/war-room/{SKILL.md,template/{PLACES.md,config.json},scripts/upgrade.py,references/*}, skills/war-room-commander/**, README.md

## 2026-11-23 · 보드 사람 확인 대기와 감독 띠는 사용자 답이 없어 멈춘 일만 보인다
- 결정: `## 사람 확인 대기`는 사용자 답 없이 진행이 멈춘 일만 `멈춘 일 · 사용자에게 물은 것 · 관련 지시 ID`로 짧게(명령 없이) 적고, 답을 받으면 지운다("지금은 안 함"도 답). 나중에 받을 머지·배포 승인은 `## 머지 관문`(6번 줄에 함께, 체크 줄 추가 없음), 조건부 절차·명령은 `## 다시 시작하면 할 일`(조건이 될 때까지 보존), 진행 결과는 `## 지시`의 그 지시 상태와 보고. 옛 헤더 보드는 보드 맞추기·이어받기 때 pm이 줄을 먼저 옮긴 뒤 헤더를 바꾼다. 감독 띠는 `  ⏸ <멈춘 일> ← <물은 것>` 최대 3줄과 `  … 외 n개`, 2줄은 `답 대기 n`, 옛 헤더 보드는 `  ? <첫 칸>`으로 읽는다. templateVersion 8
- 대체한 항목: 2026-11-20 · 감독이 답을 기다리는 질문은 보드 사람 확인 대기에 적고 감독 띠에 줄로 보인다
- 이유: 사용자 "진행 결과를 보여주는것도잇어 내의도는 사용자의 결정이 필요한 항목이있는데 하지않아 멈춘작업들을 보여달란소리였다"
- 정한 사람: 사용자(의도), 갈 곳 나누기·헤더 판별·옛 보드 옮기기·배포 승인 자리는 매니저 판단(검증 통과)
- 되돌리는 법: hooks/commander-band board.ts waiting·헤더 판별, band.tsx waitingLines, types WaitingItem을 questions로, commander SKILL.md·commander.md·pm.md·tpm.md·COMMAND.md·README 문구 되돌림, templateVersion 7

## 2026-11-20 · 감독 템플릿도 war-room 템플릿 반영에 포함 (templateVersion 6)
- 결정: `skills/war-room-commander/template/commander/**`를 바꾸면 war-room templateVersion(skills/war-room/template/config.json)을 1 올린다(이번 5 → 6). `upgrade.py`는 `war-room/commander/`가 있을 때만 commander.md·roles/{po,pm,tpm}.md의 `# 프로젝트별 규칙` 위쪽을 manager.md 방식으로 바꾼다(사용자 문장은 그 절로 옮김, 옛 템플릿 문장은 template-history/{commander,po,pm,tpm}.txt로 가려 버림). 디렉터리가 없으면 건너뛰고, 개별 파일이 없으면 만들지 않고 "없음, 건너뜀". 기존 감독 파일에 MARK가 없으면 끝에 빈 절이 있다고 보고 처리(manager·evaluator는 그대로 멈춤). frontmatter `model`은 evaluator처럼 프로젝트 값을 지킨다. 그 밖의 머리말 사용자 줄은 템플릿 값이 되며 check·apply 출력에 `머리말 줄 n개 버림(키)`로 표시(옛 템플릿 줄·보존 model 줄은 안 셈). COMMAND.md·commander/DECISIONS·LESSONS·TALLY는 다루지 않는다 (DECISIONS 머리말은 매니저가 수동 반영, upgrade.md). po·pm·tpm 템플릿 끝에 `# 프로젝트별 규칙` 절 추가
- 이유: v0.16.0 commander.md 변경이 이미 감독 자리를 만든 프로젝트에 갈 길이 없었다 (감독 템플릿에 버전·반영 경로가 없음)
- 정한 사람: 사용자 (추천안 "나", "2도진행해"), MARK 없을 때 처리·model 보존·머리말 버림 표시는 매니저 판단(평가·검증 통과)
- 되돌리는 법: upgrade.py의 COMMANDER_TEMPLATE·COMMANDER_FILES와 감독 처리, frontmatter_lines·dropped_frontmatter·dropped_note, build.py FILES 경로 목록, template-history 4개 txt, upgrade.md 3행·4절·5절, templateVersion 6 → 5

## 2026-11-20 · war-room 템플릿을 5판까지 반영함 (1 → 3, 4 → 5)
- 결정: 이 저장소 roles/manager.md·evaluator.md의 템플릿 부분을 3판으로 바꾸고 config에 templateVersion 3을 넣었다. manager.md의 사용자 문장 3줄은 프로젝트별 규칙으로 옮기고, 문서를 맡기기 전에 갱신하라는 1줄은 버린다. release 롤은 준비(커밋 없음)와 승인 뒤 릴리즈 두 단계로 일한다. 이어 `upgrade.py apply`로 templateVersion을 4 → 5로 올렸다 (롤 문서 옮김·버림 0줄, PLACES.md는 이미 있어 그대로).
- 이유: v0.15.0에서 템플릿이 5(PLACES.md 추가)가 됐는데 이 저장소는 4에 머물러 있었다.
- 대체한 항목: 2026-11-18 · war-room 템플릿 1 → 3 반영; 2026-11-20 · war-room 템플릿 4 → 5 반영
- 정한 사람: 사용자
- 되돌리는 법: config.json templateVersion을 4로, 3판 반영은 그 커밋의 war-room/roles 변경을 되돌림

## 2026-11-20 · 감독 세션을 세션 ID로 가리고 감독 띠·지침은 담당 세션에만
- 결정: COMMAND.md `## 감독 자리`에 `- 세션 ID:` 줄을 두고, 지정·이어받기 때 그 세션이 Bash `echo "$CLAUDE_CODE_SESSION_ID"`로 적는다(해제·대기·비어 있음은 `없음`, 서브에이전트는 쓰지 않음). mod는 `$.session.id()`와 비교해 켜짐·맡음·id 일치·메인 세션일 때만 (1) 입력창 위 감독 띠(hooks/commander-band, 2초 폴링, 담당·작업 세션·지시 진행·보고 옴·막힘, 2줄째 판정 대기·점검할 결정·사람 확인·머지 관문·갱신)를 그리고 (2) commanderText를 prompt.compose가 아니라 prompt.submit context로 세션 id마다 한 번 보낸다. 모델의 담당 자기 확인도 "대화에 남은 담당 표시"가 아니라 id 비교로 한다. 옛 보드(id 줄 없음)는 띠·지침 없이 두고 담당 여부를 묻는다. 지금 감독이 다른 세션에 넘기면 1단계 예외로 `이어받기 대기`·id 없음을 적는다(이력은 지정 줄, 마지막 칸 `넘김: <이전 표시>`). 감독이 아닌 제출에서는 이 세션이 보낸 표시를 지운다: 메인 세션·슬래시 명령 아닌 제출에서 이 세션이 담당 감독이 아니면(해제·이어받기 대기·비어 있음·다른 id·id 줄 없음·commander 또는 war-room 꺼짐) `commanderSent`가 이 세션 id일 때 `''`로 지운다(`ifVersion`). 보드 없음·읽기 실패·상태를 못 읽음이면 지우지 않는다. commanderText는 절대 경로를 빼고 `war-room/COMMAND.md`로, 구현은 작업 세션(없으면 sonnet 작업 에이전트)·분석 등은 po·pm·tpm이라고 적는다(398바이트)
- 이유: 같은 폴더의 작업 세션·/clear 뒤 세션까지 감독 지침이 붙고, 감독인지 화면에서 알 수 없었다. compose 섹션은 세션 도중 반영되지 않아 지정 직후 켜지려면 submit context여야 한다. 해제 뒤 같은 세션을 다시 지정하면 전체 지침 없이 알림만 받았고, 지침에 절대 경로가 들어가 실제 경로에서 400바이트를 넘었다(410). 평가 흐름 가상테스트 ⑥에서 넘김 경로가 없는 것이 드러나 보완했다
- 대체한 항목: 2026-11-20 · 감독이 아닌 제출에서 이 세션의 보낸 표시를 지움
- 정한 사람: 사용자 (감독 전용 표시·담당 세션에만, "최선으로 진행", 보낸 표시 지우기는 "경미한 문제 남겨두지마"), env 세션 id·submit 전달·띠 내용·옛 보드 처리·넘김 예외는 매니저·mod-dev·skill-author 판단, 보낸 표시를 지우는 조건·지우지 않는 경우·문구는 매니저·mod-dev 판단. Edit/Write 가드는 만들지 않음(오차단 위험, 범위 밖)
- 되돌리는 법: hooks/commander-band/ 삭제와 hooks/register.ts 등록 제거, hooks/war-room-guard/commander.ts 삭제·register.ts의 commanderContext 제거·compose에 commanderText 복원(보낸 표시 지우기는 commander.ts clearOwnMark·seatReadable와 findWarRoom 분기, 테스트 12개), find.ts의 Seat·parseSeat·isCommanderSession·readCommandBoard 제거, types 두 키, 테스트, war-room-commander SKILL.md·template COMMAND.md·commander.md·war-room SKILL.md 48행·README 문장 되돌리기
- 영향: hooks/{register.ts,commander-band/**,war-room-guard/{find,commander,register}.ts,war-room-guard/*.test.ts}, types/index.d.ts, skills/war-room-commander/{SKILL.md,template/COMMAND.md,template/commander/commander.md}, skills/war-room/SKILL.md, README.md
- 확인 안 됨: 실제 세션에서 띠 표시, `$.session.id()` = echo 값, /clear·resume·compact 뒤 id 변화

## 2026-11-20 · 담당 롤 없는 일은 임시 작업 에이전트(sonnet, 동시 4개)에, 감독 세션은 입력마다 알림
- 결정: 맞는 롤이 없으면 매니저는 하 등급이라도 직접 하지 않고 임시 작업 에이전트(`general-purpose`, `model: sonnet`, 롤 정의 없음)에 맡긴다. 세션마다 동시 4개까지, 다 돌면 하나가 끝날 때까지 기다린다. 예외는 매니저만 쓰는 파일(STATUS 정리·승인된 교훈)뿐이고, 읽기 전용 조사는 Explore 그대로, 담당 롤이 있는 하 등급 직접 처리 예외 (b)는 유지. 감독 세션은 보드에 맞는 작업 세션이 있으면 `[감독 지시]`로 넘기고 없을 때만 임시 작업 에이전트에 맡긴다(감독 배정 줄 `→ 감독: <작업 세션|작업 에이전트|po|pm|tpm>에 넘깁니다 (…)`). 담당 감독 세션은 첫 입력에 commanderText + commanderReminder, 그 뒤 입력마다 reminder를 submit context로 받고, guardText에 "감독 세션 지침을 받으면 그 지침을 따른다."를 둔다
- 이유: 0.15.0 감독 세션이 guardText의 "하 등급은 매니저가 직접"을 따라 USB 복사를 직접 시작했다. 감독 지침이 세션 시작(0.15.0)이나 첫 입력에만 들어가 약했다
- 정한 사람: 사용자 (롤 없는 일은 sonnet 일반 서브에이전트·최대 4개, 감독·작업 세션 모두, 첫 입력에도 알림), 이름 재사용·매니저 전용 파일 예외·Explore 유지·기다림·작업 세션 우선은 매니저 판단
- 되돌리는 법: skills/war-room/{SKILL.md,references/{delegation,grade,retry,multi-session}.md}, skills/war-room-commander/{SKILL.md,template/commander/commander.md}의 해당 문장, hooks/war-room-guard/find.ts guardText·commanderReminder, commander.ts의 reminder 분기와 테스트를 되돌린다
- 영향: 위 파일과 hooks/war-room-guard/{commander,war-room-guard}.test.ts. 설치본 반영은 릴리즈 뒤

## 2026-11-20 · 감독이 넘긴 일의 빈도를 세고 맡을 롤이 없으면 롤을 제안함
- 결정: 감독이 `[감독 지시]`를 넘길 때마다 pm(haiku)이 war-room/commander/TALLY.md에 `일 종류 · 횟수 · 맡은 롤 · 마지막 날짜 · 제안` 줄의 횟수만 올린다. 맡은 롤 없이 3회(references/role-split.md 신호 1과 같음)에 이르면 po(sonnet)가 롤 이름·맡을 일·근거 줄·합침/새로를 내고, 감독이 사용자에게 묻는다. 승인되면 작업 세션에 `[감독 지시]`로 롤 추가를 넘기고 감독은 롤을 만들지 않는다. 제안함·보류(그때 횟수 2배에서 다시)·거절(다시 안 물음)로 반복 제안을 막는다. 작업 세션 STATUS `## 롤 후보`와는 따로 센다
- 이유: 감독이 반복해 넘기는 일인데 맡을 롤이 없으면 매번 작업 세션 매니저가 대신 하게 된다. 기록은 가벼운 일이라 haiku, 제안은 롤 대조 판단이라 sonnet(사용자 지정)
- 정한 사람: 사용자 (빈도 기록, 롤 제안, 모델 분담), 파일 이름·기준 3회·제안 칸 상태·po 선택은 매니저·skill-author 판단
- 되돌리는 법: template/commander/TALLY.md를 지우고 pm·po·commander.md·두 SKILL.md·multi-session.md·upgrade.md·README의 TALLY 문장을 되돌린다

## 2026-11-20 · 감독 세션은 감독 전용 롤만 쓰고 직접 일하지 않음
- 결정: 감독은 사용자 요청 분석·배분, 사용자 대화, 위임만 하고 구현·조사는 하 등급도 직접 하지 않는다. 일은 작업 세션에 `[감독 지시]`로 넘기고, 맞는 작업 세션이 보드에 없으면 임시 작업 에이전트(sonnet, 동시 4개)에 맡기고 못 찾은 위치만 사용자에게 묻는다 (새 작업 세션은 감독이 띄우지 않고 사용자가 연다. 위 2026-11-20 임시 작업 에이전트 항목). 감독 자신의 분석·기록·검토는 감독 전용 롤 po(요구 분석, sonnet, 읽기)·pm(보드 기록, haiku, COMMAND.md만 씀)·tpm(진행 검토·git 확인·이어받기 요약, sonnet, 읽기)에 맡기고 중간 점검은 armory:evaluator. 기존 war-room/roles/ 롤(manager 포함)은 감독 세션에서 쓰지 않는다. 감독 결정·교훈은 보드와 분리해 pm이 war-room/commander/DECISIONS.md·LESSONS.md에 쓰고(보드 COMMAND.md는 자리·세션·지시만, 지시 줄에 기준선 칸), war-room/ 바로 아래 STATUS·DECISIONS·LESSONS는 작업 세션 매니저 몫이다. 교훈을 commander.md·commander/roles/*.md에 반영하는 것은 사용자 승인 줄을 받은 pm만 한다. 예전 판 보드는 지정·이어받기 때 pm이 템플릿에 맞춘다(보드 맞추기). commanderText에 "담당이면 배정 규칙보다 먼저" 문구를 넣는다 (전달 방식은 세션 ID 항목). v0.12.0의 "감독 세션의 manager 롤은 감독 자신의 일에 쓴다"를 뒤집는다
- 이유: 감독은 사용자가 시킨 일을 나누고 진행 상황을 다 알고 있어야 하는 자리다. 매니저는 메인 세션 개념이라 감독의 서브에이전트로 쓰면 이름이 겹치고, 기존 롤은 감독용이 아니다. 작업 세션도 같은 config.json을 보므로 guardText는 바꿀 수 없다
- 정한 사람: 사용자 (감독 역할·전용 롤·결정·교훈 파일 분리), 파일 배치·가드 문구·모델·교훈 반영 주체(pm)·보드 맞추기는 매니저 판단
- 되돌리는 법: skills/war-room-commander/template/commander/를 template/commander.md 한 파일로 되돌리고, find.ts commanderText와 테스트 1개, SKILL.md 두 개·multi-session.md·work-session.md·grade.md·retry.md·upgrade.md·README 해당 문장을 되돌린다
- 영향: skills/war-room-commander/**, skills/war-room/{SKILL.md,references/{multi-session,work-session,grade,retry,upgrade}.md}, hooks/war-room-guard/{find.ts,war-room-guard.test.ts}, README.md

## 2026-11-20 · 감독 세션은 /clear를 권하지 않고 자동 compact에 맡기며, /clear로 감독이 풀리는 것은 주의로만 알림
- 결정: /clear하면 세션 ID가 바뀌어 감독이 풀리는 동작은 그대로 두고, war-room-commander SKILL.md 3절·README 감독 절·delegation.md(/clear 권유 때 감독 세션이면 "뒤에 감독 이어받기 필요"를 함께 알림)에 주의만 적는다. 감독 세션은 `/clear`를 권하지 않는다. 컨텍스트가 커지면 자동 compact에 맡기고 COMMAND.md 보드로 이어간다. commander.md에 "war-room 지침·위임 전환 알림의 `/clear` 권유보다 이 줄이 먼저다"를 적어 mod 규칙 ⑤와의 충돌을 푼다. mod 문구(find.ts 규칙 ⑤, delegate.ts)는 고치지 않는다. README 감독 예외, delegation.md·SKILL.md·README 감독 절에도 같은 뜻을 적는다.
- 이유: 사용자 "문제라기보단 주의해서 쓰라하는게 맞겠다", "compact자동으로 되게하는걸로 충분할거같은데", "compact 뒤엔 세션그대로 유지된다"(compact는 세션 ID 유지, resume은 미확인)
- 대체한 항목: 2026-11-20 · 감독 세션 /clear로 감독이 풀리는 것은 고치지 않고 주의로 알림; 2026-11-20 · 감독 세션은 /clear를 권하지 않고 자동 compact에 맡김
- 정한 사람: 사용자, 우선순위 문장은 매니저 판단(검증 중 지적 반영)
- 되돌리는 법: commander.md 예외 줄·README 예외 구절·delegation.md·SKILL.md 문구를 /clear 주의 문구로 되돌림

## 2026-11-19 · 매니저 컨텍스트에 토큰 상한을 둠
- 결정: war-room-guard mod가 메인 세션 토큰이 10만 이상이면 위임 전환 지침을 사용자 제출의 context로 전환마다 한 번 전달하고(시스템 프롬프트 섹션은 세션 도중 반영되지 않음을 실제 시험으로 확인), 15만 이상이면 정상 종료된 턴 끝(turn.complete)에 한 번 압축한다. 설정은 config.json의 선택 키 managerDelegateAt·managerCompactAt이고 0이면 끈다. 대화를 에이전트로 옮기는 방식은 쓰지 않는다
- 이유: 한 세션이 압축 없이 6.4만 → 42.6만 토큰, 응답 268번, 누적 입력 7,470만이 됐고 큰 출력 몇 개가 아니라 매니저의 작은 호출이 쌓인 것이었다. 대화는 에이전트로 옮길 수 없다. prompt.submit에서는 엔진이 compact를 거절한다
- 되돌리는 법: hooks/war-room-guard/{compact,delegate,limits}.ts와 limits.test.ts를 지우고 register.ts·types/index.d.ts·delegation.md 6절·SKILL.md 한 줄·README 문장을 되돌린다
- 영향: hooks/war-room-guard/, types/index.d.ts, skills/war-room/SKILL.md, skills/war-room/references/delegation.md, README.md

## 2026-11-19 · 어긴 규칙은 시스템 프롬프트 지침(guardText)으로 막고, 매니저 컨텍스트가 부족하면 매니저가 말한다
- 결정: 다른 프로젝트 세션 분석에서 재시도·새 에이전트·범위 확대 규칙이 이미 문서에 있는데 컨텍스트가 40만 토큰이 된 매니저가 어긴 것으로 확인했다. 그래서 문서를 더 쓰지 않고 매 요청 시스템 프롬프트에 들어가는 guardText에 규칙 6개를 넣는다: ① 에이전트 n개 예정 ② 끝난 에이전트 재개 금지 ③ 요청에 없던 기능 금지(결함 수정 예외) ④ 스크린샷·긴 출력 직접 보지 않기 ⑤ 중·상 일 뒤 /clear 안내 ⑥ 앞 내용을 잃어 같은 것을 다시 묻거나 일이 어긋난다고 판단하면 컨텍스트가 부족하다고 말하고 war-room/config.json의 managerCompactAt 상향(예: 300000)을 제안한다. 사용자 승인 전에는 config를 고치지 않는다(자동 수정 코드 없음). 상한은 1,900바이트다 (⑥ 때문에 1,600에서 올렸다). 알리기 줄에 `에이전트 n개 예정`, 롤 나누기 기준(다른 롤 scope 파일 2개 이하·바꿀 줄 30줄 이하면 나누지 않음)은 SKILL.md에 있다. 긴 대화를 통째로 기억해야 하는 프로젝트의 안내는 README와 delegation.md 6절에 둔다. 새 에이전트는 만들지 않는다.
- 이유: 규칙이 있어도 지켜지지 않았으므로 잊히지 않는 곳에 두는 편이 낫다. 별도 에이전트는 maxTurns 지원을 확인하지 못했다. 상한은 모델의 100만 토큰 한도가 아니라 매니저 세션의 위임·압축 시점만 정하므로 프로젝트마다 맞는 값이 다르다. 매니저가 판단 신호를 말하고 값은 사용자가 정한다.
- 대체한 항목: 2026-11-18 · 어긴 규칙을 시스템 프롬프트 지침으로 막고 새 에이전트는 만들지 않음; 2026-11-19 · 매니저 컨텍스트 부족을 매니저가 말하고 상한 상향을 제안함
- 정한 사람: 사용자 (요청), 방식은 매니저 판단
- 되돌리는 법: guardText·테스트와 SKILL.md·delegation.md·retry.md·judgment.md·README 해당 문장을 되돌리고 상한 테스트를 1600으로 복원한다 (⑥만 빼려면 find.ts 규칙 ⑥과 테스트, README·delegation.md 문장)
- 영향: hooks/war-room-guard/{find.ts,war-room-guard.test.ts}, skills/war-room/SKILL.md, references/{delegation,retry,judgment}.md, README.md

## 2026-11-18 · 평가 시도 기본 1회, 재시도는 사용자가 판단
- 결정: `maxAttempts` 기본값을 3에서 1로 한다. 판정이 실패하면 매니저는 자동 재시도하지 않고 못 미침 보고와 함께 재시도 여부를 묻는다(선택지: 재시도 한 번 더 / 보고의 대안 2개 / 여기서 멈춤). 재시도를 고르면 최대를 1 올린다. 사용자가 일마다 횟수를 말하거나 끝까지 모드면 기존대로다. 템플릿 판을 4로 올리고 upgrade.py가 판 4 미만 프로젝트의 옛 기본 3을 1로 바꾼다(사용자가 정한 다른 값은 유지, 옛 기본 3과 사용자가 적은 3은 구분하지 않음)
- 이유: 2026-11-18 다른 프로젝트 세션에서 작은 요청 하나에 에이전트 9개·64분이 들었다. 실패 시 자동 재시도가 비용을 키우므로 재시도를 사용자가 정한다
- 정한 사람: 사용자 (요청), 이전 규칙은 매니저 판단
- 되돌리는 법: template/config.json을 maxAttempts 3·판 5로 올리고 upgrade.py 이전 상수와 retry.md 1·3절 문장을 되돌린다
- 영향: skills/war-room/{SKILL.md,template/config.json,scripts/upgrade.py}, references/{retry,delegation,evaluation,upgrade}.md, README.md, agents/evaluator.md, 이 저장소 war-room/config.json(3 → 1, 판 4)

## 2026-11-18 · 상태 문서는 검증 통과 뒤에 쓰고 커밋은 매니저가 묶음
- 결정: 상태 문서(STATUS·DECISIONS·LESSONS)는 기능 점검을 통과한 뒤에 한 번만 쓴다 (미리 쓰고 고치지 않는다). 순서는 구현(커밋 없음) → 기능 점검 → 통과 → 문서 갱신 → 매니저의 이어받기 점검 → 요청 시 커밋이다. 매니저가 구현과 문서를 한 커밋으로 묶고, 릴리즈 담당 롤의 승인 뒤 커밋과 세션 지휘의 작업 세션 커밋만 예외다. 릴리즈 전 문서에는 성공·URL을 적지 않는다
- 대체한 항목: 2026-11-03 · 커밋·릴리즈로 끝나는 일은 상태 문서를 먼저 갱신
- 이유: 미리 쓰고 고치는 쓰기와 규칙이 많았다. 대신 이어받기 점검은 매니저의 문서 점검이라 독립 확인은 줄어든다
- 정한 사람: 사용자 (토큰 절감 검토의 5번 제안), 세부는 매니저 판단
- 되돌리는 법: 이 변경 전 state-docs.md 5절과 SKILL.md 배정 문서 갱신·커밋 문장 복원
- 영향: skills/war-room/{SKILL.md,references/{state-docs,delegation,verify}.md}

## 2026-11-18 · commit 스킬은 커밋하는 세션이 메시지를 직접 씀
- 결정: 커밋 메시지는 규모 측정·모델 선택·초안 서브에이전트 없이, 커밋하는 세션이 `git diff --cached`를 확인한 뒤 직접 쓴다. 스킬에는 절차와 형식 규칙만 둔다.
- 대체한 항목: 2026-11-11 · commit 스킬은 변경 규모로 haiku·sonnet을 고름 (이름 바뀐 파일을 세는 2026-11-12 규칙 포함)
- 이유: 서브에이전트는 diff를 처음부터 다시 읽어야 해서, 변경 내용을 이미 아는 세션이 쓰는 쪽이 더 싸고 정확하다
- 정한 사람: 사용자 (토큰 절감 검토의 6번 제안)
- 되돌리는 법: 이 커밋 전 skills/commit/SKILL.md의 모델 선택 절 복원
- 영향: skills/commit/SKILL.md, README.md

## 2026-11-12 · 소스 전체 검토 수정: 매니페스트 이메일 제거, status-dashboard·screen-spec 보강
- 결정: status-dashboard manifest.json 형식을 정하고 형식 오류는 data.json으로 넘어가지 않고 오류로 보인다. mermaid는 11.17.2로 고정한다. plugin.json·marketplace.json에서 개인 이메일을 빼고 이름만 둔다(git 이력에는 남음). 기능 한계(npm·yarn 지원, maxAttempts 표시, 폴링 비용, index.html IIFE 분리)는 이번에 고치지 않는다.
- 이유: 전체 검토에서 거짓 무효, 조용한 실패, 공개 레포 개인정보가 나왔다. 사용자가 기능 한계는 두고 작은 문제까지 고치라고 함
- 정한 사람: 사용자 (범위), 세부는 매니저
- 추가 (평가 중 정함): 단일 data.json에 issues가 없으면 빈 목록(엄격 검사는 manifest 소스만). screen-spec 캡처 id 중복은 outDir/.run/<runId>/ 표식 파일로 같은 실행 안만 잡음(병렬 워커). SCREEN_SPEC_OUT_DIR은 레포 안 하위 폴더만(빈 값·공백·`/`·`.`·레포 밖이면 멈춤)
- 영향: skills/{status-dashboard,screen-spec,commit,issue-writer,question-band}/**, hooks/**, .claude-plugin/*.json, README.md

## 2026-11-11 · 등급·위임 규칙: 상은 낮추지 않고 위임은 고정 칸으로
- 결정: 매니저가 일마다 위험도 등급(하·중·상)을 정하고, 상은 낮추지 않는다. 지금 등급 분류 기준은 skills/war-room/references/grade.md다. 문구·오타·예시·서식만 바꾸면 파일 수와 상관없이 하이고, 바꿀 문장·값이 정해진 하 일(파일 2개 이하)은 담당 롤이 있어도 매니저가 직접 고친다. 맞는 롤이 없는 일은 하 등급이라도 임시 작업 에이전트에 맡긴다 (위 2026-11-20 임시 작업 에이전트 항목). 위임 프롬프트는 고정 칸(목표·범위·범위 밖·관련 파일·기준·알려진 예외·관련 결정·기준선·공유 약속·지난 시도)과 보고의 가정한 것·모호했던 것을 쓴다. 2번 실패하면 기준·설계부터 다시 본다. 공유 기억 파일은 매니저만 쓴다. 병렬로 맡기기 전에는 공유 약속을 정한다.
- 이유: 매니저 자기 검토, 프롬프트로만 막는 수정 권한, 넘길 때 맥락 누락(두 번 재시도), 작은 일에도 에이전트 3~7개, 병렬 형식 충돌을 형식과 독립 검토로 막기 위해 (외부 검토 의견 반영). 이 레포는 거의 모든 일이 스킬 문서라 오타 하나도 상 절차를 돌았고, 단순 텍스트 수정에도 맡기기·검증·재확인 반복이 생겨 문구만 바뀌면 하로 했다 (사용자 요청).
- 대체한 항목: 2026-11-09 · war-room 위임·검증 보강 (등급·읽기 전용 평가·고정 칸); 2026-11-11 · 등급은 검증 신호로 정하고, 정해진 문구 수정은 매니저가 직접
- 정한 사람: 사용자 (외부 검토 의견 반영, 매니저 직접 처리), 세부는 설계 문서의 매니저 판단
- 영향: skills/war-room/SKILL.md, references/{grade,delegation,retry,verify}.md, template/roles/manager.md, README.md, war-room/roles/manager.md, docs/superpowers/specs/2026-11-09-war-room-handoff-hardening-design.md

## 2026-11-11 · 매니저는 되돌릴 수 있는 결정을 스스로 정하고 나중에 점검받음
- 결정: 되돌리기 어려운 결정 8가지(커밋·push·릴리즈, 삭제·마이그레이션, roles·config, 공개 형식·인터페이스, 외부 전송, 권한·보안·비용, 범위 확대·사용자가 정한 것 변경, 요청 뜻이 크게 갈림)만 사용자에게 묻고, 나머지는 매니저가 정해 `정한 것:`으로 알리고 진행한다. 중·상 일의 결정은 STATUS `점검할 결정`에 남기고 점검은 매니저가 보고 때 요청 원문·DECISIONS와 대조해 하며 판단이 필요하면 사용자에게 묻는다(2026-12-04부터 evaluator는 보지 않음). 재검토는 사용자에게 묻고, 판단 실수는 LESSONS `manager`로 남긴다. 기존의 다른 사용자 확인 규칙과 등급 규칙은 그대로다. 새 롤·config 키는 만들지 않는다
- 이유: "작은 일이 아니면 기준을 확인받는다" 때문에 되돌리기 쉬운 것까지 물어 일이 멈췄고, 혼자 정한 판단은 아무도 다시 보지 않았다. 경계는 판단에 맡기면 넓어지므로 목록으로 고정했다
- 정한 사람: 사용자 (방향, 스킬·이 레포 둘 다 적용), 세부는 매니저 판단 (설계 문서)
- 영향: skills/war-room/references/judgment.md(새), SKILL.md, references/{verify,evaluation,delegation}.md, template/roles/manager.md, template/STATUS.md, README.md, war-room/roles/manager.md, war-room/STATUS.md, docs/superpowers/specs/2026-11-11-war-room-manager-judgment-design.md

## 2026-11-10 · 팀 공동 사용·플러그인 없는 설치는 이번 보강에서 다루지 않음
- 결정: 통째로 덮어쓰는 STATUS.md의 merge 충돌 등 팀이 같이 쓸 때의 문제와, armory 플러그인 없이 war-room 폴더만 있는 설치에서 "담당 롤 먼저"를 강제하는 수단은 만들지 않는다. 팀원이 war-room 세션을 같이 돌리거나 플러그인 없는 설치가 생기면 다시 본다. 대신 v0.5.0 뒤 ccs-front(기존 설치, evaluator 없음)에서 하·중·상 일을 하나씩 시켜 등급 판단을 검증한다
- 이유: 지금 설치처(armory, ccs-front)는 모두 혼자 쓰고 플러그인이 있다. 안 생긴 문제에 규칙을 더하면 절차만 늘어난다 (설계 문서 "실패로 볼 것": 형식만 채우고 내용은 비는 것)
- 정한 사람: 사용자 (범위), 검증 대상 ccs-front도 사용자
- 영향: docs/superpowers/specs/2026-11-09-war-room-handoff-hardening-design.md ("하지 않는 것", "릴리즈 뒤 검증")

## 2026-11-09 · 롤 제안을 기존 롤 갱신까지 넓힘
- 결정: 성공한 작업이라도 같은 롤에 같은 지시·맥락·범위 밖 수정·확인이 반복되면 그 롤 문서 갱신을 제안한다. 새 롤/갱신/분리는 대상 롤 수와 크기로 고른다. 스위치는 기존 `suggestRoles`를 그대로 쓴다. "지금은 안 함"은 후보에 남기고, 명시적으로 원하지 않을 때만 거절로 기록한다
- 이유: 기존에는 실패 교훈(LESSONS)으로만 롤 문서가 개선되어, 매번 같은 지시를 반복해야 했음. 설정 키를 새로 만들면 기존 설치와 어긋남
- 정한 사람: 사용자(기능 요청), 기준은 매니저
- 영향: skills/war-room/references/role-split.md, skills/war-room/SKILL.md, template/STATUS.md, template/roles/manager.md, README.md

## 2026-11-05 · war-room이 켜진 프로젝트는 mod가 시스템 프롬프트로 "담당 롤 먼저"를 강제
- 결정: armory mod(war-room-guard)가 요청마다 작업 폴더 위쪽의 war-room/config.json을 찾아, 켜져 있으면 시스템 프롬프트 끝에 "먼저 armory:war-room으로 담당 롤을 찾는다" 절을 넣는다. 서브에이전트는 따르지 않는다. 플러그인당 hooks 모듈이 하나라 hooks/register.ts 진입점이 question-band와 함께 등록한다
- 이유: 스킬 description만으로는 모델이 롤 탐색을 건너뛰고 바로 일을 시작하는 경우가 있었음. 질문마다 덧붙이는 방식은 대화 기록이 지저분해져 제외
- 정한 사람: 사용자
- 영향: hooks/war-room-guard/, hooks/register.ts, hooks/hooks.json, skills/war-room/SKILL.md, README.md

## 2026-11-05 · 설치 때 롤 후보 개수 제한을 없애고 중복은 배제
- 결정: 롤 후보를 2~4개로 묶지 않고 프로젝트 규모에 맞춰 필요한 만큼 제안한다. 맡는 일이나 scope가 겹치는 후보는 합치고, 합칠 수 없으면 경계를 적고, 그래도 같은 경로가 남으면 근거가 약한 쪽(출처 종류 수, 같으면 횟수)을 뺀다. 기존 롤과 겹치는 후보는 뺀다
- 이유: 큰 프로젝트는 영역이 많아 4개로는 부족함. 개수 대신 중복으로 과분할을 막음
- 정한 사람: 사용자
- 영향: skills/war-room/SKILL.md 설치 3번, references/role-discovery.md, references/role-template.md

## 2026-11-03 · 롤 제안은 수집 sonnet → 제안 opus 두 단계
- 결정: 이전 세션·메모리·git 이력은 sonnet 에이전트가 사실만 모으고, 롤 후보는 opus 에이전트가 만든다
- 이유: 큰 기록 훑기는 싼 모델로 충분하고, 롤 경계 설계는 판단이 많이 필요함. 메인 세션 컨텍스트에 원문을 넣지 않음
- 정한 사람: 사용자
- 영향: skills/war-room/references/role-discovery.md, SKILL.md 설치 3단계

## 2026-11-03 · 이 레포에 war-room 롤 4개로 운영
- 결정: skill-author(스킬 문서), template-dev(템플릿 코드), mod-dev(mod), release(버전·배포) 롤을 둔다
- 이유: 레포의 일이 문서·템플릿 코드·mod·배포로 뚜렷이 나뉨. 검증 명령도 영역마다 다름
- 정한 사람: 사용자
- 영향: war-room/roles/, config.json

<!-- 형식
## YYYY-MM-DD · 결정 제목
- 결정: 무엇으로 정했나
- 이유: 왜 (버린 대안 포함)
- 정한 사람: 사용자 | <롤 id> (사용자 승인)
- 영향: 관련 롤·파일
-->
