import re

from django.test import SimpleTestCase

from tests.helpers import run_generate_er

UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")


class HelpTextEscapingTest(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        output = run_generate_er("-a", "data")
        diagram, dictionary = output.split("# Data Dictionary", 1)
        entity = diagram.split("    HelpTextSpecialChars {\n", 1)[1].split("    }", 1)[
            0
        ]
        cls.attribute_lines = entity.splitlines()
        section = dictionary.split("## HelpTextSpecialChars\n", 1)[1].split("\n## ", 1)[
            0
        ]
        cls.table_lines = [
            line for line in section.splitlines() if line.startswith("|")
        ]

    def test_diagram_attribute_comment_has_no_inner_quote_or_newline(self):
        comments = [line for line in self.attribute_lines if '"' in line]
        self.assertEqual(len(comments), 3)
        for line in comments:
            comment = line[line.index('"') :]
            self.assertTrue(comment.endswith('"'))
            self.assertNotIn('"', comment[1:-1])

    def test_diagram_replaces_quote_and_newline(self):
        joined = "\n".join(self.attribute_lines)
        self.assertIn("with_quote  \"Contains a 'quoted' word\"", joined)
        self.assertIn('with_newline  "First line Second line"', joined)

    def test_dictionary_rows_have_seven_columns(self):
        rows = [line for line in self.table_lines if "with_" in line]
        self.assertEqual(len(rows), 3)
        for line in rows:
            self.assertEqual(len(UNESCAPED_PIPE.findall(line)), 8)

    def test_dictionary_escapes_pipe_and_newline(self):
        joined = "\n".join(self.table_lines)
        self.assertIn("Either a\\|b |", joined)
        self.assertIn("First line<br>Second line |", joined)
