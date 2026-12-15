from django.test import SimpleTestCase

from tests.helpers import run_generate_er


class DuplicateModelNamesTest(SimpleTestCase):
    def test_duplicate_names_are_prefixed_with_app_label(self):
        output = run_generate_er("-a", "data,catalog")

        self.assertIn("    data_Tag {", output)
        self.assertIn("    catalog_Tag {", output)
        self.assertNotIn("    Tag {", output)

    def test_relationships_use_prefixed_names(self):
        output = run_generate_er("-a", "data,catalog")

        self.assertIn('    Product }o--|| catalog_Tag : "tag"', output)
        self.assertIn('    BookTag }o--|| data_Tag : "tag"', output)

    def test_dictionary_headings_use_prefixed_names(self):
        output = run_generate_er("-a", "data,catalog")

        self.assertIn("## data_Tag\n", output)
        self.assertIn("## catalog_Tag\n", output)
        self.assertNotIn("## Tag\n", output)

    def test_unique_name_is_left_as_is(self):
        output = run_generate_er("-a", "data")

        self.assertIn("    Tag {", output)
        self.assertNotIn("data_Tag", output)
