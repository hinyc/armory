# 스크립트·설정 참조

`docs.py`는 `$SKILL_DIR/scripts/docs.py`다 (python3 3.9+, 표준 라이브러리만). 아래 명령은 프로젝트 루트에서 돌린다고 본다.

```sh
python3 "$SKILL_DIR"/scripts/docs.py check [DOCS_DIR]
python3 "$SKILL_DIR"/scripts/docs.py build [DOCS_DIR]
python3 "$SKILL_DIR"/scripts/docs.py sweep [DOCS_DIR] [--apply]
```

- `DOCS_DIR` 기본값은 `./docs`다. 다른 폴더를 쓰면 매번 인자로 준다.
- 보조 옵션: `--today YYYY-MM-DD`(기준 날짜를 바꾼다. 시험·재현용), `--template-dir <폴더>`(기본 `$SKILL_DIR/template`). 평소에는 쓰지 않는다.

## 종료 코드

| 코드 | 뜻 |
|---|---|
| 0 | 정상 (check 통과, build 완료, sweep 목록 출력·정리 완료) |
| 1 | 검사 오류 (check 실패, check 실패로 build 거부, `.doc-keeper.json` 오류로 sweep 중단, `sweep --apply` 뒤 검사 오류가 남음) |
| 2 | 사용법·폴더 오류 (check·sweep에서 `DOCS_DIR`이 없음, 틀 파일 없음, 잘못된 `--today`) |

`build`는 `DOCS_DIR`이 없어도 만든다 (check할 문서가 없으므로 통과로 본다). `check`·`sweep`은 없으면 2다.

## 출력 형식

- `check`: 오류마다 stdout에 `오류: <docs 기준 상대 경로>: <메시지>` 한 줄, 끝에 `검사 실패: N건` 또는 `검사 통과`. 설정 파일 오류는 경로 자리에 `.doc-keeper.json`이 들어간 메시지로 나온다.
- `build` 성공: `만듦: <경로>` 줄들(`raw/.gitignore`와 `.doc-keeper.json`은 없을 때만, 문서 HTML은 memo를 뺀 문서마다, 그다음 `index.html`, `INDEX.md`)과 마지막 줄 `문서 N개, 확인할 것 M건`.
- `build` 거부(종료 코드 1): 첫 줄 `오류: 검사에 실패해 build하지 않았다. 아래를 고친다.`와 들여쓴 `<경로>: <메시지>` 줄들. 아무 파일도 쓰지 않는다. 오류 목록을 정확히 보려면 `check`를 돌린다.
- `sweep`: `raw <N>일 넘은 파일 <n>개`와 파일 줄, `archived 문서 -> archive/ <n>개`와 `<원래> -> <대상>` 줄, `마지막 정리: ... -> ...` 줄, `--apply`가 없으면 `목록만 보였다. 파일은 바꾸지 않았다. ...`. `--apply`면 `지움: <경로>`·`옮김: <원래> -> <대상>` 줄과 `정리 끝: last_sweep 갱신`.
- `sweep --apply`에 검사 오류가 남아 있으면: 정리(승인된 raw 삭제, archive 이동, `last_sweep` 갱신)는 적용한다. build는 건너뛴다. 검사 오류 줄(`오류: ...`)을 출력하고 마지막 줄에 `경고: 검사 오류 N건이 남아 HTML을 다시 만들지 않았습니다. check로 확인하세요.`를 출력한다. 종료 코드 1이다. 오류를 고친 뒤 `check`, `build`를 돌린다.

check가 내는 오류의 종류:

| 오류 | 고치는 법 |
|---|---|
| 메타데이터가 없다·읽을 수 없다 | 문서 맨 위 `---` 사이에 메타데이터를 쓴다 (아래 문법) |
| `type` 값이 잘못됐다, `type` 문서는 ○○/ 폴더에 둔다 | 7개 type 중 하나로 쓰고 폴더를 맞춘다 |
| `status` 값이 잘못됐다, `status: raw` | `draft`·`reviewed`·`final`·`archived` 중 하나. 초안은 `docs/raw/`로 옮긴다 |
| `title`·`updated` 누락, `updated`가 날짜가 아니다 | `updated: 2026-12-09` 형식으로 쓴다. 템플릿의 `YYYY-MM-DD`를 바꾼다 |
| 3줄 요약이 없다·빠진 항목 | `tldr` 아래 `결론`·`변경`·`리스크` 세 줄 모두 쓴다 |
| `tldr.<칸>에 템플릿 안내 문구가 남아 있습니다` | 템플릿을 복사한 뒤 `tldr`의 해당 칸(`결론`·`변경`·`리스크`, 칸마다 한 줄)을 실제 내용으로 바꾼다. 안내 문구와 완전히 같은 값만 오류다. 사용자가 일부를 고쳐 쓴 값은 오류가 아니다 |
| 제목·파일·폴더 이름에 공백 | 띄어쓰기를 `_`로 바꾼다. 파일 이름은 `mv`로 바꾼다 |
| 문서는 종류 폴더 안에 둔다 | `docs/` 바로 아래 `.md`(INDEX.md 제외)를 종류 폴더로 옮긴다 |
| 테스트 표가 없다, 결과가 잘못됐다, 칸이 4개여야 한다 | `references/doc-types.md`의 고정 표 |
| `.doc-keeper.json` 오류 | 아래 설정 키 |

## 메타데이터 문법

문서 맨 위, `---`로 시작하고 `---`로 닫는다.

```
---
type: design
status: draft
title: 주문_취소_설계
updated: 2026-12-09
tldr:
  결론: 취소는 결제 전까지만 허용한다
  변경: 취소 가능 구간을 정의했다
  리스크: 환불 정책 확인이 필요하다
unconfirmed: ""
---
```

| 키 | 값 |
|---|---|
| `type` | `architecture` `design` `decision` `meeting` `test-items` `test-scenario` `memo` |
| `status` | `draft` `reviewed` `final` `archived` (문서 폴더에서 `raw`는 오류) |
| `title` | 공백 없는 문자열. 띄어쓰기는 `_` |
| `updated` | `YYYY-MM-DD` |
| `tldr` | `결론`·`변경`·`리스크` 세 줄 모두 필수. 리스크가 없으면 `없음` |
| `unconfirmed` | 선택. reviewed·final 문서를 AI가 고쳤을 때(사용자가 시킨 수정 포함) 바뀐 곳을 적는다. 빈 값(`""`)은 표시 없음이다. draft·archived 문서는 적어도 허브에 올라가지 않는다 |

- 지원하는 문법: `키: 값`, `tldr:` 아래 두 칸 들여쓴 한 단계 중첩, 따옴표 값(`"..."`, `'...'`), 줄 끝 ` # 주석`, 빈 줄과 `#` 줄.
- 지원하지 않는 문법: 여러 줄 값(`|`, `>`), 목록(`- 값`), 두 단계 이상 중첩, 같은 키 중복. 요약은 한 줄로 쓴다.
- 값에 공백이 앞선 `#`이 들어가면 주석으로 읽히므로 따옴표로 감싼다. 값이 `: `를 포함해도 첫 `:`가 키 구분이다.

## `.doc-keeper.json`

`docs/.doc-keeper.json`. 없으면 기본값을 쓰고 build가 기본 파일을 만든다. 있는 파일은 build가 덮어쓰지 않는다 (sweep이 `last_sweep`을 쓸 때만 다시 쓴다).

| 키 | 기본값 | 뜻 |
|---|---|---|
| `raw_retention_days` | 14 | raw 파일을 정리 목록에 올리는 기간(일). 1 이상 정수 |
| `sweep_interval_days` | 7 | 이 기간이 지나면 정리 제안이 필요하다. 1 이상 정수 |
| `last_sweep` | `""` | 마지막 정리일 `YYYY-MM-DD` 또는 빈 값. `sweep --apply`가 쓴다. 손으로 고치지 않는다 |
| `artifact_url` | `""` | 2단계(아티팩트)용 자리. 지금은 쓰지 않는다 |
| `links` | `[]` | 허브 "연결 문서". `{"title": "작업_상황", "path": "../war-room/STATUS.md"}` 목록. `title` 공백 금지, `path`는 `docs/` 기준 상대 경로 |

## 허브(`index.html`)와 INDEX.md

허브 섹션은 위부터 다음과 같다. 사용자에게 보이는 화면이다.

1. 지금 확인할 것: status가 reviewed 또는 final이고 `unconfirmed`가 비어 있지 않은 문서(draft·archived는 올리지 않는다), 테스트 실패, draft·reviewed의 리스크 순
2. 상태별 문서: final, reviewed, draft, archived 묶음. 종류 필터 버튼이 있다
3. 테스트 통과·실패 표
4. 작업 메모: memo 문서의 결론 한 줄
5. 연결 문서: `links`

- 템플릿의 `리스크` 안내 문구를 그대로 두면 check가 오류로 낸다 (위 오류 표). 안내 문구를 고쳐 쓴 값은 오류가 아니므로 `없음` 또는 실제 리스크를 쓴다. memo도 같다.
- "확인할 것 N건"은 1번 섹션의 줄 수다. `docs.py build` 마지막 줄의 `확인할 것 M건`과 같다.
- 허브·문서 HTML은 CSS·JS를 안에 넣은 한 파일이라 `file://`로 바로 열린다. 외부 자원을 쓰지 않는다.
- `INDEX.md`는 AI용 목록이다. 상태 라벨, 종류, 갱신일, 경로와 3줄 요약, 테스트 수를 담고, status가 reviewed 또는 final이며 `unconfirmed`가 비어 있지 않은 문서에는 `확인 필요(unconfirmed)`를 붙인다. 손으로 고치지 않는다.
- 문서 본문 Markdown은 제목, 문단, 목록, 표, 코드 블록, 인용, 굵게·기울임·링크·이미지를 지원한다. 상대 `.md` 링크는 `.html`로 바뀐다.
