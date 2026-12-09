# 수명 규칙

문서는 `draft → reviewed → final`로 올라가고 끝나면 `archived`가 된다. 일회성은 raw/에서 시작해 기간이 지나면 지워진다. 상태는 메타데이터 `status`에만 있고 파일은 옮기지 않는다 (링크와 git 이력이 끊기지 않는다).

## 상태

| 상태 | 뜻 | 바꾸는 사람 | 라벨 |
|---|---|---|---|
| (raw/ 폴더) | 다시 읽지 않는 초안·로그 | AI | 없음 |
| draft | AI가 만든 문서, 사람이 아직 안 봤다 | AI | `[AI-DRAFT]` |
| reviewed | 사람이 검토했다 | 사용자가 말했을 때만 | `[REVIEWED]` |
| final | 사람이 확정한 기준 문서 | 사용자가 말했을 때만 | `[FINAL]` |
| archived | 끝났다, 정리 대기 | AI (조건은 아래) | `[ARCHIVED]` |

- `status: raw`는 쓰지 않는다. 문서 폴더에서는 check가 실패한다. raw는 `docs/raw/` 폴더에 두는 것으로 표현한다.
- 허브와 INDEX.md의 문서 목록은 final → reviewed → draft 순이고 archived는 맨 뒤다.

## 올리기

- draft → reviewed: 사용자가 "검토했다", "리뷰 끝" 같은 말을 한 문서만 올린다.
- reviewed·draft → final: 사용자가 "확정", "이걸 기준으로" 같은 말을 한 문서만 올린다. 올릴 때 `updated`를 오늘로 하고 `unconfirmed`를 비운다(`unconfirmed: ""`).
- 사용자가 문서 이름을 말하지 않고 "다 확정해"라고 하면 허브 "지금 확인할 것"에 오른 문서와 draft·reviewed 목록을 보여 주고 어느 것인지 확인한다. 추측해서 올리지 않는다.

## 확정 요청

사용자가 확인할 것은 허브 "지금 확인할 것" 순서다: 문서 변경 확인(reviewed·final의 `unconfirmed`), 테스트 실패, draft·reviewed의 리스크(`리스크`가 `없음`이 아닌 것).

1. `build` 뒤 `docs/INDEX.md`의 "사람이 확인할 것"을 읽는다.
2. 문서마다 이름, 이유(바뀐 곳·실패 건수·리스크 한 줄), 필요한 답(확인했어·확정·수정 요청·보류)을 짧게 묻는다.
3. 답에 따라 상태를 바꾸고 다시 `build`한다. 답이 없는 문서는 건드리지 않는다.

## reviewed·final을 AI가 고칠 때

status가 `reviewed` 또는 `final`인 문서의 본문을 AI가 고치면 모두 이 절차다. 사용자가 시켜서 고친 수정도 포함한다. 시킨 대로 됐는지 사용자가 결과 글을 봐야 확정이기 때문이다. status가 `draft`면 붙이지 않는다.

1. `status`는 그대로다 (`reviewed`는 `reviewed`, `final`은 `final`). 내리지 않는다.
2. `unconfirmed`에 바뀐 곳을 한 줄로 적는다. 예: `unconfirmed: 취소 가능 기간을 7일에서 14일로 바꿈 (4절)`. 이미 값이 있으면 이어서 적는다 (이전 항목을 지우지 않는다).
3. `updated`를 오늘로, `tldr`의 `변경`을 바뀐 내용으로 고친다.
4. `build`하면 허브 "지금 확인할 것"에 올라가고 INDEX.md에는 `확인 필요(unconfirmed)`가 붙는다. AI는 이 부분을 아직 기준으로 쓰지 않는다.
5. 사용자가 "확인했어"라고 하면 그 문서의 `unconfirmed`를 비운다(`unconfirmed: ""`). `status`는 그대로다. 사용자가 "확정"이라고 하면 `final`로 올리고 비운다. 사용자가 바뀐 곳을 거절하면 되돌린 뒤 비운다.

`unconfirmed`는 status가 `reviewed` 또는 `final`일 때 허브에 올라간다. `draft`·`archived` 문서에 적어도 허브는 보이지 않는다 (draft는 리스크로 올린다). `unconfirmed: ""`(빈 값)은 표시 없음이다.

## 끝내기 (archived)

- 회의록: 결정·할 일을 결정사항 문서로 옮겼으면 `archived`. `updated`를 그날로 바꾼다.
- 더는 쓰지 않는 문서: 사용자가 끝났다고 말했을 때 `archived`.
- `archived` 문서는 허브·INDEX.md에서 보관 대기로 따로 나온다. 파일은 다음 `sweep --apply`까지 제자리에 있다.

## sweep (정리)

스킬을 부를 때마다 `--apply` 없이 돌려 목록을 본다 (SKILL.md "스킬을 부를 때마다").

```sh
python3 "$SKILL_DIR"/scripts/docs.py sweep
python3 "$SKILL_DIR"/scripts/docs.py sweep --apply
```

- 출력 첫 부분은 정리 대상이다.
  - raw: `raw/` 안(하위 폴더 포함)에서 수정 시각이 `raw_retention_days`(기본 14일)보다 오래된 파일. `raw/.gitignore`는 뺀다.
  - archived: `status: archived`인데 `archive/` 밖에 있는 문서. `archive/<updated의 YYYY-MM>/<파일명>`으로 옮기고, 같은 이름의 생성 HTML은 지운다. 대상이 이미 있으면 `건너뜀(대상이 이미 있다)`으로 보이고 옮기지 않는다 (파일 이름을 바꾸고 다시 돌린다).
- 마지막 줄은 `마지막 정리: <날짜> (<N>일 전) -> 정리 제안이 필요하다|아직 정리할 때가 아니다`다. 정리한 적이 없으면 `마지막 정리: 없음 -> 정리 제안이 필요하다`다. `정리 제안이 필요하다`는 마지막 정리가 `sweep_interval_days`(기본 7일)보다 오래됐거나 한 적이 없다는 뜻이다.
- `정리 제안이 필요하다`가 나오면 목록을 사용자에게 보이고 승인받은 뒤에만 `--apply`를 돌린다. 지우는 것은 raw 파일뿐이다. archived 문서는 지우지 않고 옮긴다.
- `--apply`는 목록 전체를 처리한다. 일부만 승인받았으면 남길 raw 파일은 `touch`로 수정 시각을 갱신하고 남길 archived 문서는 상태를 되돌린 뒤 `sweep`으로 다시 확인한다.
- `--apply`는 `last_sweep`을 오늘로 쓰고, 검사가 깨끗하면 build를 다시 돌려 허브를 갱신한다. 검사 오류가 남아 있으면 정리(raw 삭제, archive 이동, `last_sweep` 갱신)는 적용하고 build만 건너뛴다. 이때 종료 코드는 1이다 (오류를 고친 뒤 `check`, `build`를 따로 돌린다. 자세한 출력은 `references/scripts.md`).
- 정리 대상이 없는데 `정리 제안이 필요하다`면 `--apply`는 `last_sweep`만 갱신한다. 지우거나 옮기는 것이 없어서 승인을 따로 받지 않아도 된다.
- 지운 raw는 git에도 없어 되돌릴 수 없다. 그래서 목록을 보이고 승인을 받는다.
