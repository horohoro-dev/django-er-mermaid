import io

from django.core.management import call_command


def run_generate_er(*args: str) -> str:
    """`--to-stdout` が付くので、`-o` を渡してもファイルには書き出さない。"""
    out = io.StringIO()
    call_command("generate_er", "--to-stdout", *args, stdout=out)
    return out.getvalue()
