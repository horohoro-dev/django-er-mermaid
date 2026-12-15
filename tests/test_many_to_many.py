from django.test import SimpleTestCase

from tests.helpers import run_generate_er


def _entity_block(output: str, model_name: str) -> str:
    return output.split(f"    {model_name} {{\n", 1)[1].split("\n    }", 1)[0]


def _section_after_heading(output: str, heading: str) -> str:
    return output.split(heading, 1)[1].split("\n## ", 1)[0]


class ManyToManyTest(SimpleTestCase):
    def setUp(self):
        self.output = run_generate_er("-a", "data")

    def test_entity_has_no_many_to_many_attributes(self):
        block = _entity_block(self.output, "Book")

        self.assertNotIn(" authors ", block)
        self.assertNotIn(" tags ", block)

    def test_data_dictionary_has_no_many_to_many_rows(self):
        section = _section_after_heading(self.output, "## Book\n")

        self.assertNotIn("| authors |", section)
        self.assertNotIn("| tags |", section)

    def test_relationships_are_kept(self):
        self.assertIn('Book }o--o{ Author : "authors"', self.output)
        self.assertIn('Book }o--o{ Tag : "tags"', self.output)

    def test_no_manytomanyfield_type_in_output(self):
        self.assertNotIn("manytomanyfield", self.output)
