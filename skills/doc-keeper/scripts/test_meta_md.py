"""머리말 읽기와 Markdown 변환 단위 테스트."""
import unittest

import testkit  # noqa: F401  (sys.path 설정)
from dockeeper import mdhtml, meta, testtable


class MetaTest(unittest.TestCase):
    def test_parses_scalars_nested_comments_and_quotes(self):
        text = ('---\ntype: design\nstatus: draft   # raw | draft\ntitle: 주문_취소_설계\n'
                'updated: 2026-12-09\ntldr:\n  결론: 끝: 좋음\n  변경: "따옴표 값"\n  리스크: 없음\nunconfirmed: ""\n---\n본문\n')
        data, body = meta.parse_document(text)
        self.assertEqual(data["status"], "draft")
        self.assertEqual(data["tldr"], {"결론": "끝: 좋음", "변경": "따옴표 값", "리스크": "없음"})
        self.assertEqual(data["unconfirmed"], "")
        self.assertEqual(body, "본문")

    def test_missing_front_matter_is_error(self):
        with self.assertRaises(meta.MetaError):
            meta.parse_document("본문만 있다\n")

    def test_unclosed_front_matter_is_error(self):
        with self.assertRaises(meta.MetaError):
            meta.parse_document("---\ntype: design\n")

    def test_duplicate_key_is_error(self):
        with self.assertRaises(meta.MetaError):
            meta.parse_document("---\ntype: a\ntype: b\n---\n")

    def test_unreadable_line_is_error(self):
        with self.assertRaises(meta.MetaError):
            meta.parse_document("---\n콜론 없는 줄\n---\n")

    def test_indented_line_outside_tldr_is_error(self):
        with self.assertRaises(meta.MetaError):
            meta.parse_document("---\ntype: design\n  결론: 값\n---\n")


class MarkdownTest(unittest.TestCase):
    def test_escapes_html_in_text_and_code(self):
        out = mdhtml.render("<script>alert(1)</script>\n\n```\n<b>x</b>\n```")
        self.assertNotIn("<script>", out)
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", out)

    def test_javascript_link_is_dropped_and_md_link_becomes_html(self):
        self.assertNotIn("<a ", mdhtml.render("[x](javascript:alert)"))
        self.assertIn('href="../design/a.html#f"', mdhtml.render("[설계](../design/a.md#f)"))

    def test_underscore_is_not_emphasis(self):
        self.assertIn("주문_취소_설계", mdhtml.render("주문_취소_설계"))
        self.assertNotIn("<em>", mdhtml.render("주문_취소_설계"))

    def test_nested_list_and_checkbox(self):
        out = mdhtml.render("- a\n  - b\n- [ ] c\n- [x] d")
        self.assertIn("<ul><li>a<ul><li>b</li></ul></li>", out)
        self.assertIn("☐ c", out)
        self.assertIn("☑ d", out)

    def test_table_result_cells_become_badges(self):
        out = mdhtml.render("| ID | 항목 | 결과 | 비고 |\n|---|---|---|---|\n| T1 | x | 실패 | |")
        self.assertIn('<span class="badge bad">실패</span>', out)

    def test_remote_image_is_not_embedded(self):
        self.assertNotIn("<img", mdhtml.render("![a](https://example.invalid/x.png)"))


class TestTableTest(unittest.TestCase):
    def test_counts_results(self):
        body = "| ID | 항목 | 결과 | 비고 |\n|---|---|---|---|\n| 1 | a | 통과 | |\n| 2 | b | 실패 | x |\n| 3 | c | 통과 | |"
        counts, issues = testtable.analyze(body)
        self.assertEqual(issues, [])
        self.assertEqual(counts, {"통과": 2, "실패": 1, "보류": 0, "미실행": 0})

    def test_reports_bad_value_and_missing_table(self):
        _, issues = testtable.analyze("| ID | 항목 | 결과 | 비고 |\n|---|---|---|---|\n| 1 | a | 잘못 | |")
        self.assertTrue(any("잘못" in i for i in issues))
        _, issues = testtable.analyze("표 없음")
        self.assertTrue(any("테스트 표가 없다" in i for i in issues))


if __name__ == "__main__":
    unittest.main()
