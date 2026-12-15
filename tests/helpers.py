import io

from django.core.management import call_command


def run_generate_er(*args: str) -> str:
    """`generate_er --to-stdout` を実行し、標準出力の内容を返す。"""
    out = io.StringIO()
    call_command("generate_er", "--to-stdout", *args, stdout=out)
    return out.getvalue()
