"""docs.py sweep: --apply 없이는 목록만, --apply일 때만 지우고 옮긴다."""
import datetime
import json
import unittest

import testkit
from dockeeper import sweep
from testkit import TempDocsCase, set_age, template_doc, template_guide_doc, write


class SweepRawTest(TempDocsCase):
    def old_raw(self, name="오래된_로그.txt", days=15):
        path = write(self.docs, f"raw/{name}", "log")
        set_age(path, days)
        return path

    def test_list_only_shows_old_raw_and_keeps_file(self):
        path = self.old_raw()
        result = self.cli("sweep")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("raw/오래된_로그.txt", result.stdout)
        self.assertTrue(path.exists())

    def test_raw_directory_symlink_never_followed(self):
        outside = self.docs.parent / "outside"
        log = write(outside, "old.txt", "log")
        set_age(log, 800)
        (outside / "empty").mkdir()
        (self.docs / "raw").symlink_to(outside, target_is_directory=True)
        for args in (("sweep",), ("sweep", "--apply"), ("build",)):
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("old.txt", result.stdout)
                self.assertEqual(log.read_text(), "log")
                self.assertTrue((outside / "empty").is_dir())
                self.assertFalse((outside / ".gitignore").exists())

    def test_apply_rechecks_directory_links_after_planning(self):
        path = self.old_raw("sub/log.txt")
        plan = sweep.plan_sweep(self.docs, 14, datetime.date.fromisoformat(testkit.TODAY))
        outside = path.parent.rename(self.docs.parent / "outside")
        path.parent.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(OSError):
            sweep.apply_plan(self.docs, plan)
        self.assertTrue((outside / "log.txt").exists())

    def test_apply_checks_config_link_before_deleting(self):
        log = self.old_raw()
        target = write(self.docs.parent, "outside", "{}")
        (self.docs / ".doc-keeper.json").symlink_to(target)
        self.assertEqual(self.cli("sweep", "--apply").returncode, 1)
        self.assertTrue(log.exists())
        self.assertEqual(target.read_text(), "{}")

    def test_apply_deletes_old_raw(self):
        path = self.old_raw()
        result = self.cli("sweep", "--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(path.exists())
        self.assertIn("지움: raw/오래된_로그.txt", result.stdout)

    def test_recent_and_boundary_files_stay_even_with_apply(self):
        new = self.old_raw("새_로그.txt", days=3)
        edge = self.old_raw("경계_로그.txt", days=14)
        out = self.cli("sweep", "--apply").stdout
        self.assertTrue(new.exists() and edge.exists())
        self.assertNotIn("새_로그", out)

    def test_retention_days_comes_from_config(self):
        write(self.docs, ".doc-keeper.json", json.dumps({"raw_retention_days": 2}))
        path = self.old_raw("로그.txt", days=3)
        self.cli("sweep", "--apply")
        self.assertFalse(path.exists())

    def test_gitignore_is_never_removed_and_empty_dirs_are_pruned(self):
        gitignore = write(self.docs, "raw/.gitignore", "*\n!.gitignore\n")
        set_age(gitignore, 100)
        nested = self.old_raw("하위/로그.txt", days=30)
        self.cli("sweep", "--apply")
        self.assertTrue(gitignore.exists())
        self.assertFalse(nested.parent.exists())

    def test_sweep_never_touches_files_outside_raw(self):
        doc = write(self.docs, "design/a.md", template_doc("design.md", "a"))
        set_age(doc, 100)
        self.cli("sweep", "--apply")
        self.assertTrue(doc.exists())

    def test_apply_updates_last_sweep_and_list_only_does_not(self):
        self.old_raw()
        write(self.docs, ".doc-keeper.json", json.dumps({"last_sweep": "2026-11-01"}))
        self.cli("sweep")
        self.assertEqual(json.loads(self.read(".doc-keeper.json"))["last_sweep"], "2026-11-01")
        self.cli("sweep", "--apply")
        self.assertEqual(json.loads(self.read(".doc-keeper.json"))["last_sweep"], testkit.TODAY)

    def test_reports_when_sweep_is_due(self):
        write(self.docs, ".doc-keeper.json", json.dumps({"last_sweep": "2026-11-01"}))
        self.assertIn("정리 제안이 필요하다", self.cli("sweep").stdout)
        write(self.docs, ".doc-keeper.json", json.dumps({"last_sweep": "2026-12-08"}))
        self.assertIn("아직 정리할 때가 아니다", self.cli("sweep").stdout)

    def test_bad_config_stops_sweep_without_deleting(self):
        path = self.old_raw()
        write(self.docs, ".doc-keeper.json", json.dumps({"raw_retention_days": "열나흘"}))
        result = self.cli("sweep", "--apply")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(path.exists())


class SweepArchiveTest(TempDocsCase):
    def archived_meeting(self, name="2026-12-01_주간", updated="2026-12-01"):
        text = template_doc("meeting.md", name, updated=updated, **{"status: draft ": "status: archived "})
        return write(self.docs, f"meetings/{name}.md", text)

    def test_apply_refuses_archive_month_link_before_moving(self):
        doc = self.archived_meeting()
        archive = self.docs / "archive"
        archive.mkdir()
        (archive / "2026-12").symlink_to(self.docs.parent, target_is_directory=True)
        self.assertNotEqual(self.cli("sweep", "--apply").returncode, 0)
        self.assertTrue(doc.exists())
        self.assertFalse((self.docs.parent / doc.name).exists())

    def test_list_only_keeps_archived_doc_in_place(self):
        path = self.archived_meeting()
        out = self.cli("sweep").stdout
        self.assertIn("meetings/2026-12-01_주간.md -> archive/2026-12/2026-12-01_주간.md", out)
        self.assertTrue(path.exists())

    def test_apply_moves_archived_doc_and_removes_its_html(self):
        path = self.archived_meeting()
        self.assertEqual(self.cli("build").returncode, 0)
        self.assertTrue(path.with_suffix(".html").exists())
        result = self.cli("sweep", "--apply")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertFalse(path.exists())
        self.assertFalse(path.with_suffix(".html").exists())
        self.assertTrue((self.docs / "archive/2026-12/2026-12-01_주간.md").is_file())
        self.assertNotIn("2026-12-01_주간", self.read("INDEX.md"))

    def test_apply_preserves_manual_html_next_to_archived_doc(self):
        path = self.archived_meeting()
        html = path.with_suffix(".html")
        html.write_text("<p>직접 작성한 회의 자료</p>", encoding="utf-8")

        result = self.cli("sweep", "--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(path.exists())
        self.assertEqual(html.read_text(encoding="utf-8"), "<p>직접 작성한 회의 자료</p>")

    def test_existing_archive_target_is_not_overwritten(self):
        path = self.archived_meeting()
        write(self.docs, "archive/2026-12/2026-12-01_주간.md", "원래 있던 것")
        out = self.cli("sweep", "--apply").stdout
        self.assertIn("건너뜀", out)
        self.assertTrue(path.exists())
        self.assertEqual(self.read("archive/2026-12/2026-12-01_주간.md"), "원래 있던 것")

    def test_non_archived_docs_are_not_moved(self):
        path = write(self.docs, "design/a.md", template_doc("design.md", "a"))
        self.cli("sweep", "--apply")
        self.assertTrue(path.exists())


WARNING = "경고: 검사 오류 {n}건이 남아 HTML을 다시 만들지 않았습니다. check로 확인하세요."


class SweepWithCheckErrorsTest(TempDocsCase):
    def broken_doc(self):
        write(self.docs, "design/깨진.md", template_guide_doc("design.md", "깨진"))

    def old_raw(self, days=15):
        path = write(self.docs, "raw/오래된_로그.txt", "log")
        set_age(path, days)
        return path

    def test_apply_cleans_but_skips_build_and_warns_with_exit_1(self):
        self.broken_doc()
        raw = self.old_raw()
        write(self.docs, ".doc-keeper.json", json.dumps({"last_sweep": "2026-11-01"}))
        result = self.cli("sweep", "--apply")
        lines = result.stdout.splitlines()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertFalse(raw.exists())
        self.assertEqual(json.loads(self.read(".doc-keeper.json"))["last_sweep"], testkit.TODAY)
        self.assertIn("오류: design/깨진.md: tldr.결론에 템플릿 안내 문구가 남아 있습니다", lines)
        self.assertEqual(lines[-1], WARNING.format(n=3))
        self.assertFalse((self.docs / "index.html").exists())
        self.assertFalse((self.docs / "INDEX.md").exists())

    def test_apply_with_nothing_to_clean_still_updates_last_sweep_and_exits_1(self):
        self.broken_doc()
        write(self.docs, ".doc-keeper.json", json.dumps({"last_sweep": "2026-11-01"}))
        result = self.cli("sweep", "--apply")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(self.read(".doc-keeper.json"))["last_sweep"], testkit.TODAY)
        self.assertEqual(result.stdout.splitlines()[-1], WARNING.format(n=3))

    def test_archived_doc_is_moved_even_when_another_doc_has_errors(self):
        self.broken_doc()
        text = template_doc("meeting.md", "주간", **{"status: draft ": "status: archived "})
        path = write(self.docs, "meetings/주간.md", text)
        result = self.cli("sweep", "--apply")
        self.assertEqual(result.returncode, 1)
        self.assertFalse(path.exists())
        self.assertTrue((self.docs / "archive/2026-12/주간.md").is_file())

    def test_existing_html_is_left_untouched(self):
        write(self.docs, "design/a.md", template_doc("design.md", "a"))
        self.assertEqual(self.cli("build").returncode, 0)
        before = self.read("index.html")
        self.broken_doc()
        self.cli("sweep", "--apply")
        self.assertEqual(self.read("index.html"), before)

    def test_list_only_with_errors_does_not_warn_and_exits_0(self):
        self.broken_doc()
        result = self.cli("sweep")
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("경고:", result.stdout)

    def test_apply_without_errors_builds_and_exits_0(self):
        write(self.docs, "design/a.md", template_doc("design.md", "a"))
        result = self.cli("sweep", "--apply")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("경고:", result.stdout)
        self.assertTrue((self.docs / "index.html").is_file())


if __name__ == "__main__":
    unittest.main()
