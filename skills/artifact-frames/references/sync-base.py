#!/usr/bin/env python3
"""base.css를 frames/*.html의 BASE 블록에 복사한다.

  python3 sync-base.py          # 블록을 base.css 내용으로 바꾼다
  python3 sync-base.py --check  # 다르면 종료 코드 1 (파일은 바꾸지 않는다)
  python3 sync-base.py --check 작업폴더/index.html   # 파일을 지정하면 그 파일만 본다

골격 HTML은 <style> 안에 아래 두 표지 줄을 가진다. 표지 줄 사이만 바뀐다.
  /* BASE:START */
  /* BASE:END */
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = (HERE / "base.css").read_text(encoding="utf-8").rstrip("\n")
PATTERN = re.compile(r"(/\* BASE:START \*/\n).*?(/\* BASE:END \*/)", re.S)


def main(check: bool, targets: list) -> int:
    bad = []
    files = [pathlib.Path(t) for t in targets] or sorted((HERE / "frames").glob("*.html"))
    if not files:
        print("frames/*.html 이 없다", file=sys.stderr)
        return 1
    for path in files:
        text = path.read_text(encoding="utf-8")
        if not PATTERN.search(text):
            print(f"표지 줄 없음: {path.name}", file=sys.stderr)
            bad.append(path.name)
            continue
        updated = PATTERN.sub(lambda m: m.group(1) + BASE + "\n" + m.group(2), text)
        if updated != text:
            if check:
                bad.append(path.name)
            else:
                path.write_text(updated, encoding="utf-8")
                print(f"갱신: {path.name}")
    if bad:
        print("다른 파일: " + ", ".join(bad), file=sys.stderr)
        return 1
    print("일치" if check else "완료")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    sys.exit(main("--check" in args, [a for a in args if not a.startswith("--")]))
