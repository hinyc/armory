#!/usr/bin/env python3
"""check_docs.py 테스트. 실행: python3 -m unittest skills/war-room/scripts/test_check_docs.py"""
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'check_docs.py')
SKILLS = os.path.dirname(os.path.dirname(HERE))
TEMPLATE = os.path.join(SKILLS, 'war-room', 'template')
COMMANDER = os.path.join(SKILLS, 'war-room-commander', 'template')
TODAY = datetime.date.today()


def day(ago):
    return (TODAY - datetime.timedelta(days=ago)).isoformat()


class Case(unittest.TestCase):
    def project(self, files=None):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        os.makedirs(os.path.join(root.name, 'war-room'))
        for rel, text in (files or {}).items():
            path = os.path.join(root.name, 'war-room', rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as f:
                f.write(text if isinstance(text, bytes) else text.encode('utf-8'))
        return root.name

    def run_check(self, root):
        return subprocess.run([sys.executable, '-I', SCRIPT, root], capture_output=True, text=True)

    def assert_pass(self, files):
        r = self.run_check(self.project(files))
        self.assertEqual((r.returncode, r.stdout), (0, '통과\n'), r.stdout + r.stderr)

    def assert_over(self, files, *parts):
        r = self.run_check(self.project(files))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for part in parts:
            self.assertIn(part, r.stdout)
        return r.stdout


class CleanStateTest(Case):
    def test_fresh_install_passes(self):
        root = self.project()
        wr = os.path.join(root, 'war-room')
        shutil.copytree(TEMPLATE, wr, dirs_exist_ok=True)
        shutil.copytree(os.path.join(COMMANDER, 'commander'), os.path.join(wr, 'commander'))
        shutil.copyfile(os.path.join(COMMANDER, 'COMMAND.md'), os.path.join(wr, 'COMMAND.md'))
        r = self.run_check(root)
        self.assertEqual((r.returncode, r.stdout), (0, '통과\n'), r.stdout + r.stderr)

    def test_no_documents_and_no_commander_passes(self):
        self.assert_pass({})
        self.assert_pass({'STATUS.md': '', 'DECISIONS.md': '', 'LESSONS.md': '', 'PLACES.md': ''})

    def test_header_comment_and_title_bytes_are_not_counted(self):
        long = '가' * 300
        self.assert_pass({
            'STATUS.md': f'# 현황\n\n> {long}\n\n## 진행 중 ({long})\n\n- 없음\n<!-- {long} -->\n',
            'DECISIONS.md': f'# 결정\n\n> {long}\n\n<!-- 형식\n## {day(0)} · 예시\n- {long}\n- {long}\n-->\n'
                            f'## {day(0)} · {long}\n- 결정: 짧게\n',
            'LESSONS.md': f'> {long}\n\n<!--\n## 2000-01-01 · 예시\n-->\n## {day(1)} · manager · 요약\n- 겪은 일: 짧게\n',
        })

    def test_bullet_entries_and_old_places_rules_pass(self):
        rules = '# 장소 목록\n\n* ' + '규칙' * 100 + '\n\n## 줄 형식\n\n```\n- 형식 · ' + 'x' * 500 + '\n```\n\n---\n\n'
        bullets = ''.join(f'- {day(1)} 항목 {i} ' + 'a' * 150 + '\n' for i in range(10))
        self.assert_pass({
            'PLACES.md': rules + '## 문서 URL\n\n- 가이드 · x · 때\n',
            'DECISIONS.md': '# 결정\n\n' + bullets,
            'LESSONS.md': '# 교훈\n\n## manager\n\n- 짧은 교훈\n- 없음\n',
        })

    def test_inline_code_comment_marker_does_not_hide_entries(self):
        self.assert_over({'DECISIONS.md': f'## {day(0)} · `<!--` 처리\n- {"a" * 700}\n'}, 'war-room/DECISIONS.md:1 · ')


class OverLimitTest(Case):
    def test_status_line_next_count_and_old_check_item(self):
        next_items = ''.join(f'- 일 {i}\n' for i in range(11))
        out = self.assert_over(
            {'STATUS.md': f'# 현황\n\n## 진행 중\n\n- {"a" * 400}\n\n## 다음 할 일\n\n{next_items}\n'
                          f'## 점검할 결정 (형식: 날짜)\n\n- {day(8)} · 작업 · 결정\n- {day(7)} · 작업 · 결정\n'},
            'war-room/STATUS.md:5 · 한 줄 402바이트(상한 400)', '다음 할 일 11개(상한 10)', '8일 지남(상한 7)')
        self.assertEqual(len(out.splitlines()), 3, out)

    def test_file_limits(self):
        for rel, limit in (('STATUS.md', 8192), ('DECISIONS.md', 8192), ('LESSONS.md', 4096), ('PLACES.md', 12288),
                           ('COMMAND.md', 8192), ('commander/DECISIONS.md', 8192), ('commander/LESSONS.md', 4096)):
            with self.subTest(rel=rel):
                self.assert_pass({rel: '>' + 'a' * (limit - 1)})
                self.assert_over({rel: '>' + 'a' * limit}, f'war-room/{rel}:1 · 파일 {limit + 1}바이트(상한 {limit})')

    def test_entry_limits_for_heading_and_bullet_entries(self):
        self.assert_over({'DECISIONS.md': f'## {day(0)} · 제목\n- {"a" * 300}\n- {"b" * 300}\n'}, ':1 · 한 항목')
        self.assert_over({'commander/LESSONS.md': f'# 교훈\n\n- {"a" * 120}\n  {"b" * 100}\n'},
                         'war-room/commander/LESSONS.md:3 · 한 항목')

    def test_old_lessons(self):
        self.assert_pass({'LESSONS.md': f'## {day(30)} · manager · 요약\n- 겪은 일: x\n'})
        self.assert_over({'LESSONS.md': f'## {day(31)} · manager · 요약\n- 겪은 일: x\n'}, '31일 지남(상한 30)')
        self.assert_over({'LESSONS.md': f'- {day(40)} 요약\n'}, ':1 · 40일 지남')

    def test_places_and_board_lines(self):
        row = '- ' + 'a' * 400
        self.assert_over({'PLACES.md': f'# 장소\n\n## 문서 URL\n\n{row}\n'},
                         'war-room/PLACES.md:5 · 위치 칸 뺀 402바이트(상한 200)')
        self.assert_over({'COMMAND.md': f'## 지시\n\n{row}\n'}, 'war-room/COMMAND.md:3 · 한 줄 402바이트')

    def test_extra_commander_files(self):
        keep = {f'commander/{n}': '' for n in ('commander.md', 'TALLY.md', 'roles/pm.md', 'archive/a.md', '.DS_Store')}
        self.assert_pass(keep)
        self.assert_over({**keep, 'commander/NOTES.md': 'x', 'commander/tmp/a.md': 'x'},
                         'war-room/commander/NOTES.md:1 · ', 'war-room/commander/tmp:1 · ')

    def test_output_is_capped_at_30_lines(self):
        out = self.assert_over({'STATUS.md': '## 진행 중\n' + ('- ' + 'a' * 401 + '\n') * 50})
        lines = out.splitlines()
        self.assertEqual(len(lines), 30, out)
        self.assertIn('22건', lines[-1])


def place(rest, location=300):
    """위치 칸을 뺀 바이트가 rest인 새 형식 줄."""
    head, sep = '- 문서', ' · '
    return head + sep + 'u' * location + sep + 'a' * (rest - len((head + sep + sep).encode('utf-8')))


def old_place(rest, location=300):
    """위치 칸(3번째)을 뺀 바이트가 rest인 옛 형식 줄."""
    short = '- n · 문서 ·  · t · 2026-01-01'
    return f'- n · 문서 · {"u" * location} · t{"a" * (rest - len(short.encode("utf-8")))} · 2026-01-01'


class PlaceRowTest(Case):
    def places(self, *rows):
        return {'PLACES.md': '# 장소\n\n## 문서 URL\n\n' + '\n'.join(rows) + '\n'}

    def rest(self, row, index):
        return len(row.encode('utf-8')) - len(row.split(' · ')[index].encode('utf-8'))

    def test_location_is_not_counted_up_to_200(self):
        for rest in (100, 200):
            self.assertEqual(self.rest(place(rest), 1), rest)
            self.assert_pass(self.places(place(rest)))

    def test_rest_over_200_is_flagged(self):
        self.assert_over(self.places(place(201)), ':5 · 위치 칸 뺀 201바이트(상한 200)')

    def test_old_format_row_excludes_third_cell(self):
        self.assertEqual(self.rest(old_place(200), 2), 200)
        r = self.run_check(self.project(self.places(old_place(200))))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assert_over(self.places(old_place(201)), ':5 · 위치 칸 뺀 201바이트(상한 200)')

    def test_separator_inside_backticks_is_not_a_cell(self):
        self.assert_pass(self.places('- 실행 · `run · ' + 'x' * 500 + '` · 테스트할 때'))
        r = self.run_check(self.project(self.places('- 실행 · 명령 · `run · ' + 'x' * 500 + '` · 때 · 2026-01-01')))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_old_format_count_is_reported_without_changing_exit_code(self):
        r = self.run_check(self.project(self.places(old_place(100), old_place(100), place(100))))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.split('\n')[0], '통과')
        self.assertIn('옛 형식 장소 줄 2개', r.stdout)
        out = self.assert_over(self.places(old_place(100), place(201)), '201바이트')
        self.assertIn('옛 형식 장소 줄 1개', out)

    def test_divider_below_rows_does_not_hide_rows_above(self):
        self.assert_over(self.places(place(201), '', '---', '', '* 메모'), ':5 · 위치 칸 뺀 201바이트')

    def test_role_place_section_rows_are_checked(self):
        role = f'# 하는 일\n\n- {"b" * 500}\n\n# 장소\n\n{place(201)}\n\n# 프로젝트별 규칙\n\n- {"c" * 500}\n'
        out = self.assert_over({'roles/api.md': role}, 'war-room/roles/api.md:7 · 위치 칸 뺀 201바이트')
        self.assertEqual(len(out.splitlines()), 1, out)

    def test_role_old_format_rows_are_counted_but_not_limited(self):
        r = self.run_check(self.project({'roles/api.md': f'# 장소\n\n{old_place(300)}\n'}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('옛 형식 장소 줄 1개', r.stdout)


class ErrorTest(Case):
    def test_usage_missing_war_room_and_bad_encoding_exit_2(self):
        self.assertEqual(subprocess.run([sys.executable, '-I', SCRIPT], capture_output=True).returncode, 2)
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(self.run_check(empty).returncode, 2)
        self.assertEqual(self.run_check(self.project({'STATUS.md': b'\xff\xfe\xff'})).returncode, 2)

    def test_read_only(self):
        root = self.project({'STATUS.md': '- ' + 'a' * 500})
        before = sorted((p, os.stat(os.path.join(p, f)).st_mtime_ns) for p, _, fs in os.walk(root) for f in fs)
        self.run_check(root)
        after = sorted((p, os.stat(os.path.join(p, f)).st_mtime_ns) for p, _, fs in os.walk(root) for f in fs)
        self.assertEqual(before, after)


if __name__ == '__main__':
    unittest.main()
