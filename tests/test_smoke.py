from django.test import SimpleTestCase

from tests.helpers import run_generate_er


class SmokeTest(SimpleTestCase):
    def test_output_has_diagram_and_dictionary(self):
        output = run_generate_er("-a", "data")

        self.assertIn("erDiagram", output)
        self.assertIn("# Data Dictionary", output)
        self.assertIn("## Tag", output)
