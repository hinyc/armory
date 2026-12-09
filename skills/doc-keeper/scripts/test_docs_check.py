"""docs.py check: 정상 문서는 0, 규칙 위반은 1과 함께 그 파일을 지목한다."""
import unittest

import testkit
from dockeeper import meta, schema
from testkit import TEMPLATE, TempDocsCase, template_doc, template_guide_doc, write

TEMPLATE_CASES = [("architecture.md", "architecture"), ("design.md", "design"), ("decision.md", "decisions"),
                  ("meeting.md", "meetings"), ("test-items.md", "tests"), ("test-scenario.md", "tests"),
                  ("memo.md", "memo")]
GUIDE_LINE = "오류: {rel}: tldr.{key}에 템플릿 안내 문구가 남아 있습니다"


class CheckTest(TempDocsCase):
    def test_three_kinds_from_templates_pass(self):
        testkit.make_three_kinds(self.docs)
        result = self.cli("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_every_template_passes_after_filling(self):
        for name, folder in TEMPLATE_CASES:
            write(self.docs, f"{folder}/문서_{name[:-3]}.md", template_doc(name, f"문서_{name[:-3]}"))
        result = self.cli("check")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_title_with_space_fails_and_names_file(self):
        testkit.make_three_kinds(self.docs)
        write(self.docs, "design/공백제목.md", template_doc("design.md", "주문 취소 설계"))
        result = self.cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("공백제목.md", result.stdout)
        self.assertIn("title", result.stdout)

    def test_file_name_with_space_fails_and_names_file(self):
        write(self.docs, "design/주문 취소 설계.md", template_doc("design.md", "주문_취소_설계"))
        result = self.cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("주문 취소 설계.md", result.stdout)

    def test_full_width_space_in_title_fails(self):
        write(self.docs, "design/a.md", template_doc("design.md", "주문　취소"))
        self.assertEqual(self.cli("check").returncode, 1)

    def test_missing_front_matter_fails(self):
        write(self.docs, "design/메타없음.md", "## 본문만\n")
        result = self.cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("메타없음.md", result.stdout)

    def test_bad_status_type_and_date_fail(self):
        write(self.docs, "design/a.md", template_doc("design.md", "a", **{"status: draft ": "status: 완료 "}))
        write(self.docs, "design/b.md", template_doc("design.md", "b", **{"type: design": "type: poem"}))
        write(self.docs, "design/c.md", template_doc("design.md", "c", updated="2026-13-40"))
        out = self.cli("check").stdout
        for needle in ("a.md", "b.md", "c.md", "status", "type", "updated"):
            self.assertIn(needle, out)

    def test_type_must_match_folder(self):
        write(self.docs, "design/a.md", template_doc("decision.md", "a"))
        self.assertIn("decisions/ 폴더", self.cli("check").stdout)

    def test_status_raw_outside_raw_folder_fails(self):
        write(self.docs, "design/a.md", template_doc("design.md", "a", **{"status: draft ": "status: raw "}))
        self.assertEqual(self.cli("check").returncode, 1)

    def test_missing_tldr_item_fails(self):
        text = template_doc("design.md", "a").replace("  리스크: 없음\n", "")
        write(self.docs, "design/a.md", text)
        result = self.cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("리스크", result.stdout)

    def test_missing_tldr_block_fails(self):
        text = "---\ntype: design\nstatus: draft\ntitle: a\nupdated: 2026-12-09\n---\n본문\n"
        write(self.docs, "design/a.md", text)
        self.assertIn("3줄 요약", self.cli("check").stdout)

    def test_test_table_bad_result_fails(self):
        text = template_doc("test-items.md", "a").replace("| 미실행 |", "| 모름 |")
        write(self.docs, "tests/a.md", text)
        result = self.cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("모름", result.stdout)

    def test_test_doc_without_table_fails(self):
        text = template_doc("test-items.md", "a").split("| ID")[0]
        write(self.docs, "tests/a.md", text)
        self.assertIn("테스트 표가 없다", self.cli("check").stdout)

    def test_markdown_in_docs_root_fails(self):
        write(self.docs, "loose.md", template_doc("design.md", "loose"))
        self.assertIn("종류 폴더", self.cli("check").stdout)

    def test_raw_and_archive_are_not_checked(self):
        write(self.docs, "raw/메모 로그.md", "메타데이터 없음")
        write(self.docs, "archive/2026-11/깨진 문서.md", "메타데이터 없음")
        self.assertEqual(self.cli("check").returncode, 0)

    def test_bad_config_fails(self):
        write(self.docs, ".doc-keeper.json", '{"raw_retention_days": 0, "links": [{"title": "a b", "path": "x"}]}')
        out = self.cli("check").stdout
        self.assertIn("raw_retention_days", out)
        self.assertIn("links", out)

    def test_unreadable_config_fails(self):
        write(self.docs, ".doc-keeper.json", "{깨진")
        self.assertEqual(self.cli("check").returncode, 1)

    def test_missing_docs_folder_is_usage_error(self):
        result = testkit.run_cli("check", str(self.docs / "없는폴더"))
        self.assertEqual(result.returncode, 2)


class TldrGuideTextTest(TempDocsCase):
    def guide_doc(self, rel="design/a.md", name="design.md", **replace):
        write(self.docs, rel, template_guide_doc(name, "a", **replace))

    def test_constants_match_every_template_file(self):
        for name, _ in TEMPLATE_CASES:
            raw, _body = meta.parse_document((TEMPLATE / name).read_text(encoding="utf-8"))
            self.assertEqual(raw["tldr"], schema.TLDR_PLACEHOLDERS, name)

    def test_untouched_template_fails_once_per_tldr_item(self):
        for name, folder in TEMPLATE_CASES:
            rel = f"{folder}/문서_{name[:-3]}.md"
            docs = self.docs / name[:-3]
            docs.mkdir()
            write(docs, rel, template_guide_doc(name, f"문서_{name[:-3]}"))
            result = testkit.run_cli("check", str(docs))
            self.assertEqual(result.returncode, 1, name)
            lines = result.stdout.splitlines()
            for key in schema.TLDR_KEYS:
                self.assertIn(GUIDE_LINE.format(rel=rel, key=key), lines, name)
            self.assertEqual(lines[-1], "검사 실패: 3건", name)

    def test_only_the_item_still_holding_guide_text_fails(self):
        text = template_doc("design.md", "a").replace("  리스크: 없음", "  리스크: " + schema.TLDR_PLACEHOLDERS["리스크"])
        write(self.docs, "design/a.md", text)
        result = self.cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(),
                         [GUIDE_LINE.format(rel="design/a.md", key="리스크"), "검사 실패: 1건"])

    def test_guide_text_surrounded_by_spaces_still_fails(self):
        text = template_doc("design.md", "a").replace("  결론: 결론을 적었다", '  결론: "  한 줄 결론  "')
        write(self.docs, "design/a.md", text)
        self.assertIn(GUIDE_LINE.format(rel="design/a.md", key="결론"), self.cli("check").stdout)

    def test_partly_edited_guide_text_is_not_an_error(self):
        text = template_doc("design.md", "a").replace("  결론: 결론을 적었다", "  결론: 한 줄 결론에 내용을 더했다")
        write(self.docs, "design/a.md", text)
        self.assertEqual(self.cli("check").returncode, 0)

    def test_guide_text_in_another_item_is_not_mixed_up(self):
        text = template_doc("design.md", "a").replace("  변경: 바뀐 점을 적었다", "  변경: " + schema.TLDR_PLACEHOLDERS["결론"])
        write(self.docs, "design/a.md", text)
        self.assertEqual(self.cli("check").returncode, 0)

    def test_guide_text_in_status_and_other_checks_are_reported_together(self):
        self.guide_doc(**{"status: draft ": "status: 완료 "})
        out = self.cli("check").stdout
        self.assertIn("status", out)
        self.assertIn("tldr.결론에 템플릿 안내 문구가 남아 있습니다", out)

    def test_build_refuses_while_guide_text_remains(self):
        self.guide_doc()
        result = self.cli("build")
        self.assertEqual(result.returncode, 1)
        self.assertIn("tldr.리스크에 템플릿 안내 문구가 남아 있습니다", result.stdout)
        self.assertFalse((self.docs / "index.html").exists())


if __name__ == "__main__":
    unittest.main()
