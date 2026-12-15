from django.test import SimpleTestCase

from django_er_mermaid.management.commands.generate_er import Command
from tests.helpers import run_generate_er


class AttributeLineSpacingTest(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        output = run_generate_er("-a", "data")
        diagram = output.split("# Data Dictionary", 1)[0]
        cls.attribute_lines = [
            line
            for line in diagram.splitlines()
            if line.startswith("        ") and not line.startswith("         ")
        ]

    def test_attribute_lines_exist(self):
        self.assertTrue(self.attribute_lines)

    def test_attribute_lines_have_no_consecutive_spaces(self):
        for line in self.attribute_lines:
            before_comment = line.lstrip().split('"', 1)[0]
            self.assertNotIn("  ", before_comment, line)

    def test_attribute_without_key_has_single_space_before_comment(self):
        self.assertIn('        varchar name "Tag name"', self.attribute_lines)


class JapaneseOptionHelpTest(SimpleTestCase):
    def test_help_says_console_and_markdown(self):
        help_text = Command().create_parser("manage.py", "generate_er").format_help()
        normalized = " ".join(help_text.split())
        self.assertIn(
            "Output warnings in Japanese (console, and the markdown when combined with -w).",
            normalized,
        )
