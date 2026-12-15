from django.test import SimpleTestCase

from tests.helpers import run_generate_er


def _section_after_heading(output: str, heading: str) -> str:
    return output.split(heading, 1)[1].split("\n## ", 1)[0]


class DataDictionaryDocstringTest(SimpleTestCase):
    def test_docstring_starting_with_model_name_is_shown(self):
        output = run_generate_er("-a", "data")

        self.assertIn("Author model", _section_after_heading(output, "## Author"))

    def test_auto_generated_docstring_is_not_shown(self):
        output = run_generate_er("-a", "contenttypes")

        self.assertNotIn(
            "ContentType(id, app_label, model)",
            _section_after_heading(output, "## ContentType"),
        )
