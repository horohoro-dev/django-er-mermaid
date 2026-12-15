import tempfile
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase

from tests.helpers import run_generate_er


class UnknownAppLabelTest(SimpleTestCase):
    def test_unknown_label_raises_command_error(self):
        with self.assertRaises(CommandError) as ctx:
            call_command("generate_er", "--to-stdout", "-a", "nosuchapp")

        self.assertIn("nosuchapp", str(ctx.exception))

    def test_unknown_label_does_not_write_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out.md"

            with self.assertRaises(CommandError) as ctx:
                call_command("generate_er", "-a", "data,nosuchapp", "-o", str(output))

            self.assertIn("nosuchapp", str(ctx.exception))
            self.assertFalse(output.exists())

    def test_empty_pieces_between_commas_are_ignored(self):
        output = run_generate_er("-a", "data, ,")

        self.assertIn("Target apps: data\n", output)
